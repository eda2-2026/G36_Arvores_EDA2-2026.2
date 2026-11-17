# G36_Arvores_EDA2 - ControleAereo

Sistema de linha de comando em Python que simula um setor do espaço aéreo, com
aviões organizados por altitude em uma árvore AVL ou Rubro-Negra.

O objetivo é implementar as duas árvores estudadas em EDA2 e comparar sua
complexidade e seu desempenho conforme a quantidade de aviões cresce.

## Estado da entrega

Os testes acompanham cada bloco implementado.

| Bloco | Estado |
| ----- | ------ |
| 1. AVL, consultas, rotações e contadores | Implementado e testado |
| 2. Rubro-Negra, consultas, rotações e recolorações | Implementado e testado |
| 3. Setor aéreo, validações, alertas, simulação e CSV | Implementado e testado |
| 4. CLI, escolha da árvore e visualização no terminal | Implementado e testado |
| 5. Análise dos casos | Implementado e testado |
| 6. Benchmark, gráficos e apresentação | Pendente |

O sistema já pode ser demonstrado usando qualquer uma das árvores. Ainda faltam
`benchmark.py`, os resultados de tempo e gráficos e o vídeo. As considerações
teóricas abaixo não substituem essa etapa de comparação prática.

## Vídeo de apresentação

_A gravar._

## Alunos

| Matrícula | Nome                           |
| --------- | ------------------------------ |
| 231011328 | Felipe de Aquino Campelo       |
| 232000688 | Arthur Palhares Ferreira Silva |

## Como executar

Requisitos: Python 3.11+. A CLI usa apenas a biblioteca padrão.

```bash
python main.py --arvore avl
python main.py --arvore rn
```

Por padrão, os dados são carregados de `voos.csv`. Para experimentar sem alterar a
base de exemplo:

```bash
cp voos.csv /tmp/voos-demo.csv
python main.py --arvore rn --dados /tmp/voos-demo.csv
```

Se o arquivo não existir, o setor começa vazio. Se o CSV for inválido, a aplicação
informa o erro e encerra sem sobrescrevê-lo. A opção **0** salva e sai; **Ctrl+C**
ou fim da entrada encerram sem salvar as alterações da sessão. Um erro ao salvar
é exibido e o menu permanece aberto para que os dados em memória não sejam perdidos.

### Menu

| Opção | Ação |
| ----- | ---- |
| 1 | Registrar avião por código e altitude |
| 2 | Mudar a altitude de um voo |
| 3 | Retirar um avião do setor |
| 4 | Listar os aviões por altitude e código |
| 5 | Consultar uma faixa inclusiva de altitudes |
| 6 | Desenhar a árvore e informar sua altura |
| 7 | Simular ciclos de subida e descida |
| 8 | Mostrar alertas entre aviões adjacentes |
| 0 | Salvar o CSV e sair |

O desenho é lateral: filhos direitos aparecem acima e esquerdos abaixo. Na AVL,
`h` identifica a altura do nó; na Rubro-Negra, `V` e `P` representam vermelho e
preto. Para manter a leitura, o menu limita o desenho a 64 aviões. Cada alteração
exibe seus contadores e os eventos de rotação e recoloração realizados.

## Modelo e regras do setor

- Código: três letras e de um a quatro dígitos, como `GLO1234`. Espaços externos
  são removidos e letras são convertidas para maiúsculas. Códigos são únicos.
- Altitude: inteiro entre 0 e 15.000 metros.
- Chave da árvore: `(altitude, codigo)`, permitindo vários aviões na mesma altitude.
- Mudar a altitude remove a chave antiga e insere a nova. Uma entrada inválida é
  rejeitada antes de alterar o setor.
- Alertas: separação **menor que 300 m** entre vizinhos imediatos; exatamente
  300 m não gera alerta. Empates de altitude também geram alerta.
- Simulação: atualiza cada voo em ordem de código, com variação inteira aleatória
  entre `-passo` e `+passo`, limitada a 0..15.000 m. A mesma semente e o mesmo estado
  inicial reproduzem os movimentos nas duas árvores. O menu aceita de 1 a 100 ciclos.

Após registro ou mudança de altitude, o sistema consulta apenas o antecessor e o
sucessor da nova chave. Os alertas da simulação descrevem o instante de cada
atualização sequencial. A opção 8 mostra os pares adjacentes em conflito no estado
atual, sem duplicatas; ela não enumera todos os pares possíveis dentro de 300 m.
A retirada de um avião não aproxima os vizinhos remanescentes em altitude.

Este é um modelo didático de separação vertical: posição horizontal, velocidade,
trajetória e regras operacionais de controle aéreo não fazem parte do escopo.

O CSV usa UTF-8 e cabeçalho `codigo,altitude`. O carregamento valida todo o arquivo
antes de substituir o setor, inclusive códigos repetidos. O salvamento grava os
aviões em ordem de altitude. A forma exata da árvore pode mudar após recarregar,
pois a ordem de inserção pode ser diferente; o conteúdo é preservado.

## Estruturas e complexidade

A AVL guarda a altura de cada nó e usa rotações LL, RR, LR e RL. A Rubro-Negra
usa folhas sentinelas pretas, correção após inserção e remoção, raiz preta,
ausência de vermelhos consecutivos e igual altura negra nos caminhos às folhas.
Na implementação clássica usada aqui, a inserção faz no máximo duas rotações e
a remoção, três; recolorações podem se propagar ao longo da árvore.

