"""Rubro-Negra clássica: inserção e remoção com rotações e recolorações.

Folhas ausentes compartilham uma sentinela preta. Recolorações contam mudanças
reais de cor de nós existentes, não a cor inicial nem atribuições à sentinela.
"""

from arvore_base import ConsultasArvore, Estatisticas

VERMELHO = "V"
PRETO = "P"


class No:
    def __init__(self, chave=None, valor=None, cor=PRETO, sentinela=False):
        self.chave, self.valor, self.cor = chave, valor, cor
        self.esquerda = self.direita = self.pai = self
        self.sentinela = sentinela

    def __bool__(self):
        return not self.sentinela


class ArvoreRubroNegra(ConsultasArvore):
    def __init__(self):
        self.nil = No(sentinela=True)
        self.raiz = self.nil
        self._tamanho = 0

    def __len__(self):
        return self._tamanho

    def altura(self):
        """Altura calculada em O(n), destinada à visualização e análise."""
        def visitar(no):
            return 0 if not no else 1 + max(visitar(no.esquerda), visitar(no.direita))
        return visitar(self.raiz)

    def _cor(self, no, cor, est):
        if no and no.cor != cor:
            est.recoloracoes += 1
            est.eventos.append(f"recoloração de {no.chave}: {no.cor} -> {cor}")
            no.cor = cor

    def _girar_esquerda(self, no, est):
        nova = no.direita
        no.direita = nova.esquerda
        if nova.esquerda:
            nova.esquerda.pai = no
        nova.pai = no.pai
        if not no.pai:
            self.raiz = nova
        elif no is no.pai.esquerda:
            no.pai.esquerda = nova
        else:
            no.pai.direita = nova
        nova.esquerda = no
        no.pai = nova
        est.rotacoes += 1
        est.eventos.append(f"rotação à esquerda em {no.chave}")

    def _girar_direita(self, no, est):
        nova = no.esquerda
        no.esquerda = nova.direita
        if nova.direita:
            nova.direita.pai = no
        nova.pai = no.pai
        if not no.pai:
            self.raiz = nova
        elif no is no.pai.direita:
            no.pai.direita = nova
        else:
            no.pai.esquerda = nova
        nova.direita = no
        no.pai = nova
        est.rotacoes += 1
        est.eventos.append(f"rotação à direita em {no.chave}")

    def inserir(self, chave, valor):
        est = Estatisticas()
        pai, atual = self.nil, self.raiz
        while atual:
            pai = atual
            est.comparacoes += 1
            if chave < atual.chave:
                atual = atual.esquerda
            elif chave > atual.chave:
                atual = atual.direita
            else:
                raise ValueError(f"Chave já existe: {chave}.")
        no = No(chave, valor, VERMELHO)
        no.esquerda = no.direita = self.nil
        no.pai = pai
        if not pai:
            self.raiz = no
        elif chave < pai.chave:
            pai.esquerda = no
        else:
            pai.direita = no
        self._tamanho += 1
        self._corrigir_insercao(no, est)
        return est

    def _corrigir_insercao(self, no, est):
        while no.pai.cor == VERMELHO:
            pai, avo = no.pai, no.pai.pai
            esquerda = pai is avo.esquerda
            tio = avo.direita if esquerda else avo.esquerda
            if tio.cor == VERMELHO:
                self._cor(pai, PRETO, est)
                self._cor(tio, PRETO, est)
                self._cor(avo, VERMELHO, est)
                no = avo
            else:
                if esquerda:
                    if no is pai.direita:
                        no = pai
                        self._girar_esquerda(no, est)
                    self._cor(no.pai, PRETO, est)
                    self._cor(no.pai.pai, VERMELHO, est)
                    self._girar_direita(no.pai.pai, est)
                else:
                    if no is pai.esquerda:
                        no = pai
                        self._girar_direita(no, est)
                    self._cor(no.pai, PRETO, est)
                    self._cor(no.pai.pai, VERMELHO, est)
                    self._girar_esquerda(no.pai.pai, est)
        self._cor(self.raiz, PRETO, est)

    def _transplantar(self, antigo, novo):
        if not antigo.pai:
            self.raiz = novo
        elif antigo is antigo.pai.esquerda:
            antigo.pai.esquerda = novo
        else:
            antigo.pai.direita = novo
        novo.pai = antigo.pai  # Inclusive nil: necessário durante a correção.

    def remover(self, chave):
        est = Estatisticas()
        no = self.raiz
        while no:
            est.comparacoes += 1
            if chave < no.chave:
                no = no.esquerda
            elif chave > no.chave:
                no = no.direita
            else:
                break
        if not no:
            raise KeyError(chave)
        valor = no.valor
        substituto = no
        cor_original = substituto.cor
        if not no.esquerda:
            filho = no.direita
            self._transplantar(no, filho)
        elif not no.direita:
            filho = no.esquerda
            self._transplantar(no, filho)
        else:
            substituto = no.direita
            while substituto.esquerda:
                substituto = substituto.esquerda
            cor_original = substituto.cor
            filho = substituto.direita
            if substituto.pai is no:
                filho.pai = substituto
            else:
                self._transplantar(substituto, filho)
                substituto.direita = no.direita
                substituto.direita.pai = substituto
            self._transplantar(no, substituto)
            substituto.esquerda = no.esquerda
            substituto.esquerda.pai = substituto
            self._cor(substituto, no.cor, est)
        self._tamanho -= 1
        if cor_original == PRETO:
            self._corrigir_remocao(filho, est)
        self.nil.pai = self.nil
        return valor, est

    def _corrigir_remocao(self, no, est):
        while no is not self.raiz and no.cor == PRETO:
            esquerda = no is no.pai.esquerda
            irmao = no.pai.direita if esquerda else no.pai.esquerda
            girar = self._girar_esquerda if esquerda else self._girar_direita
            girar_oposto = self._girar_direita if esquerda else self._girar_esquerda
            if irmao.cor == VERMELHO:
                self._cor(irmao, PRETO, est)
                self._cor(no.pai, VERMELHO, est)
                girar(no.pai, est)
                irmao = no.pai.direita if esquerda else no.pai.esquerda
            perto = irmao.esquerda if esquerda else irmao.direita
            longe = irmao.direita if esquerda else irmao.esquerda
            if perto.cor == PRETO and longe.cor == PRETO:
                self._cor(irmao, VERMELHO, est)
                no = no.pai
            else:
                if longe.cor == PRETO:
                    self._cor(perto, PRETO, est)
                    self._cor(irmao, VERMELHO, est)
                    girar_oposto(irmao, est)
                    irmao = no.pai.direita if esquerda else no.pai.esquerda
                self._cor(irmao, no.pai.cor, est)
                self._cor(no.pai, PRETO, est)
                self._cor(irmao.direita if esquerda else irmao.esquerda, PRETO, est)
                girar(no.pai, est)
                no = self.raiz
        self._cor(no, PRETO, est)
