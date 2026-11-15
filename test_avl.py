import math
import random

import pytest

from avl import ArvoreAVL


def verificar_invariantes(arvore):
    def visitar(no, minimo, maximo):
        if no is None:
            return 0
        assert (minimo is None or no.chave > minimo) and (maximo is None or no.chave < maximo)
        esquerda = visitar(no.esquerda, minimo, no.chave)
        direita = visitar(no.direita, no.chave, maximo)
        assert abs(esquerda - direita) <= 1
        assert no.altura == 1 + max(esquerda, direita)
        return no.altura

    visitar(arvore.raiz, None, None)


def montar(chaves):
    arvore = ArvoreAVL()
    for chave in chaves:
        arvore.inserir(chave, f"v{chave}")
    return arvore


@pytest.mark.parametrize("chaves,rotacao", [
    ([30, 20, 10], "LL"), ([10, 20, 30], "RR"),
    ([30, 10, 20], "LR"), ([10, 30, 20], "RL"),
])
def test_quatro_rotacoes(chaves, rotacao):
    arvore = ArvoreAVL()
    arvore.inserir(chaves[0], None)
    arvore.inserir(chaves[1], None)
    est = arvore.inserir(chaves[2], None)
    assert est.eventos == [f"rotação {rotacao} em {chaves[0]}"]
    assert est.rotacoes == (1 if rotacao in ("LL", "RR") else 2)
    assert arvore.raiz.chave == 20 and arvore.altura() == 2


def test_insercao_em_ordem_fica_balanceada():
    n = 10_000
    arvore = montar(range(n))
    verificar_invariantes(arvore)
    assert len(arvore) == n
    assert arvore.altura() <= 1.44 * math.log2(n + 2)


def test_operacoes_aleatorias_conferidas_com_lista():
    gerador = random.Random(36)
    arvore, presentes = ArvoreAVL(), set()
    for _ in range(3000):
        chave = gerador.randrange(500)
        if chave in presentes:
            valor, _ = arvore.remover(chave)
            assert valor == f"v{chave}"
            presentes.remove(chave)
        else:
            arvore.inserir(chave, f"v{chave}")
            presentes.add(chave)
        verificar_invariantes(arvore)
    assert arvore.em_ordem() == [f"v{c}" for c in sorted(presentes)]
    assert len(arvore) == len(presentes)


def test_buscar_conta_no_maximo_a_altura():
    arvore = montar(range(1000))
    valor, est = arvore.buscar(777)
    assert valor == "v777"
    assert 1 <= est.comparacoes <= arvore.altura()
    assert arvore.buscar(5000)[0] is None


def test_chave_repetida_e_remocao_inexistente_nao_alteram():
    arvore = montar([5, 3, 8])
    with pytest.raises(ValueError):
        arvore.inserir(3, "outro")
    with pytest.raises(KeyError):
        arvore.remover(4)
    assert len(arvore) == 3 and arvore.em_ordem() == ["v3", "v5", "v8"]


def test_remover_no_com_dois_filhos_e_raiz():
    arvore = montar([50, 30, 70, 20, 40, 60, 80])
    assert arvore.remover(50)[0] == "v50"
    assert arvore.remover(30)[0] == "v30"
    verificar_invariantes(arvore)
    assert arvore.em_ordem() == ["v20", "v40", "v60", "v70", "v80"]


def test_arvore_vazia():
    arvore = ArvoreAVL()
    assert len(arvore) == 0 and arvore.altura() == 0 and arvore.em_ordem() == []
    assert arvore.antecessor(1)[0] is None and arvore.sucessor(1)[0] is None
    assert arvore.faixa(0, 10)[0] == []


def test_antecessor_e_sucessor_com_chave_presente_ou_ausente():
    arvore = montar([10, 20, 30, 40, 50])
    assert arvore.antecessor(30)[0] == "v20" and arvore.sucessor(30)[0] == "v40"
    assert arvore.antecessor(35)[0] == "v30" and arvore.sucessor(35)[0] == "v40"
    assert arvore.antecessor(10)[0] is None and arvore.sucessor(50)[0] is None
    assert arvore.antecessor(99)[0] == "v50" and arvore.sucessor(0)[0] == "v10"


def test_vizinhos_com_chave_de_altitude_e_codigo():
    arvore = ArvoreAVL()
    for chave in [(9000, "AZU1"), (9000, "GLO1"), (9300, "TAM1"), (8700, "PTB1")]:
        arvore.inserir(chave, chave[1])
    assert arvore.antecessor((9000, "GLO1"))[0] == "AZU1"
    assert arvore.sucessor((9000, "GLO1"))[0] == "TAM1"


def test_faixa_igual_a_forca_bruta_e_poda_a_busca():
    chaves = random.Random(7).sample(range(100_000), 5000)
    arvore = montar(chaves)
    encontrados, est = arvore.faixa(40_000, 40_500)
    esperado = [f"v{c}" for c in sorted(chaves) if 40_000 <= c <= 40_500]
    assert encontrados == esperado
    assert est.comparacoes < 2 * arvore.altura() + 2 * len(esperado) + 2
    assert arvore.faixa(10, 5)[0] == []
