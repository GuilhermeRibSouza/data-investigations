# Aula do Caso 12: ligar tabelas e criar as suas contas

Nesta aula, você liga quatro tabelas e cria as suas primeiras **medidas**. Os treinos usam o **tempo** que os jogos ficam nas mesas. As peças que faltam são assunto das missões.

**Como estudar:**
- Escolha **uma** ferramenta e siga só os trechos dela.
- Deixe o [guia do caso](README.md) aberto ao lado. As missões e as dicas estão lá.
- Os nomes dos menus aparecem em português e, entre parênteses, em inglês.
- Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes do fim: eles contam o final.

> **Sua tela pode ser um pouco diferente.** As imagens foram feitas à parte, para você comparar a **forma** e os **números**. Se o seu gráfico não mostrar os números, pare o mouse em cima dele.

## Etapa 0: importar quatro tabelas

### No Power BI

1. Crie um relatório em branco (*Blank report*).
2. Em **Página Inicial > Obter dados > Texto/CSV** (*Home > Get data > Text/CSV*), abra o `emprestimos.csv` e clique em **Carregar** (*Load*). Algumas versões mostram outra tela:
   - se aparecer um convite para a importação nova, recuse em *No thanks*;
   - se a tela pedir o caminho do arquivo (*File path*), clique em *Browse...*, escolha o arquivo e siga por *Next* e *Load*. Deixe o resto como está.
3. Repita com `jogos.csv`, `mesas.csv` e `atendentes.csv`.
4. Salve em **Arquivo > Salvar como** (*File > Save as*). Para guardar no seu computador, clique em **Procurar neste dispositivo** (*Browse this device*).

No painel **Dados** (*Data*), à direita, devem aparecer quatro tabelas. Clique na setinha de cada uma para ver as colunas.

**Confira os cabeçalhos.** É comum `jogos` e `atendentes` virem com colunas chamadas `Column1`, `Column2` e `Column3`. O Power BI não percebeu que a primeira linha é o cabeçalho. Para corrigir:

1. Na guia **Página Inicial**, clique em **Transformar dados** (*Transform data*). Abre-se outra janela.
2. À esquerda, escolha a tabela.
3. Clique em **Usar a Primeira Linha como Cabeçalho** (*Use First Row as Headers*). Se a faixa do alto só mostrar ícones sem nome, clique na setinha no canto direito dela para abri-la.
4. Repita na outra tabela e clique em **Fechar e Aplicar** (*Close & Apply*).

### No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `emprestimos.csv`. Se outro trabalho já estiver aberto, comece por **Arquivo > Novo** (*File > New*) e clique em **Conectar a dados** (*Connect to Data*).
2. Ele aparece como um retângulo na parte de cima da página da fonte de dados. À esquerda, em **Arquivos** (*Files*), estão os outros. **Ainda não arraste nenhum.** Se o `envelope.txt` aparecer na lista, deixe-o quieto: ele conta o final.
3. Salve em **Arquivo > Salvar como** (*File > Save As...*). Em **Tipo** (*Save as type*), troque `.twb` por `.twbx`, que guarda os dados junto.

> **Lembre-se:** no Tableau Public, **Ctrl+S publica na internet**. Para salvar só no seu computador, use o menu **Arquivo > Salvar** (*File > Save*).

## Etapa 1: por que ligar?

Veja uma linha de `emprestimos`:

| emprestimo | data | jogo | mesa | atendente | minutos |
|---|---|---|---|---|---|
| E0001 | 2027-01-05 | J04 | M6 | A4 | 73 |

Que jogo é `J04`? A resposta está em `jogos`, na linha em que `codigo_jogo` também é `J04`: **Ilhas e Navios**.

Por que não escrever tudo em uma tabela só? Porque o nome "Ilhas e Navios" teria de ser repetido em cada um dos 95 empréstimos dele. Se um dia o nome mudasse, seria preciso corrigir todos.

- A tabela do meio guarda os **acontecimentos**: cada empréstimo é uma linha nova. Ela se chama **tabela fato**.
- As tabelas em volta **descrevem** quem, o quê e onde. Cada código aparece uma vez só. Elas se chamam **tabelas dimensão**.

