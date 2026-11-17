import subprocess
import sys
from pathlib import Path

import pytest

from casos import analisar


def test_contagens_conhecidas_e_extremos_de_busca():
    resultados = analisar([3], amostras=2, semente=7)
    assert len(resultados) == 8
    for r in resultados:
        assert r.altura == r.busca_pior == 2
        assert r.busca_melhor == 1
        assert r.busca_media == pytest.approx(5 / 3)
        assert r.busca_ausente_media == 2
        assert r.insercao_comparacoes == 3
        assert r.remocao_comparacoes >= 3
        if r.carga != 'aleatoria':
            assert r.insercao_rotacoes == 1
        if r.arvore == 'AVL':
            assert r.insercao_recoloracoes == r.remocao_recoloracoes == 0


def test_reprodutibilidade_e_cargas():
    a = analisar([1, 31], amostras=3, semente=36)
    assert a == analisar([1, 31], amostras=3, semente=36)
    for r in a:
        assert r.busca_melhor == 1
        assert r.busca_pior == r.altura
        assert 1 <= r.busca_media <= r.altura
        assert r.insercao_rotacoes <= 2 * r.n
        if r.arvore == 'Rubro-Negra':
            assert r.remocao_rotacoes <= 3 * r.n
        if r.n == 1:
            assert r.insercao_comparacoes == 0
            assert r.remocao_comparacoes == 1
            assert r.insercao_rotacoes == r.remocao_rotacoes == 0


@pytest.mark.parametrize('tamanhos,amostras', [([], 1), ([0], 1), ([-1], 1), ([3], 0)])
def test_parametros_invalidos(tamanhos, amostras):
    with pytest.raises(ValueError):
        analisar(tamanhos, amostras)


def test_cli_e_import_sem_efeitos():
    pasta = Path(__file__).parent
    importar = subprocess.run([sys.executable, '-c', 'import casos'], cwd=pasta,
                              capture_output=True, text=True, check=True)
    assert importar.stdout == ''
    executar = subprocess.run([sys.executable, str(pasta / 'casos.py'), '--tamanhos', '7',
                              '--amostras', '2'], capture_output=True, text=True, check=True)
    for texto in ['AVL', 'Rubro-Negra', 'crescente', 'decrescente', 'aleatoria', 'INTERPRETAÇÃO']:
        assert texto in executar.stdout
