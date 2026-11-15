"""Modelo de avião do setor aéreo e leitura/gravação em CSV."""

import csv
import re
import random
from dataclasses import dataclass
from pathlib import Path

from arvore_base import Estatisticas
from avl import ArvoreAVL
from rubro_negra import ArvoreRubroNegra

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


@dataclass(frozen=True)
class Alerta:
    primeiro: Aviao
    segundo: Aviao

    @property
    def separacao(self) -> int:
        return abs(self.primeiro.altitude - self.segundo.altitude)


@dataclass
class Operacao:
    aviao: Aviao
    estatisticas: Estatisticas
    alertas: list[Alerta]


def somar_estatisticas(destino: Estatisticas, origem: Estatisticas) -> None:
    destino.comparacoes += origem.comparacoes
    destino.rotacoes += origem.rotacoes
    destino.recoloracoes += origem.recoloracoes
    destino.eventos.extend(origem.eventos)


class SetorAereo:
    """Árvore por (altitude, código) e índice auxiliar por código de voo.

    Alertas são uma simulação didática exclusivamente de separação vertical.
    Cada mutação verifica os vizinhos imediatos da nova posição, não todos os
    pares de aviões. Persistência é explícita pelo método salvar.
    """

    def __init__(self, tipo: str = "avl") -> None:
        tipos = {"avl": ArvoreAVL, "rn": ArvoreRubroNegra}
        if tipo not in tipos:
            raise ValueError("Tipo deve ser 'avl' ou 'rn'.")
        self.tipo = tipo
        self.arvore = tipos[tipo]()
        self._avioes: dict[str, Aviao] = {}

    def __len__(self) -> int:
        return len(self._avioes)

    def obter(self, codigo: str) -> Aviao:
        codigo = Aviao(codigo, 0).codigo
        if codigo not in self._avioes:
            raise KeyError(f"Voo não encontrado: {codigo}.")
        return self._avioes[codigo]

    def _alertas_vizinhos(self, aviao: Aviao, est: Estatisticas) -> list[Alerta]:
        alertas = []
        for consultar in (self.arvore.antecessor, self.arvore.sucessor):
            vizinho, busca = consultar(aviao.chave)
            somar_estatisticas(est, busca)
            if vizinho is not None and abs(aviao.altitude - vizinho.altitude) < SEPARACAO_MINIMA:
                primeiro, segundo = sorted((aviao, vizinho), key=lambda a: a.chave)
                alertas.append(Alerta(primeiro, segundo))
        return alertas

    def registrar(self, codigo: str, altitude: int) -> Operacao:
        aviao = Aviao(codigo, altitude)
        if aviao.codigo in self._avioes:
            raise ValueError(f"Código já registrado: {aviao.codigo}.")
        est = self.arvore.inserir(aviao.chave, aviao)
        self._avioes[aviao.codigo] = aviao
        return Operacao(aviao, est, self._alertas_vizinhos(aviao, est))

    def mudar_altitude(self, codigo: str, altitude: int) -> Operacao:
        anterior = self.obter(codigo)
        novo = Aviao(anterior.codigo, altitude)  # Valida antes de remover.
        est = Estatisticas()
        if anterior.altitude != altitude:
            _, remocao = self.arvore.remover(anterior.chave)
            somar_estatisticas(est, remocao)
            somar_estatisticas(est, self.arvore.inserir(novo.chave, novo))
            self._avioes[novo.codigo] = novo
        return Operacao(novo, est, self._alertas_vizinhos(novo, est))

    def retirar(self, codigo: str) -> Operacao:
        aviao = self.obter(codigo)
        _, est = self.arvore.remover(aviao.chave)
        del self._avioes[aviao.codigo]
        return Operacao(aviao, est, [])

    def listar(self) -> list[Aviao]:
        return self.arvore.em_ordem()

    def faixa(self, minima: int, maxima: int) -> tuple[list[Aviao], Estatisticas]:
        for altitude in (minima, maxima):
            if type(altitude) is not int or not 0 <= altitude <= ALTITUDE_MAXIMA:
                raise ValueError(f"Limites devem ser inteiros de 0 a {ALTITUDE_MAXIMA} m.")
        if minima > maxima:
            raise ValueError("A altitude mínima não pode superar a máxima.")
        return self.arvore.faixa((minima, ""), (maxima, "\uffff"))

    def alertas(self) -> list[Alerta]:
        """Todos os pares adjacentes em conflito, sem duplicatas, em O(n)."""
        avioes = self.listar()
        return [Alerta(a, b) for a, b in zip(avioes, avioes[1:])
                if b.altitude - a.altitude < SEPARACAO_MINIMA]

    def simular(self, ciclos: int, passo: int = 300, semente: int = 36) -> list[list[Operacao]]:
        """Atualiza sequencialmente os voos por código em cada ciclo.

        Variação uniforme inteira entre -passo e +passo, limitada a 0..15000 m.
        Os alertas refletem o instante de cada atualização, não só o fim do ciclo.
        """
        if type(ciclos) is not int or ciclos < 1:
            raise ValueError("Ciclos deve ser um inteiro positivo.")
        if type(passo) is not int or not 0 <= passo <= ALTITUDE_MAXIMA:
            raise ValueError(f"Passo deve ser um inteiro de 0 a {ALTITUDE_MAXIMA} m.")
        gerador = random.Random(semente)
        historico = []
        for _ in range(ciclos):
            operacoes = []
            for codigo in sorted(self._avioes):
                atual = self._avioes[codigo]
                altitude = min(ALTITUDE_MAXIMA, max(0, atual.altitude + gerador.randint(-passo, passo)))
                operacoes.append(self.mudar_altitude(codigo, altitude))
            historico.append(operacoes)
        return historico

    def carregar(self, caminho: str | Path) -> Estatisticas:
        """Substitui o setor somente após validar e construir a nova árvore."""
        avioes = carregar_csv(caminho)
        novo = SetorAereo(self.tipo)
        est = Estatisticas()
        for aviao in avioes:
            somar_estatisticas(est, novo.registrar(aviao.codigo, aviao.altitude).estatisticas)
        self.arvore, self._avioes = novo.arvore, novo._avioes
        return est

    def salvar(self, caminho: str | Path) -> None:
        salvar_csv(caminho, self.listar())