![Desenho das quatro tabelas: a tabela de empréstimos no centro, ligada a jogos, mesas e atendentes pelos códigos](imagens-aula/modelo.png)

Com a central no meio e as outras em volta, o desenho parece uma estrela. Por isso, ele se chama **esquema estrela**.

> **Pergunta de investigador:** olhe para as colunas de `jogos`, `mesas` e `atendentes`. Quais delas poderiam explicar uma peça perdida?

## Etapa 2: criar os relacionamentos

### No Power BI: primeiro, veja o erro

Este passo mostra o que acontece quando você **esquece** de ligar. Vale a pena ver uma vez, para reconhecer depois.

1. À esquerda, clique no terceiro ícone, a **Exibição de modelo** (*Model view*). Cada tabela é um retângulo.
2. Se já houver uma linha entre duas delas, o Power BI tentou adivinhar. Clique na linha com o botão direito e escolha **Excluir** (*Delete*).
3. Volte ao relatório, no primeiro ícone. Crie um **Gráfico de barras clusterizado** (*Clustered bar chart*) com `nome_jogo`, da tabela `jogos`, no **Eixo Y**, e `minutos`, da tabela `emprestimos`, no **Eixo X**.

![Gráfico de barras em que os doze jogos têm exatamente o mesmo valor](imagens-aula/erro.png)

**Todos os jogos com o mesmo número.** Sem a ligação, o Power BI não sabe que minutos são de que jogo, e repete o total em todas as barras. Se um dia você vir barras todas iguais, confira os relacionamentos.

### No Power BI: agora, ligue

1. Na **Exibição de modelo**, arraste `jogo`, de `emprestimos`, e solte em cima de `codigo_jogo`, de `jogos`.
2. Se abrir uma janela, confira se as duas colunas estão marcadas e se a **Cardinalidade** (*Cardinality*) é **Muitos para um** (*Many to one*). Depois, clique em **Salvar** (*Save*).
3. Faça o mesmo com `mesa` e `codigo_mesa`, e com `atendente` e `codigo_atendente`.

Cada linha tem um **1** de um lado e um **asterisco** do outro. Leia assim: **um** jogo aparece em **muitos** empréstimos. O `1` deve ficar do lado de `jogos`, `mesas` e `atendentes`.

Volte ao gráfico: agora cada barra tem o seu tamanho.

### No Tableau

1. Na página da fonte de dados, arraste `jogos.csv` da lista **Arquivos** até a direita de `emprestimos.csv`. Solte quando aparecer uma linha entre os dois.
2. Embaixo, o Tableau pede os campos que ligam as tabelas. Escolha `Jogo` de um lado e `Codigo Jogo` do outro.
3. Faça o mesmo com `mesas.csv` (`Mesa` e `Codigo Mesa`) e `atendentes.csv` (`Atendente` e `Codigo Atendente`). Solte cada uma perto de `emprestimos.csv`, e não embaixo de `jogos.csv`. **As três linhas devem sair de `emprestimos.csv`.** Se uma tabela se ligar à errada, arraste-a para mais perto da central.
4. Clique na aba **Planilha 1** (*Sheet 1*). No painel **Dados**, as colunas aparecem separadas por tabela.

O Tableau não deixa você juntar tabelas sem dizer como elas se ligam. Por isso, o erro das barras iguais é mais comum no Power BI.

**Treino 1.** Faça um gráfico de barras com o total de `minutos` por `nome_jogo`. Que jogo ocupou as mesas por mais tempo, no total?

<details>
<summary>Ver resposta</summary>

Xadrez. No Tableau, a barra do jogo é `SOMA(Minutos)`.
</details>

### Para ver um total

Às vezes, você quer só um número, sem separar por nada.

- **No Power BI:** clique em um espaço vazio, escolha o visual **Cartão** (*Card*) e arraste a coluna até ele. Se o número vier abreviado, como `48K`, abra **Formatar visual > Texto explicativo** (*Format your visual > Callout*). Escolha o campo em **Cartões** (*Cards*), abra a parte **Valor** (*Value*) e mude **Unidades de exibição** (*Display units*) para **Nenhuma** (*None*).
- **No Tableau:** em uma planilha nova, arraste a coluna até **Texto** (*Text*), no cartão **Marcas** (*Marks*).

