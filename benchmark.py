"""Experimento de desempenho: AVL × Rubro-Negra com a mesma carga do setor aéreo.

Para cada tamanho, amostra e cenário, as duas árvores recebem exatamente os
mesmos aviões e as mesmas operações, em três fases medidas separadamente:
construção (n inserções), buscas (n buscas por aviões presentes) e atualizações
(n mudanças de altitude = remover + inserir, como em SetorAereo.mudar_altitude).
"""

import argparse
import csv
import json
import math
import platform
import random
import sys
from pathlib import Path
from statistics import mean, median, stdev
from time import perf_counter_ns

from avl import ArvoreAVL
from radar import ALTITUDE_MAXIMA, Aviao
from rubro_negra import ArvoreRubroNegra

ARVORES = {"avl": ArvoreAVL, "rn": ArvoreRubroNegra}
NOMES = {"avl": "AVL", "rn": "Rubro-Negra"}
CENARIOS = ("ordenado", "aleatorio")
ROTULOS = {"ordenado": "ordenado", "aleatorio": "aleatório"}
PASSO = 300


def gerar_avioes(n, gerador):
    codigos = gerador.sample(range(26**3 * 9999), n)
    avioes = []
    for numero in codigos:
        letras, digitos = divmod(numero, 9999)
        prefixo = "".join(chr(65 + (letras // 26**i) % 26) for i in range(3))
        avioes.append(Aviao(f"{prefixo}{digitos + 1}", gerador.randint(0, ALTITUDE_MAXIMA)))
    return avioes


def gerar_atualizacoes(avioes, gerador):
    """n mudanças de altitude de ±PASSO em voos sorteados, com as altitudes resultantes."""
    atuais = {a.codigo: a for a in avioes}
    codigos = [a.codigo for a in avioes]
    trocas = []
    for _ in range(len(avioes)):
        antigo = atuais[gerador.choice(codigos)]
        altitude = min(ALTITUDE_MAXIMA, max(0, antigo.altitude + gerador.randint(-PASSO, PASSO)))
        novo = Aviao(antigo.codigo, altitude)
        trocas.append((antigo, novo))
        atuais[novo.codigo] = novo
    return trocas


def medir(tipo, entrada, buscas, trocas):
    arvore = ARVORES[tipo]()
    linha = {"comparacoes_insercao": 0, "rotacoes_insercao": 0, "recoloracoes_insercao": 0,
             "comparacoes_busca": 0, "comparacoes_atualizacao": 0,
             "rotacoes_atualizacao": 0, "recoloracoes_atualizacao": 0}

    inicio = perf_counter_ns()
    for aviao in entrada:
        est = arvore.inserir(aviao.chave, aviao)
        linha["comparacoes_insercao"] += est.comparacoes
        linha["rotacoes_insercao"] += est.rotacoes
        linha["recoloracoes_insercao"] += est.recoloracoes
    linha["insercao_ms"] = (perf_counter_ns() - inicio) / 1e6
    linha["altura"] = arvore.altura()

    inicio = perf_counter_ns()
    for aviao in buscas:
        linha["comparacoes_busca"] += arvore.buscar(aviao.chave)[1].comparacoes
    linha["busca_ms"] = (perf_counter_ns() - inicio) / 1e6

    inicio = perf_counter_ns()
    for antigo, novo in trocas:
        if antigo.altitude == novo.altitude:
            continue
        _, remocao = arvore.remover(antigo.chave)
        insercao = arvore.inserir(novo.chave, novo)
        for est in (remocao, insercao):
            linha["comparacoes_atualizacao"] += est.comparacoes
            linha["rotacoes_atualizacao"] += est.rotacoes
            linha["recoloracoes_atualizacao"] += est.recoloracoes
    linha["atualizacao_ms"] = (perf_counter_ns() - inicio) / 1e6
    linha["altura_final"] = arvore.altura()
    return linha


def executar(tamanhos, amostras=3, repeticoes=3, semente=36):
    gerador = random.Random(semente)
    medicoes = []
    for n in tamanhos:
        for amostra in range(amostras):
            avioes = gerar_avioes(n, gerador)
            buscas = gerador.sample(avioes, n)
            trocas = gerar_atualizacoes(avioes, gerador)
            entradas = {"ordenado": sorted(avioes, key=lambda a: a.chave), "aleatorio": avioes}
            for cenario, entrada in entradas.items():
                for tipo in ARVORES:
                    medir(tipo, entrada[: min(n, 64)], buscas[:0], [])  # aquecimento
                for repeticao in range(repeticoes):
                    ordem = list(ARVORES) if repeticao % 2 == 0 else list(reversed(ARVORES))
                    for tipo in ordem:
                        linha = medir(tipo, entrada, buscas, trocas)
                        medicoes.append({"arvore": tipo, "n": n, "cenario": cenario,
                                         "amostra": amostra, "repeticao": repeticao, **linha})
    return medicoes


def resumir(medicoes):
    grupos = {}
    for m in medicoes:
        grupos.setdefault((m["arvore"], m["n"], m["cenario"]), []).append(m)
    resumo = []
    for (arvore, n, cenario), linhas in sorted(grupos.items(), key=lambda g: (g[0][1], g[0][2], g[0][0])):
        linha = {"arvore": arvore, "n": n, "cenario": cenario, "medicoes": len(linhas)}
        for campo in ("altura", "altura_final"):
            linha[f"{campo}_max"] = max(m[campo] for m in linhas)
        for campo in ("comparacoes_busca", "comparacoes_atualizacao", "rotacoes_insercao",
                      "rotacoes_atualizacao", "recoloracoes_insercao", "recoloracoes_atualizacao"):
            linha[f"{campo}_por_op"] = round(mean(m[campo] for m in linhas) / n, 4)
        for campo in ("insercao_ms", "busca_ms", "atualizacao_ms"):
            tempos = [m[campo] for m in linhas]
            linha[f"{campo}_mediana"] = round(median(tempos), 3)
            linha[f"{campo}_desvio"] = round(stdev(tempos), 3) if len(tempos) > 1 else 0.0
        resumo.append(linha)
    return resumo


def escrever_csv(caminho, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def gerar_graficos(resumo, pasta):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tamanhos = sorted({r["n"] for r in resumo})
    estilos = {("avl", "ordenado"): ("tab:blue", "-o"), ("avl", "aleatorio"): ("tab:blue", "--s"),
               ("rn", "ordenado"): ("tab:red", "-o"), ("rn", "aleatorio"): ("tab:red", "--s")}

    def serie(campo, arvore, cenario):
        return [next(r[campo] for r in resumo if r["n"] == n and r["arvore"] == arvore
                     and r["cenario"] == cenario) for n in tamanhos]

    graficos = [
        ("altura.png", "altura_max", "Altura após inserir n aviões", "altura"),
        ("comparacoes_busca.png", "comparacoes_busca_por_op", "Comparações por busca", "comparações"),
        ("rotacoes.png", "rotacoes_atualizacao_por_op", "Rotações por mudança de altitude", "rotações"),
        ("recoloracoes.png", "recoloracoes_atualizacao_por_op", "Recolorações por mudança de altitude (Rubro-Negra)", "recolorações"),
        ("tempo_busca.png", "busca_ms_mediana", "Tempo de n buscas (mediana)", "ms"),
        ("tempo_atualizacao.png", "atualizacao_ms_mediana", "Tempo de n mudanças de altitude (mediana)", "ms"),
    ]
    for arquivo, campo, titulo, rotulo in graficos:
        fig, eixo = plt.subplots(figsize=(7, 4.5))
        for (arvore, cenario), (cor, estilo) in estilos.items():
            if campo.startswith("recoloracoes") and arvore == "avl":
                continue
            eixo.plot(tamanhos, serie(campo, arvore, cenario), estilo, color=cor,
                      label=f"{NOMES[arvore]} — {ROTULOS[cenario]}")
        if campo == "altura_max":
            eixo.plot(tamanhos, [1.44 * math.log2(n + 2) for n in tamanhos], ":", color="tab:blue",
                      label="limite AVL 1,44 log₂(n+2)")
            eixo.plot(tamanhos, [2 * math.log2(n + 1) for n in tamanhos], ":", color="tab:red",
                      label="limite RN 2 log₂(n+1)")
            eixo.plot(tamanhos, [math.log2(n + 1) for n in tamanhos], ":", color="gray",
                      label="mínimo log₂(n+1)")
        eixo.set_xscale("log", base=2)
        eixo.set_xlabel("aviões no setor (n)")
        eixo.set_ylabel(rotulo)
        eixo.set_title(titulo)
        eixo.grid(alpha=0.3)
        eixo.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(pasta / arquivo, dpi=120)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Benchmark AVL × Rubro-Negra no setor aéreo.")
    parser.add_argument("--tamanhos", nargs="+", type=int, default=[1024, 4096, 16384, 32768])
    parser.add_argument("--amostras", type=int, default=3)
    parser.add_argument("--repeticoes", type=int, default=3)
    parser.add_argument("--semente", type=int, default=36)
    parser.add_argument("--saida", type=Path, default=Path("resultados"))
    args = parser.parse_args()

    args.saida.mkdir(parents=True, exist_ok=True)
    medicoes = executar(args.tamanhos, args.amostras, args.repeticoes, args.semente)
    resumo = resumir(medicoes)
    escrever_csv(args.saida / "medicoes.csv", medicoes)
    escrever_csv(args.saida / "resumo.csv", resumo)
    (args.saida / "ambiente.json").write_text(json.dumps({
        "python": sys.version.split()[0], "plataforma": platform.platform(),
        "processador": platform.processor(), "tamanhos": args.tamanhos,
        "amostras": args.amostras, "repeticoes": args.repeticoes, "semente": args.semente,
        "passo_altitude_m": PASSO,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    gerar_graficos(resumo, args.saida)

    for r in resumo:
        print(f"{NOMES[r['arvore']]:<11} n={r['n']:>6} {r['cenario']:<9} altura {r['altura_max']:>2}  "
              f"busca {r['comparacoes_busca_por_op']:6.2f} comp {r['busca_ms_mediana']:8.2f} ms  "
              f"atualização {r['rotacoes_atualizacao_por_op']:.3f} rot "
              f"{r['recoloracoes_atualizacao_por_op']:.3f} recol {r['atualizacao_ms_mediana']:8.2f} ms")
    print(f"\nArquivos gerados em {args.saida}/")


if __name__ == "__main__":
    main()
