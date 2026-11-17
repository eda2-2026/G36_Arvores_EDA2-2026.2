"""Análise reproduzível por contagens de operações em AVL e Rubro-Negra.

As cargas crescente, decrescente e aleatória não são rotuladas como extremos
teóricos. Os extremos de busca são medidos na árvore concreta de cada amostra.
Não mede tempo; a comparação temporal fica para o benchmark.
"""

import argparse
import random
from dataclasses import dataclass
from statistics import mean

from avl import ArvoreAVL
from rubro_negra import ArvoreRubroNegra

ARVORES = {"AVL": ArvoreAVL, "Rubro-Negra": ArvoreRubroNegra}
CARGAS = ("crescente", "decrescente", "aleatoria")


@dataclass(frozen=True)
class Resultado:
    arvore: str
    carga: str
    n: int
    amostra: int
    altura: int
    insercao_comparacoes: int
    insercao_rotacoes: int
    insercao_recoloracoes: int
    busca_melhor: int
    busca_media: float
    busca_pior: int
    busca_ausente_media: float
    remocao_comparacoes: int
    remocao_rotacoes: int
    remocao_recoloracoes: int


def analisar(tamanhos=(31, 127, 511), amostras=10, semente=36):
    """Mesmas entradas e remoções para as duas árvores em cada amostra.

    Chaves pares distintas permitem testar todas as lacunas com chaves ímpares.
    Buscas presentes têm distribuição uniforme sobre todas as chaves. Buscas
    ausentes incluem cada lacuna interna e as duas extremidades. Contadores de
    inserção/remoção são totais da construção/esvaziamento, não de uma operação.
    """
    tamanhos = list(tamanhos)
    if not tamanhos or any(type(n) is not int or n < 1 for n in tamanhos):
        raise ValueError("Tamanhos devem ser inteiros positivos.")
    if type(amostras) is not int or amostras < 1:
        raise ValueError("Amostras deve ser um inteiro positivo.")
    rng = random.Random(semente)
    resultados = []
    for n in sorted(set(tamanhos)):
        chaves = list(range(0, 2 * n, 2))
        for carga in CARGAS:
            # Cargas determinísticas não precisam ser reconstruídas dez vezes.
            quantidade = amostras if carga == "aleatoria" else 1
            for amostra in range(1, quantidade + 1):
                entrada = chaves.copy()
                if carga == "decrescente":
                    entrada.reverse()
                elif carga == "aleatoria":
                    rng.shuffle(entrada)
                remocoes = entrada.copy()  # Mesma ordem usada na inserção.
                for nome, classe in ARVORES.items():
                    arvore = classe()
                    insercoes = [arvore.inserir(k, k) for k in entrada]
                    altura = arvore.altura()
                    presentes = [arvore.buscar(k)[1].comparacoes for k in chaves]
                    ausentes = [arvore.buscar(k)[1].comparacoes for k in range(-1, 2 * n, 2)]
                    retiradas = []
                    for k in remocoes:
                        valor, est = arvore.remover(k)
                        if valor != k:
                            raise AssertionError("Valor removido incorreto.")
                        retiradas.append(est)
                    if len(arvore) != 0:
                        raise AssertionError("A árvore não foi esvaziada.")
                    resultados.append(Resultado(
                        nome, carga, n, amostra, altura,
                        sum(e.comparacoes for e in insercoes),
                        sum(e.rotacoes for e in insercoes),
                        sum(e.recoloracoes for e in insercoes),
                        min(presentes), mean(presentes), max(presentes), mean(ausentes),
                        sum(e.comparacoes for e in retiradas),
                        sum(e.rotacoes for e in retiradas),
                        sum(e.recoloracoes for e in retiradas),
                    ))
    return resultados


def mostrar(resultados):
    print("CONTROLE AÉREO — ANÁLISE DOS CASOS (chaves inteiras distintas)")
    print("Cargas ordenadas: 1 amostra; aleatórias: média das amostras com semente fixa.")
    print("Busca presente: melhor/média/pior na árvore construída; distribuição uniforme.")
    print("Ausente: média entre todas as lacunas e as duas extremidades.")
    print("Inserção e remoção: totais por sequência; remoção na ordem da inserção.")
    print("C/R/RC = comparações / rotações / recolorações. Valores são médias entre amostras.")
    for n in sorted({r.n for r in resultados}):
        print(f"\nn = {n}")
        for carga in CARGAS:
            for nome in ARVORES:
                grupo = [r for r in resultados if (r.n, r.carga, r.arvore) == (n, carga, nome)]
                def media(campo):
                    return mean(getattr(r, campo) for r in grupo)
                print(f"  {nome:<11} {carga:<11} amostras={len(grupo):>2} altura={media('altura'):.2f}")
                print(f"    inserir C/R/RC: {media('insercao_comparacoes'):.2f} / "
                      f"{media('insercao_rotacoes'):.2f} / {media('insercao_recoloracoes'):.2f}")
                print(f"    buscar melhor/média/pior: {media('busca_melhor'):.2f} / "
                      f"{media('busca_media'):.2f} / {media('busca_pior'):.2f}; "
                      f"ausente: {media('busca_ausente_media'):.2f}")
                print(f"    remover C/R/RC: {media('remocao_comparacoes'):.2f} / "
                      f"{media('remocao_rotacoes'):.2f} / {media('remocao_recoloracoes'):.2f}")
    print("\nINTERPRETAÇÃO")
    print("Busca na raiz: Θ(1). Maior profundidade: igual à altura em comparações.")
    print("Pior caso de busca, inserção e remoção: O(log n) em ambas as árvores.")
    print("Construção e esvaziamento completos: O(n log n); espaço da árvore: O(n).")
    print("Inserção/remoção sem rotação não implica tempo constante: há o caminho de busca.")
    print("AVL: altura mínima possível >= ceil(log2(n+1)); limite superior O(log n).")
    print("Rubro-Negra: altura <= 2 log2(n+1); inserir <= 2 rotações, remover <= 3 por operação.")
    print("Crescente e decrescente ilustram balanceamento; não provam máximos de rotações.")
    print("As médias aleatórias são estimativas empíricas, não uma prova do caso médio.")
    print("Contadores seguem a convenção das árvores; não incluem testes de ponteiros/cores.")
    print("Na remoção, caminhar até o sucessor não acrescenta comparação de chave;")
    print("por isso o contador de comparações não representa todo o trabalho realizado.")
    print("A comparação de tempos e os gráficos ficam para benchmark.py.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tamanhos", nargs="+", type=int, default=[31, 127, 511])
    parser.add_argument("--amostras", type=int, default=10)
    parser.add_argument("--semente", type=int, default=36)
    args = parser.parse_args(argv)
    try:
        resultados = analisar(args.tamanhos, args.amostras, args.semente)
    except ValueError as erro:
        parser.error(str(erro))
    print(f"Semente: {args.semente}")
    mostrar(resultados)


if __name__ == "__main__":
    main()
