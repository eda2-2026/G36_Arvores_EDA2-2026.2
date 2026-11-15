import math
import random

import pytest

from rubro_negra import ArvoreRubroNegra, PRETO, VERMELHO


def verificar(arvore, esperado):
    assert arvore.nil.cor == PRETO
    assert arvore.nil.esquerda is arvore.nil and arvore.nil.direita is arvore.nil
    assert arvore.nil.pai is arvore.nil
    assert arvore.raiz.cor == PRETO
    assert arvore.raiz.pai is arvore.nil
    vistos = []

    def visitar(no, minimo=None, maximo=None):
        if not no:
            return 1
        assert minimo is None or minimo < no.chave
        assert maximo is None or no.chave < maximo
        assert no.cor in (PRETO, VERMELHO)
        for filho in (no.esquerda, no.direita):
            if filho:
                assert filho.pai is no
        if no.cor == VERMELHO:
            assert no.esquerda.cor == no.direita.cor == PRETO
        esquerda = visitar(no.esquerda, minimo, no.chave)
        vistos.append(no.chave)
        direita = visitar(no.direita, no.chave, maximo)
        assert esquerda == direita
        return esquerda + (no.cor == PRETO)

    visitar(arvore.raiz)
    assert vistos == sorted(esperado)
    assert arvore.em_ordem() == [esperado[k] for k in sorted(esperado)]
    assert len(arvore) == len(esperado)
    assert arvore.altura() <= 2 * math.log2(len(esperado) + 1)


@pytest.mark.parametrize('semente', [0, 7, 36, 99])
def test_insercoes_remocoes_mistas_e_esvaziamento(semente):
    rng = random.Random(semente)
    arvore = ArvoreRubroNegra()
    esperado = {}
    for _ in range(1800):
        chave = rng.randrange(300)
        if chave in esperado:
            valor, est = arvore.remover(chave)
            assert valor == esperado.pop(chave)
            assert est.rotacoes <= 3
        else:
            esperado[chave] = f'v{chave}'
            est = arvore.inserir(chave, esperado[chave])
            assert est.rotacoes <= 2
        verificar(arvore, esperado)
    chaves = list(esperado)
    rng.shuffle(chaves)
    for chave in chaves:
        valor, est = arvore.remover(chave)
        assert valor == esperado.pop(chave)
        assert est.rotacoes <= 3
        verificar(arvore, esperado)


@pytest.mark.parametrize('reverso', [False, True])
def test_insercao_ordenada_de_dez_mil_chaves(reverso):
    arvore = ArvoreRubroNegra()
    for chave in sorted(range(10_000), reverse=reverso):
        assert arvore.inserir(chave, chave).rotacoes <= 2
    verificar(arvore, {i: i for i in range(10_000)})


@pytest.mark.parametrize('sequencia', [[30, 20, 10], [10, 20, 30], [30, 10, 20], [10, 30, 20]])
def test_rotacoes_e_recoloracoes(sequencia):
    arvore = ArvoreRubroNegra()
    assert arvore.inserir(sequencia[0], sequencia[0]).recoloracoes == 1
    arvore.inserir(sequencia[1], sequencia[1])
    est = arvore.inserir(sequencia[2], sequencia[2])
    assert est.rotacoes == (1 if sequencia in ([30, 20, 10], [10, 20, 30]) else 2)
    assert est.recoloracoes == 2
    assert arvore.raiz.chave == 20
    assert len([e for e in est.eventos if e.startswith('rotação')]) == est.rotacoes
    verificar(arvore, {k: k for k in sequencia})


def test_erros_nao_modificam_arvore():
    arvore = ArvoreRubroNegra()
    for k in [5, 3, 8]:
        arvore.inserir(k, k)
    antes = arvore.desenhar()
    with pytest.raises(ValueError):
        arvore.inserir(3, 'outro')
    with pytest.raises(KeyError):
        arvore.remover(4)
    assert arvore.desenhar() == antes
    verificar(arvore, {k: k for k in [5, 3, 8]})
