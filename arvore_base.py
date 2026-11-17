"""Contadores e consultas compartilhados pelas árvores balanceadas."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Estatisticas:
    comparacoes: int = 0
    rotacoes: int = 0
    recoloracoes: int = 0
    eventos: list[str] = field(default_factory=list)


class ConsultasArvore:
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

        def visitar(no) -> None:
            if not no:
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
        pilha = []
        no = self.raiz
        while pilha or no:
            while no:
                pilha.append(no)
                no = no.esquerda
            no = pilha.pop()
            valores.append(no.valor)
            no = no.direita
        return valores

    def desenhar(self) -> str:
        """Desenho lateral com ligações: filhos direitos acima, esquerdos abaixo."""
        if not self.raiz:
            return "(árvore vazia)"
        linhas = []

        def rotulo(no) -> str:
            if isinstance(no.chave, tuple):
                altitude, codigo = no.chave
                texto = f"{codigo:<7} {altitude:>6,} m".replace(",", ".")
            else:
                texto = str(no.chave)
            detalhe = no.cor if hasattr(no, "cor") else f"h={no.altura}"
            return f"{texto}  [{detalhe}]"

        def visitar(no, prefixo, lado):
            if not no:
                return
            visitar(no.direita, prefixo + ("│   " if lado == "esq" else "    "), "dir")
            ligacao = {"raiz": "", "dir": "┌── ", "esq": "└── "}[lado]
            linhas.append(f"{prefixo}{ligacao}{rotulo(no)}")
            visitar(no.esquerda, prefixo + ("│   " if lado == "dir" else "    "), "esq")

        visitar(self.raiz, "", "raiz")
        return "\n".join(linhas)
