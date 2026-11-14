"""Modelo de avião do setor aéreo e leitura/gravação em CSV."""

import csv
import re
from dataclasses import dataclass
from pathlib import Path

CAMPOS_CSV = ("codigo", "altitude")
ALTITUDE_MAXIMA = 15000
SEPARACAO_MINIMA = 300


@dataclass(frozen=True)
class Aviao:
    codigo: str
    altitude: int

    def __post_init__(self) -> None:
        if not isinstance(self.codigo, str):
            raise ValueError("Código deve ser um texto, ex.: GLO1234.")
        codigo = self.codigo.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}[0-9]{1,4}", codigo):
            raise ValueError("Código deve ter 3 letras e até 4 números, ex.: GLO1234.")
        object.__setattr__(self, "codigo", codigo)
        if type(self.altitude) is not int or not 0 <= self.altitude <= ALTITUDE_MAXIMA:
            raise ValueError(f"Altitude deve ser um inteiro de 0 a {ALTITUDE_MAXIMA} m.")

    @property
    def chave(self) -> tuple[int, str]:
        return (self.altitude, self.codigo)


def salvar_csv(caminho: str | Path, avioes: list[Aviao]) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(CAMPOS_CSV)
        for aviao in avioes:
            escritor.writerow((aviao.codigo, aviao.altitude))


def carregar_csv(caminho: str | Path) -> list[Aviao]:
    """Lê todo o arquivo antes de devolver; qualquer erro de formato gera ValueError."""
    avioes = []
    codigos = set()
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        try:
            if leitor.fieldnames != list(CAMPOS_CSV):
                raise ValueError(f"Cabeçalho CSV esperado: {','.join(CAMPOS_CSV)}")
            for linha in leitor:
                try:
                    if None in linha or any(valor is None for valor in linha.values()):
                        raise ValueError("Quantidade de campos inválida.")
                    aviao = Aviao(linha["codigo"], int(linha["altitude"]))
                    if aviao.codigo in codigos:
                        raise ValueError(f"Código repetido: {aviao.codigo}.")
                    codigos.add(aviao.codigo)
                    avioes.append(aviao)
                except ValueError as erro:
                    raise ValueError(f"CSV, linha {leitor.line_num}: {erro}") from erro
        except csv.Error as erro:
            raise ValueError(f"CSV inválido, linha {leitor.line_num}: {erro}") from erro
    return avioes