Para **contar** os empréstimos, use a coluna `emprestimo`:

- **No Power BI:** na setinha dela, dentro do visual, escolha **Contagem** (*Count*).
- **No Tableau:** a tela se enche com os 1.210 códigos. É normal. Na setinha do campo, no cartão **Marcas**, escolha **Medida > Contagem** (*Measure > Count*).

> **No Tableau, o gráfico ficou pequeno ou faltam números?** Na barra do alto, troque **Padrão** (*Standard*) por **Exibição inteira** (*Entire View*).

➡️ **Volte ao caso:** faça as **Missões 1 e 2**.

> **Organize-se:** crie páginas (no Power BI) ou planilhas (no Tableau) novas para as missões e dê um nome a cada uma, com dois cliques na aba.

## Etapa 3: a sua primeira conta

No Caso 11, você arrastava uma coluna e a ferramenta contava ou somava. Agora, você vai **escrever** a conta e dar um nome a ela.

No Power BI, isso se chama **medida**, e a linguagem se chama **DAX**. No Tableau, chama-se **campo calculado**.

### No Power BI

1. No painel **Dados**, clique na tabela `emprestimos`. É nela que a medida vai ficar guardada. O programa abre sozinho a guia **Ferramentas da tabela** (*Table tools*).
2. Nessa guia, clique em **Nova medida** (*New measure*). O mesmo botão existe na **Página Inicial**. Uma barra de fórmulas aparece no alto.
3. Apague o que estiver escrito, digite a linha abaixo e aperte **Enter**:

```dax
Empréstimos = COUNTROWS(emprestimos)
```

- Antes do `=`, vem o **nome** que você escolheu.
- `COUNTROWS` conta as linhas de uma tabela.

A medida aparece no painel **Dados**, com o desenho de uma calculadora. Arraste-a para os gráficos como se fosse uma coluna.

### No Tableau

1. Em uma planilha, escolha **Análise > Criar campo calculado** (*Analysis > Create Calculated Field*).
2. No alto da janela, dê o nome `Empréstimos`.
3. Na área grande, digite a linha abaixo. Se a janela disser que o cálculo é válido, clique em **OK**:

```text
COUNT([Emprestimo])
```

- `COUNT` conta quantos valores existem.
- Os colchetes marcam o nome de uma coluna. Escreva como ela aparece no painel **Dados**.

O campo novo fica no fim do painel **Dados**, fora das tabelas. Quando você o solta em um gráfico, o Tableau escreve `AGG(Empréstimos)`. O `AGG` avisa que a conta já está pronta.

### A mesma conta, em qualquer gráfico

Faça um gráfico de barras com a medida `Empréstimos` por `nome_jogo`. Depois, troque `nome_jogo` por `posicao`, da tabela `mesas`.

Você não mudou a fórmula. A medida é recalculada para **cada barra**, só com as linhas daquela barra. Essa é a grande vantagem de criar uma medida.

**Treino 2.** Que jogo foi o mais emprestado? E em que posição do salão houve mais empréstimos?

<details>
<summary>Ver resposta</summary>

Xadrez, com 175, e a mesa da janela, com 268.
</details>

## Etapa 4: total ou proporção?

O xadrez ocupou as mesas por mais tempo no total. Então, ele é o jogo mais **demorado**?

Não dá para saber. Talvez ele só seja o mais emprestado. Para comparar com justiça, divida: **minutos por empréstimo**.

### No Power BI

Crie outra medida em `emprestimos`:

```dax
Minutos por empréstimo = DIVIDE(SUM(emprestimos[minutos]), [Empréstimos])
```

- `SUM(emprestimos[minutos])` soma a coluna `minutos` da tabela `emprestimos`.
- `[Empréstimos]` é a medida que você já criou. Uma medida pode usar outra.
- `DIVIDE` divide a primeira parte pela segunda. Se a segunda for zero, deixa em branco, em vez de mostrar um erro.

