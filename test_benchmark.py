import csv
import math

from benchmark import CENARIOS, executar, gerar_avioes, resumir, escrever_csv


def test_alturas_respeitam_limites_nas_duas_arvores():
    for m in executar([1024], amostras=1, repeticoes=1, semente=3):
        n = m["n"]
        limite = 1.44 * math.log2(n + 2) if m["arvore"] == "avl" else 2 * math.log2(n + 1)
        for altura in (m["altura"], m["altura_final"]):
            assert math.log2(n + 1) <= altura <= limite


def test_avioes_gerados_tem_codigos_unicos():
    import random
    avioes = gerar_avioes(2000, random.Random(1))
    assert len({a.codigo for a in avioes}) == 2000


def test_benchmark_reprodutivel_e_mesma_carga_nas_duas_arvores(tmp_path):
    medicoes = executar([64, 128], amostras=2, repeticoes=2, semente=7)
    outra = executar([64, 128], amostras=2, repeticoes=2, semente=7)
    sem_tempo = lambda ms: [{k: v for k, v in m.items() if not k.endswith("_ms")} for m in ms]
    assert len(medicoes) == 2 * 2 * len(CENARIOS) * 2 * 2
    assert sem_tempo(medicoes) == sem_tempo(outra)
    assert all(m["recoloracoes_insercao"] == 0 for m in medicoes if m["arvore"] == "avl")
    resumo = resumir(medicoes)
    assert len(resumo) == 2 * len(CENARIOS) * 2
    assert all(r["medicoes"] == 4 for r in resumo)
    caminho = tmp_path / "resumo.csv"
    escrever_csv(caminho, resumo)
    with caminho.open(encoding="utf-8") as arquivo:
        assert len(list(csv.DictReader(arquivo))) == len(resumo)
