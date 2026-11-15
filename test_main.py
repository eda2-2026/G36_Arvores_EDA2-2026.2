import subprocess
import sys
from pathlib import Path

import pytest

from radar import carregar_csv

MAIN = str(Path(__file__).with_name('main.py'))


@pytest.mark.parametrize('tipo', ['avl', 'rn'])
def test_cli_ciclo_completo(tipo, tmp_path):
    caminho = tmp_path / 'voos.csv'
    entradas = '\n'.join([
        '1', 'GLO1', '9000', '1', 'AZU1', '9200',
        '2', 'GLO1', '9100', '4', '5', '9000', '9300', '6', '8',
        '7', '1', '0', '36', '3', 'AZU1', '0', '',
    ])
    processo = subprocess.run([sys.executable, MAIN, '--arvore', tipo, '--dados', str(caminho)],
                              input=entradas, text=True, capture_output=True, timeout=10)
    assert processo.returncode == 0, processo.stderr
    for trecho in ['ALERTA:', 'Ciclo 1', 'Altura:', 'Dados salvos.', 'Avião retirado']:
        assert trecho in processo.stdout
    assert [(a.codigo, a.altitude) for a in carregar_csv(caminho)] == [('GLO1', 9100)]


def test_cli_erros_e_eof_nao_sobrescrevem_dados(tmp_path):
    caminho = tmp_path / 'voos.csv'
    original = 'codigo,altitude\nGLO1,9000\n'
    caminho.write_text(original)
    processo = subprocess.run([sys.executable, MAIN, '--dados', str(caminho)],
                              input='1\nAZU1\ntexto\n2\nGLO1\n-1\n9\n', text=True,
                              capture_output=True, timeout=10)
    assert processo.returncode == 0
    assert 'Erro:' in processo.stdout and 'Opção inválida.' in processo.stdout
    assert 'Encerrado sem salvar' in processo.stdout
    assert caminho.read_text() == original


def test_cli_csv_invalido(tmp_path):
    caminho = tmp_path / 'voos.csv'
    caminho.write_text('invalido\n')
    processo = subprocess.run([sys.executable, MAIN, '--dados', str(caminho)],
                              text=True, capture_output=True, timeout=10)
    assert processo.returncode == 1
    assert 'Erro ao carregar' in processo.stdout
    assert caminho.read_text() == 'invalido\n'
