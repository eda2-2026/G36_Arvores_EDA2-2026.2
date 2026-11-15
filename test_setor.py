import pytest

from avl import ArvoreAVL
from radar import Aviao, SetorAereo, salvar_csv
from rubro_negra import ArvoreRubroNegra


@pytest.mark.parametrize('classe', [ArvoreAVL, ArvoreRubroNegra])
def test_consultas_compartilhadas(classe):
    arvore = classe()
    assert arvore.buscar(0)[0] is None
    assert arvore.faixa(0, 10)[0] == []
    assert arvore.antecessor(0)[0] is None
    assert arvore.sucessor(0)[0] is None
    assert arvore.desenhar() == '(árvore vazia)'
    for k in [30, 10, 50, 20, 40]:
        arvore.inserir(k, f'v{k}')
    for k in [10, 20, 30, 40, 50]:
        valor, est = arvore.buscar(k)
        assert valor == f'v{k}'
        assert 1 <= est.comparacoes <= arvore.altura()
    assert arvore.faixa(20, 40)[0] == ['v20', 'v30', 'v40']
    assert arvore.faixa(40, 20)[0] == []
    assert arvore.antecessor(30)[0] == 'v20'
    assert arvore.sucessor(30)[0] == 'v40'
    assert arvore.antecessor(35)[0] == 'v30'
    assert arvore.sucessor(35)[0] == 'v40'
    assert arvore.antecessor(10)[0] is None
    assert arvore.sucessor(50)[0] is None
    assert '30' in arvore.desenhar()


@pytest.fixture(params=['avl', 'rn'])
def setor(request):
    return SetorAereo(request.param)


def test_registro_empates_limite_alertas_e_mudanca(setor):
    setor.registrar('GLO1', 9000)
    assert setor.registrar('AZU1', 9300).alertas == []
    op = setor.registrar('TAM1', 9000)
    assert [(a.primeiro.codigo, a.segundo.codigo, a.separacao) for a in op.alertas] == [('GLO1', 'TAM1', 0)]
    op = setor.mudar_altitude(' tam1 ', 9299)
    assert {a.separacao for a in op.alertas} == {1, 299}
    assert op.estatisticas.comparacoes > 0
    assert [a.codigo for a in setor.listar()] == ['GLO1', 'TAM1', 'AZU1']
    assert [a.codigo for a in setor.faixa(9299, 9300)[0]] == ['TAM1', 'AZU1']
    assert len(setor.alertas()) == 2
    assert setor.retirar('TAM1').aviao.altitude == 9299
    assert setor.alertas() == []
    assert len(setor) == len(setor.arvore) == 2


def test_validacao_nao_corrompe_setor(setor):
    setor.registrar('GLO1', 9000)
    for operacao in [lambda: setor.registrar('glo1', 9500),
                     lambda: setor.mudar_altitude('GLO1', -1),
                     lambda: setor.mudar_altitude('GLO1', True),
                     lambda: setor.faixa(500, 0),
                     lambda: setor.faixa(0, 15001)]:
        with pytest.raises(ValueError):
            operacao()
    with pytest.raises(KeyError):
        setor.retirar('AZU1')
    with pytest.raises(KeyError):
        setor.mudar_altitude('AZU1', 9000)
    assert setor.listar() == [Aviao('GLO1', 9000)]
    assert len(setor.arvore) == 1
    op = setor.mudar_altitude('GLO1', 9000)
    assert op.estatisticas.rotacoes == 0


def test_csv_substituicao_atomica_e_salvamento(setor, tmp_path):
    setor.registrar('GLO1', 9000)
    caminho = tmp_path / 'voos.csv'
    caminho.write_text('codigo,altitude\nAZU1,1000\nTAM1,-1\n')
    with pytest.raises(ValueError):
        setor.carregar(caminho)
    with pytest.raises(FileNotFoundError):
        setor.carregar(tmp_path / 'ausente.csv')
    assert setor.listar() == [Aviao('GLO1', 9000)]
    setor.salvar(caminho)
    outro = SetorAereo(setor.tipo)
    outro.carregar(caminho)
    assert outro.listar() == setor.listar()
    salvar_csv(caminho, [Aviao('AZU1', 5000)])
    setor.carregar(caminho)
    assert setor.listar() == [Aviao('AZU1', 5000)]
    salvar_csv(caminho, [])
    setor.carregar(caminho)
    assert len(setor) == len(setor.arvore) == 0


def test_simulacao_reproduzivel_nas_duas_arvores():
    setores = [SetorAereo('avl'), SetorAereo('rn')]
    historias = []
    for setor in setores:
        for i, altitude in enumerate([0, 300, 1000, 9000, 15000]):
            setor.registrar(f'GLO{i}', altitude)
        historico = setor.simular(10, 500, 7)
        historias.append([[(op.aviao, op.alertas) for op in ciclo] for ciclo in historico])
        assert all(0 <= op.aviao.altitude <= 15000 for ciclo in historico for op in ciclo)
        assert len(setor) == len(setor.arvore) == 5
        assert setor.listar() == sorted([setor.obter(f'GLO{i}') for i in range(5)], key=lambda a: a.chave)
    assert historias[0] == historias[1]
    assert setores[0].listar() == setores[1].listar()


@pytest.mark.parametrize('ciclos,passo', [(0, 300), (True, 300), (2, -1), (2, 15001)])
def test_simulacao_invalida_nao_muda_estado(setor, ciclos, passo):
    setor.registrar('GLO1', 1000)
    with pytest.raises(ValueError):
        setor.simular(ciclos, passo)
    assert setor.obter('GLO1').altitude == 1000
