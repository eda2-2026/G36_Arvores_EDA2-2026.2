"""Árvore AVL com contadores de comparações e rotações.

Cada nó visitado conta uma comparação de chave (comparação de três vias).
As operações devolvem Estatisticas com os contadores e as rotações feitas.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Estatisticas:
    comparacoes: int = 0
    rotacoes: int = 0
    recoloracoes: int = 0
    eventos: list[str] = field(default_factory=list)


class No:
    __slots__ = ("chave", "valor", "esquerda", "direita", "altura")

    def __init__(self, chave: Any, valor: Any) -> None:
        self.chave = chave
        self.valor = valor
        self.esquerda: No | None = None
        self.direita: No | None = None
        self.altura = 1


def _altura(no: No | None) -> int:
    return no.altura if no else 0


def _atualizar(no: No) -> None:
    no.altura = 1 + max(_altura(no.esquerda), _altura(no.direita))


def _fator(no: No) -> int:
    return _altura(no.esquerda) - _altura(no.direita)


class ArvoreAVL:
    def __init__(self) -> None:
        self.raiz: No | None = None
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    def altura(self) -> int:
        return _altura(self.raiz)

    def inserir(self, chave: Any, valor: Any) -> Estatisticas:
        """Chave repetida gera ValueError e não altera a árvore."""
        est = Estatisticas()
        self.raiz = self._inserir(self.raiz, chave, valor, est)
        self._tamanho += 1
        return est

    def _inserir(self, no: No | None, chave: Any, valor: Any, est: Estatisticas) -> No:
        if no is None:
            return No(chave, valor)
        est.comparacoes += 1
        if chave < no.chave:
            no.esquerda = self._inserir(no.esquerda, chave, valor, est)
        elif chave > no.chave:
            no.direita = self._inserir(no.direita, chave, valor, est)
        else:
            raise ValueError(f"Chave já existe: {chave}.")
        return self._balancear(no, est)

    def remover(self, chave: Any) -> tuple[Any, Estatisticas]:
        """Devolve o valor removido; chave inexistente gera KeyError."""
        est = Estatisticas()
        removido: list[Any] = []
        self.raiz = self._remover(self.raiz, chave, est, removido)
        self._tamanho -= 1
        return removido[0], est

    def _remover(self, no: No | None, chave: Any, est: Estatisticas, removido: list) -> No | None:
        if no is None:
            raise KeyError(chave)
        est.comparacoes += 1
        if chave < no.chave:
            no.esquerda = self._remover(no.esquerda, chave, est, removido)
        elif chave > no.chave:
            no.direita = self._remover(no.direita, chave, est, removido)
        else:
            removido.append(no.valor)
            if no.esquerda is None or no.direita is None:
                return no.esquerda or no.direita
            sucessor = no.direita
            while sucessor.esquerda:
                sucessor = sucessor.esquerda
            no.chave, no.valor = sucessor.chave, sucessor.valor
            no.direita = self._remover(no.direita, sucessor.chave, est, [])
        return self._balancear(no, est)

    def _balancear(self, no: No, est: Estatisticas) -> No:
        _atualizar(no)
        fator = _fator(no)
        if fator > 1:
            if _fator(no.esquerda) < 0:
                no.esquerda = self._girar_esquerda(no.esquerda, est)
                est.eventos.append(f"rotação LR em {no.chave}")
            else:
                est.eventos.append(f"rotação LL em {no.chave}")
            return self._girar_direita(no, est)
        if fator < -1:
            if _fator(no.direita) > 0:
                no.direita = self._girar_direita(no.direita, est)
                est.eventos.append(f"rotação RL em {no.chave}")
            else:
                est.eventos.append(f"rotação RR em {no.chave}")
            return self._girar_esquerda(no, est)
        return no

    def _girar_direita(self, no: No, est: Estatisticas) -> No:
        nova_raiz = no.esquerda
        no.esquerda = nova_raiz.direita
        nova_raiz.direita = no
        _atualizar(no)
        _atualizar(nova_raiz)
        est.rotacoes += 1
        return nova_raiz

    def _girar_esquerda(self, no: No, est: Estatisticas) -> No:
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda
        nova_raiz.esquerda = no
        _atualizar(no)
        _atualizar(nova_raiz)
        est.rotacoes += 1
        return nova_raiz

    def buscar(self, chave: Any) -> tuple[Any, Estatisticas]:
        """Devolve o valor ou None se a chave não existir."""
        est = Estatisticas()
        no = self.raiz
        while no:
            est.comparacoes += 1
            if chave < no.chave:
                no = no.esquerda
            elif chave > no.chave:
                no = no.direita
            else:
                return no.valor, est
        return None, est

    def antecessor(self, chave: Any) -> tuple[Any, Estatisticas]:
        """Valor da maior chave menor que `chave` (que não precisa estar na árvore)."""
        est = Estatisticas()
        no, candidato = self.raiz, None
        while no:
            est.comparacoes += 1
            if no.chave < chave:
                candidato = no
                no = no.direita
            else:
                no = no.esquerda
        return (candidato.valor if candidato else None), est

    def sucessor(self, chave: Any) -> tuple[Any, Estatisticas]:
        """Valor da menor chave maior que `chave` (que não precisa estar na árvore)."""
        est = Estatisticas()
        no, candidato = self.raiz, None
        while no:
            est.comparacoes += 1
            if no.chave > chave:
                candidato = no
                no = no.esquerda
            else:
                no = no.direita
        return (candidato.valor if candidato else None), est

    def faixa(self, inicio: Any, fim: Any) -> tuple[list[Any], Estatisticas]:
        """Valores com inicio <= chave <= fim, em ordem; só desce onde pode haver resultado."""
        est = Estatisticas()
        encontrados: list[Any] = []

        def visitar(no: No | None) -> None:
            if no is None:
                return
            est.comparacoes += 1
            if inicio < no.chave:
                visitar(no.esquerda)
            if inicio <= no.chave <= fim:
                encontrados.append(no.valor)
            if no.chave < fim:
                visitar(no.direita)

        visitar(self.raiz)
        return encontrados, est

    def em_ordem(self) -> list[Any]:
        valores: list[Any] = []
        pilha: list[No] = []
        no = self.raiz
        while pilha or no:
            while no:
                pilha.append(no)
                no = no.esquerda
            no = pilha.pop()
            valores.append(no.valor)
            no = no.direita
        return valores
