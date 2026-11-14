import pytest

from radar import ALTITUDE_MAXIMA, Aviao, carregar_csv, salvar_csv


@pytest.mark.parametrize("codigo,altitude", [
    ("GL1234", 9000), ("GLO12345", 9000), ("1234GLO", 9000), ("", 9000),
    (None, 9000), ("GLO1234", -1), ("GLO1234", ALTITUDE_MAXIMA + 1),
    ("GLO1234", "9000"), ("GLO1234", 9000.5), ("GLO1234", True),
])
def test_validacoes(codigo, altitude):
    with pytest.raises(ValueError):
        Aviao(codigo, altitude)


def test_normaliza_codigo_e_aceita_limites():
    assert Aviao(" glo1234 ", 0).codigo == "GLO1234"
    assert Aviao("AZU1", ALTITUDE_MAXIMA).altitude == ALTITUDE_MAXIMA


def test_chave_ordena_por_altitude_e_desempata_pelo_codigo():
    avioes = [Aviao("TAM3054", 9000), Aviao("AZU4567", 9000), Aviao("GLO1234", 8000)]
    assert [a.codigo for a in sorted(avioes, key=lambda a: a.chave)] == [
        "GLO1234", "AZU4567", "TAM3054",
    ]


def test_csv_ida_e_volta(tmp_path):
    caminho = tmp_path / "voos.csv"
    avioes = [Aviao("GLO1234", 9000), Aviao("AZU4567", 9200), Aviao("TAM3054", 0)]
    salvar_csv(caminho, avioes)
    assert carregar_csv(caminho) == avioes


@pytest.mark.parametrize("conteudo", [
    "",
    "voo,altura\nGLO1234,9000\n",
    "codigo,altitude\nGLO1234,9000\nAZU4567,abc\n",
    "codigo,altitude\nGLO1234\n",
    "codigo,altitude\nGLO1234,9000,extra\n",
    "codigo,altitude\nGLO1234,9000\nglo1234,9500\n",
])
def test_csv_invalido(tmp_path, conteudo):
    caminho = tmp_path / "voos.csv"
    caminho.write_text(conteudo, encoding="utf-8")
    with pytest.raises(ValueError):
        carregar_csv(caminho)


def test_csv_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError):
        carregar_csv(tmp_path / "nao_existe.csv")