> **A fórmula deu erro na vírgula?** Se o seu Power BI foi configurado para usar os separadores do Brasil, troque a vírgula por **ponto e vírgula**: `DIVIDE(SUM(emprestimos[minutos]); [Empréstimos])`.

Para mostrar só uma casa decimal, clique na medida, no painel **Dados**. Na guia **Ferramentas de medida** (*Measure tools*), escreva `1` na caixa das casas decimais.

### No Tableau

Crie outro campo calculado, com o nome `Minutos por empréstimo`:

```text
SUM([Minutos]) / COUNT([Emprestimo])
```

Para mostrar só uma casa decimal, clique no campo com o botão direito, no painel **Dados**, e escolha **Propriedades padrão > Formato de número** (*Default Properties > Number Format*). Depois, escolha **Número (personalizado)** (*Number (Custom)*), com uma casa.

### Compare os dois

Faça dois gráficos por `nome_jogo`, lado a lado: um com o total de `minutos` e outro com `Minutos por empréstimo`.

- **No Power BI:** copie o primeiro com **Ctrl+C** e cole com **Ctrl+V**. A cópia cai quase em cima do original e parece que nada aconteceu. Arraste-a para o lado e troque o valor.
- **No Tableau:** ponha as duas contas em **Colunas** (*Columns*), uma ao lado da outra. A mesma planilha mostra os dois gráficos.

No Power BI, ordene cada um pela maior barra. No Tableau, a ordem é uma só para os dois: ordene por um e depois pelo outro.

**Treino 3.** Qual é o jogo mais demorado por empréstimo? Em que lugar ele fica no total de minutos? Por quê?

<details>
<summary>Ver resposta</summary>

Quebra-Cabeça da Cidade, com 98,3 minutos por empréstimo. No total, é só o 6º, porque saiu apenas 35 vezes. O xadrez leva 47,6 minutos em média, mas saiu 175 vezes.

![Dois gráficos de barras: xadrez lidera no total de minutos, mas o quebra-cabeça lidera em minutos por empréstimo](imagens-aula/total-e-proporcao.png)
</details>

> **O total responde "quanto?". A proporção responde "com que frequência?" ou "em média?".** Quem aparece mais vezes quase sempre tem o maior total, em qualquer assunto. Antes de comparar pessoas, lugares ou produtos, pergunte: todos tiveram as mesmas oportunidades?

### Cuidado: a média das médias

Ponha a medida `Minutos por empréstimo` em um cartão, sem separar por jogo (no Tableau, em uma planilha nova, arraste-a até **Texto**). O resultado é **39,4**.

Agora, se você somar as doze médias dos jogos e dividir por 12, dá **42,0**. Qual está certo?

O **primeiro**. Na média das médias, o quebra-cabeça, com 35 empréstimos, pesa o mesmo que o xadrez, com 175. A medida faz certo: soma **tudo** e só depois divide. Por isso, crie a conta como medida, em vez de tirar a média de números que já são médias.

➡️ **Volte ao caso:** faça as **Missões 3, 4 e 5**.

## Etapa 5: a medida em um mapa de calor

No Caso 11, o mapa contava linhas. Agora, a cor pode mostrar a **sua** medida. Vamos cruzar `posicao` e `tamanho_pecas`, que estão em tabelas diferentes. Os relacionamentos cuidam disso.

### No Power BI

1. Escolha o visual **Matriz** (*Matrix*).
2. Arraste `posicao` para **Linhas** (*Rows*), `tamanho_pecas` para **Colunas** (*Columns*) e `Minutos por empréstimo` para **Valores** (*Values*).
3. Na setinha da medida, em **Valores**, escolha **Formatação condicional > Cor da tela de fundo** (*Conditional formatting > Background color*).
4. Em **Estilo de formato** (*Format style*), escolha **Gradiente** (*Gradient*), com branco no **Mínimo** e um azul médio no **Máximo**. Um azul muito escuro esconde os números. Clique em **OK**.

> **Trocou a medida e a cor sumiu?** A cor pertence à medida que você formatou. Com outra medida em **Valores**, repita os passos 3 e 4.

### No Tableau