As duas estruturas expõem a mesma interface: `inserir`, `remover`, `buscar`,
`antecessor`, `sucessor`, `faixa`, `em_ordem`, `altura` e `desenhar`.

| Operação | Complexidade |
| -------- | ------------ |
| Inserir, remover e buscar por chave | O(log n) |
| Antecessor e sucessor | O(log n) |
| Mudar altitude e verificar seus vizinhos | O(log n) |
| Consultar faixa com k resultados | O(log n + k) |
| Listar, desenhar ou listar alertas globais | O(n) nós visitados |
| Consultar altura | AVL: O(1); Rubro-Negra: O(n), calculada para exibição |
| Simular c ciclos com n aviões | O(c n log n), além da saída dos eventos |

O setor mantém um dicionário auxiliar por código, com consulta esperada O(1),
para localizar a chave atual de um voo. A ordenação por altitude, as alterações
e as consultas de vizinhança/faixa são executadas nas árvores. As estruturas
ocupam O(n); o histórico retornado pela simulação também armazena as operações e
seus eventos, podendo ocupar O(c n log n).

A AVL tem um limite de altura mais estrito, o que pode favorecer buscas. O custo
real de buscas, rotações, recolorações e tempo precisa ser medido com a mesma
carga nas duas árvores; não se presume uma vencedora antes do benchmark.

### Convenção dos contadores

`Estatisticas` contém `comparacoes`, `rotacoes`, `recoloracoes` e `eventos`.
Comparações representam avaliações de chave por nó consultado: uma decisão de
três vias conta como uma comparação; na consulta de faixa, conta-se uma por nó
visitado. Testes de ponteiros, cores e alturas não entram nesse contador.
Rotações duplas contam duas rotações. Recolorações contam apenas mudanças reais
de cor de nós existentes, incluindo tornar a raiz preta; a cor inicial de um
novo nó e a sentinela não entram na contagem.

Cada operação da árvore inicia seus contadores em zero. No setor, registro e
mudança de altitude somam também as consultas aos vizinhos; a mudança soma
remoção e inserção. Na carga do CSV, a CLI mostra os totais acumulados da carga.
Listagens completas e desenho não produzem contadores de comparação de chaves.

## Uso por código

```python
from radar import SetorAereo

setor = SetorAereo("rn")  # ou "avl"
setor.registrar("GLO1234", 9000)
operacao = setor.registrar("AZU4567", 9200)
print(operacao.alertas)  # separação de 200 m
print(operacao.estatisticas)
setor.mudar_altitude("AZU4567", 9500)
avioes, estatisticas = setor.faixa(8500, 10000)
print(avioes)
print(setor.arvore.desenhar())
```

## Testes

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Os testes verificam rotações, invariantes das duas árvores, operações aleatórias,
limites de altura, inserções de 10 mil chaves ordenadas, consultas, validações,
alertas, simulação reproduzível, CSV e fluxos reais da CLI em subprocessos.
O Matplotlib listado nas dependências está reservado para a etapa do benchmark;
não é necessário para usar a CLI.

## Análise dos casos

```bash
python casos.py
python casos.py --tamanhos 31 127 1023 --amostras 20 --semente 36
```

O script utiliza chaves inteiras distintas, cargas crescentes, decrescentes e
aleatórias. Cada árvore recebe as mesmas entradas e a mesma ordem de remoção
(a ordem usada na inserção). Cargas ordenadas usam uma amostra; a aleatória usa,
por padrão, dez permutações com semente fixa. As contagens exibidas são médias
entre as amostras; inserção e remoção mostram totais da sequência completa.

A busca presente percorre todas as chaves com peso uniforme e informa mínimo,
média e máximo de comparações na árvore concreta. O melhor caso é a raiz, com
uma comparação; o máximo corresponde à altura. Também são feitas buscas
infrutíferas em cada lacuna entre chaves e nas duas extremidades. As árvores
são esvaziadas por remoções, com verificação dos valores retornados.

As cargas ordenadas ilustram o balanceamento, sem serem tratadas como extremos
teóricos de inserção ou remoção. As médias aleatórias são estimativas empíricas.
O pior caso de busca, inserção e remoção permanece O(log n) nas duas árvores;
construir e esvaziar uma árvore inteira custa O(n log n). A contagem de rotações
isolada não descreve todo o custo: há buscas, manutenção de alturas ou cores e
caminhadas por ponteiros. Em particular, caminhar até o sucessor durante a
remoção não incrementa comparações de chave. O script não mede tempo.

## Próximos passos

1. Criar `benchmark.py` com as mesmas operações para AVL e Rubro-Negra, sementes
   fixas e repetições, medindo altura, comparações, rotações, recolorações e tempo.
2. Gerar CSVs e gráficos em `resultados/`, discutir os resultados e concluir a
   documentação experimental.
3. Gravar o vídeo de apresentação e adicionar o link neste README.

## Estrutura do projeto

```text
main.py              CLI com escolha da árvore e visualização
arvore_base.py       contadores e consultas compartilhados
avl.py               inserção, remoção e balanceamento AVL
rubro_negra.py       inserção, remoção e balanceamento Rubro-Negra
radar.py             avião, setor aéreo, alertas, simulação e CSV
voos.csv             base de exemplo
test_*.py            testes automatizados
casos.py             análise dos casos por contagens de operações
benchmark.py         pendente
resultados/          pendente
```
