# G36_Arvores_EDA2 - ControleAereo

Sistema de linha de comando (CLI) em Python que simula o controle de tráfego aéreo
de um setor do espaço aéreo, com os aviões organizados por altitude em árvores balanceadas: AVL e Rubro-Negra.

O objetivo do trabalho é aplicar as árvores estudadas em EDA2, implementando as
árvores AVL e Rubro-Negra e comparando sua complexidade e seu desempenho conforme a
quantidade de aviões cresce.

## Vídeo de apresentação

_a gravar_

## Alunos

| Matrícula | Nome                           |
| --------- | ------------------------------ |
| 231011328 | Felipe de Aquino Campelo       |
| 232000688 | Arthur Palhares Ferreira Silva |

## Descrição

Cada avião tem um código de voo (ex.: `GLO1234`) e uma altitude em metros. A chave
da árvore é o par altitude e código, então os aviões ficam sempre ordenados do mais
baixo para o mais alto, mesmo quando dois estão na mesma altitude.

É possível registrar um avião, mudar a altitude, retirá-lo do setor (pouso ou saída),
listar os aviões de uma faixa de altitude e simular vários ciclos em que os aviões
sobem e descem. A cada mudança, o sistema compara o avião com o vizinho de cima e o
de baixo na árvore e emite um alerta quando a separação vertical é menor que 300 m.
A árvore pode ser desenhada no terminal, com as rotações feitas em cada operação.
Os dados são persistidos em arquivo CSV.

## Estruturas

- Árvore AVL: árvore binária de busca que guarda a altura de cada nó e, quando o
  fator de balanceamento passa de 1 ou -1, faz rotações simples ou duplas
  (LL, RR, LR, RL). A altura fica em O(log n).
- Árvore Rubro-Negra: cada nó é vermelho ou preto; nenhum vermelho tem filho
  vermelho e todos os caminhos da raiz às folhas têm o mesmo número de nós pretos.
  O balanceamento é mais frouxo que o da AVL (altura até 2 log₂(n + 1)), mas a
  inserção faz no máximo 2 rotações e a remoção no máximo 3.
- As duas árvores têm a mesma interface, e o setor aéreo pode usar qualquer uma.
  O experimento compara a altura e as buscas, mais rápidas na AVL, com as rotações
  em mudanças de altitude, menos frequentes na Rubro-Negra.
- Mudar a altitude é remover e inserir de novo, em O(log n) nas duas árvores.
- O alerta usa o antecessor e o sucessor do avião, em O(log n), sem comparar com
  todos os outros aviões.
- A listagem de uma faixa de altitude custa O(log n + k), sendo k o número de aviões
  encontrados.
- Cada operação informa o número de comparações, de rotações e, na Rubro-Negra,
  de recolorações realizadas.

## Como executar

Requisitos: Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Testes automatizados:

```bash
python -m pytest
```

Análise dos casos e experimento de desempenho:

```bash
python casos.py
python benchmark.py
```

Os gráficos de altura, comparações, rotações e tempo ficam em `resultados/`.

## Estrutura do projeto

```
main.py            CLI com menu interativo
avl.py             árvore AVL com contadores de comparações e rotações
rubro_negra.py     árvore Rubro-Negra com contadores de comparações, rotações e recolorações
radar.py           avião, validações, setor aéreo, alertas e CSV
casos.py           melhor, médio e pior caso
benchmark.py       experimento de desempenho e gráficos
voos.csv           base de exemplo
test_*.py          testes automatizados
resultados/        medições e gráficos do benchmark
```