1. Em uma planilha nova, arraste `Tamanho Pecas` até **Colunas** e `Posicao` até **Linhas** (*Rows*).
2. Arraste `Minutos por empréstimo` até **Cor** (*Color*), no cartão **Marcas** (*Marks*).
3. Arraste a medida de novo, desta vez até **Rótulo** (*Label*).
4. Os quadrados somem e ficam só os números. Para trazê-los de volta, troque **Automático** (*Automatic*) por **Quadrado** (*Square*), no cartão **Marcas**.

**Treino 4.** Em todas as mesas, os jogos de um tamanho demoram mais. Qual tamanho?

<details>
<summary>Ver resposta</summary>

Os de peças **pequenas**. Aqui, uma **coluna** inteira é mais escura: o tamanho importa, e a mesa quase não importa.

![Mapa de calor dos minutos por empréstimo, por posição da mesa e tamanho das peças: as peças pequenas demoram mais em todas as mesas](imagens-aula/mapa.png)

A ordem das linhas e das colunas pode ser outra na sua tela.
</details>

➡️ **Volte ao caso:** faça a **Missão 6**.

## Etapa 6: só um período

Para olhar um período, filtre a coluna `data`.

### No Power BI

1. Em uma página nova, crie dois cartões: um com a medida `Empréstimos` e outro com `Minutos por empréstimo`.
2. Crie uma **Segmentação de dados** (*Slicer*) e arraste `data` até o **Campo** (*Field*) dela. Se vierem ano, trimestre e mês, clique na setinha do campo e escolha `data` em vez de **Hierarquia de datas** (*Date Hierarchy*).
3. Escolha o começo e o fim. A tela depende da versão:
   - **se aparecerem uma barra e o aviso "Nenhum filtro aplicado"** (*No filters applied*), clique no ícone de calendário. Em *Manual*, clique no primeiro dia, depois no último, e então em **Aplicar** (*Apply*). Sem isso, nada muda;
   - **se aparecerem duas datas e uma barra**, mude as duas datas.
4. Confira se os cartões mudaram.

> **O cartão abrevia números grandes.** `1K` ou `1,21K` pode ser 1.210. Para ver o número inteiro, mude as **Unidades de exibição**, como na Etapa 2.

### No Tableau

1. Em uma planilha nova, arraste `Empréstimos` até **Texto** (*Text*) e, depois, `Minutos por empréstimo` também até **Texto**. Os dois números aparecem juntos.
2. Arraste `Data` até **Filtros** (*Filters*). Escolha **Intervalo de datas** (*Range of Dates*) e clique em **Avançar** (*Next*).
3. Clique em cada data para abrir o calendário. Escolha o começo e o fim e clique em **OK**.
4. Para mudar o período depois, clique na setinha de `Data`, em **Filtros**, e escolha **Editar filtro** (*Edit Filter*).

> **Atenção à ordem.** Se o programa estiver em inglês, ele pode pedir o **mês antes do dia**. Na dúvida, escolha no calendário. E confira se os **dois** dias, o primeiro e o último, entraram na conta.

**Treino 5.** Quantos empréstimos houve de 5 a 31 de janeiro?

<details>
<summary>Ver resposta</summary>

384.
</details>

➡️ **Volte ao caso:** faça as **Missões 7 e 8**.

## O que você aprendeu, nas duas ferramentas

| Ideia | No Power BI | No Tableau |
|---|---|---|
| Ligar tabelas | Arrastar na **Exibição de modelo** | Arrastar na página da fonte de dados |
| Conta com nome | **Medida** | **Campo calculado** |
| Contar | `COUNTROWS(emprestimos)` | `COUNT([Emprestimo])` |
| Somar | `SUM(emprestimos[minutos])` | `SUM([Minutos])` |
| Dividir | `DIVIDE(a, b)` | `a / b` |
| Usar outra conta | `[Empréstimos]` | `[Empréstimos]` |

## Antes de abrir o gabarito

- as três linhas saem da tabela de empréstimos;
- você sabe dizer por que o total e a proporção contam histórias diferentes;
- você conferiu os filtros antes de confiar em um número;
- você escreveu o seu conselho **antes** de abrir o envelope.

Tudo certo? Escreva a sua conclusão no modelo do [guia](README.md) e abra o gabarito comentado.
