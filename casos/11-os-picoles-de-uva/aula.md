# Aula do Caso 11: seus primeiros gráficos no Power BI e no Tableau

Esta aula é para quem nunca abriu nenhuma das duas ferramentas. Você aprende um recurso, treina com **todos** os picolés, pagos ou não, e depois usa o recurso em uma missão do caso.

**Como estudar:**
- Escolha **uma** ferramenta e siga só os trechos dela. Se quiser, refaça depois na outra: é um ótimo treino.
- Deixe o [guia do caso](README.md) aberto ao lado. As missões e as dicas estão lá.
- Clique sem medo. **Ctrl+Z** desfaz quase tudo (no Mac, **Command+Z**).
- Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes do fim: eles contam o final.

> **Sua tela pode ser um pouco diferente.** As duas ferramentas são atualizadas com frequência, e um botão pode mudar de nome ou de lugar. As imagens desta aula foram feitas à parte, só para você comparar a **forma** do gráfico e os **números**. As cores e as letras não serão iguais, e o seu gráfico pode vir sem os números. Para ver um número, pare o mouse em cima da barra, do ponto ou do quadrado.
>
> **O programa abriu em inglês?** Os nomes em inglês aparecem entre parênteses, em *itálico*.

## As duas ferramentas em uma tabela

As duas fazem a mesma coisa: você arrasta colunas da tabela, e elas viram gráficos. O que muda são os nomes.

| Ideia | No Power BI | No Tableau |
|---|---|---|
| Onde ficam as colunas da tabela | Painel **Dados** | Painel **Dados** |
| Onde se monta um gráfico | Um **visual**, dentro da página do relatório | Uma **planilha** só para ele |
| Onde se soltam as colunas | **Eixo X**, **Eixo Y**, **Legenda**, **Valores** | **Colunas**, **Linhas**, cartão **Marcas** |
| Onde se juntam vários gráficos | A própria **página** | Um **painel** |
| Filtro que o leitor pode clicar | **Segmentação de dados** | **Mostrar filtro** |
| Arquivo salvo | `.pbix` | `.twbx` |

A maior diferença está na segunda linha. No Power BI, você põe vários gráficos na mesma página desde o começo. No Tableau, faz um gráfico por planilha e depois junta todos em um painel.

## Etapa 0: instalar e importar

### No Power BI

1. Instale o Power BI Desktop pela [página da Microsoft](https://learn.microsoft.com/pt-br/power-bi/fundamentals/desktop-get-the-desktop) e abra. Se aparecer um convite para entrar com uma conta, pode fechar: ela não é necessária neste curso.
2. Na tela inicial, clique em **Relatório em branco** (*Blank report*).
3. Na guia **Página Inicial** (*Home*), escolha **Obter dados > Texto/CSV** (*Get data > Text/CSV*).
4. O programa pode oferecer uma tela nova para importar dados (*Introducing the new Get Data experience*). Recuse, em *No thanks*, para seguir estes passos. Se você já aceitou, não tem problema: clique em *Browse...*, escolha o arquivo e depois *Next*.
5. Abra o `picoles.csv`. Aparece uma prévia da tabela. Se os acentos estiverem estranhos, mude a **Origem do Arquivo** (*File origin*) para `65001: Unicode (UTF-8)`.
6. Clique em **Carregar** (*Load*).
7. Salve em **Arquivo > Salvar como** (*File > Save as*). Para guardar no seu computador, e não na nuvem, clique em **Procurar neste dispositivo** (*Browse this device*).

A área branca no meio é a página. À direita fica o painel **Dados** (*Data*). Clique na setinha ao lado de `picoles` para ver as colunas.

**Confira o total:** à esquerda, clique no ícone da **exibição de tabela** (*Table view*). O rodapé deve mostrar 1.572 linhas. Depois, volte para o primeiro ícone, o do relatório.

### No Tableau

1. Instale o Tableau Desktop Public Edition pelo [Tableau Public](https://public.tableau.com/app/discover) e abra.
2. Na tela inicial, em **Conectar** (*Connect*), escolha **Arquivo de texto** (*Text file*) e abra o `picoles.csv`.
3. Aparece a página da fonte de dados, com uma prévia. Confira se os acentos estão certos.
4. **Confira o total:** a mesma página deve mostrar 10 campos (*fields*) e 1.572 linhas (*rows*).
5. Embaixo, clique na aba **Planilha 1** (*Sheet 1*).
6. Salve em **Arquivo > Salvar como** (*File > Save As...*). Em **Tipo** (*Save as type*), escolha o que termina em `.twbx`, que guarda os dados junto com os gráficos.

As colunas aparecem no painel **Dados** (*Data*), à esquerda. O Tableau pode mostrar os nomes com a primeira letra maiúscula, como `Sabor`. São as mesmas colunas.

> **Cuidado: no Tableau Public, não use Ctrl+S para salvar.** Na versão que testamos, esse atalho é o de **Salvar no Tableau Public** (*Save to Tableau Public*), que **publica o seu trabalho na internet**, onde qualquer pessoa pode ver. Para guardar só no seu computador, use sempre o menu **Arquivo > Salvar** (*File > Save*). Os dados deste curso são inventados, mas nunca publique dados reais de uma empresa.

> **Se a tela estiver apertada:** o painel **Mostre-me** (*Show Me*), à direita, sugere gráficos prontos. Não vamos usá-lo. Clique no nome dele para fechar.

### Confira os tipos

Cada coluna tem um **tipo**, e o ícone ao lado do nome ajuda a reconhecê-lo:

| Tipo | Exemplo | Serve para | Ícone no Power BI | Ícone no Tableau |
|---|---|---|---|---|
| **Texto** | `sabor` | Separar em grupos | Nenhum | `Abc` |
| **Número** | `valor` | Fazer contas | Σ | `#` |
| **Data** | `data`, `semana` | Mostrar o tempo passando | Calendário | Calendário |

Se `data` ou `semana` vierem como texto, corrija:

- **No Power BI:** clique na coluna, no painel **Dados**. Na guia **Ferramentas de coluna** (*Column tools*), mude o **Tipo de dados** (*Data type*) para **Data** (*Date*).
- **No Tableau:** clique no ícone à esquerda do nome da coluna e escolha **Data**.

> **Pergunta de investigador:** o que é uma linha desta tabela? Um dia, uma pessoa ou um picolé? A resposta muda o que você pode contar.

## Etapa 1: um número só

Antes de qualquer gráfico, descubra o tamanho do assunto. Vamos **contar** os picolés.

### No Power BI

1. Clique em um espaço vazio da página.
2. No painel **Visualizações** (*Visualizations*), clique no ícone **Cartão** (*Card*), que tem o número 123. O nome de cada ícone aparece quando você para o mouse em cima dele.
3. Arraste `picole` do painel **Dados** até o campo **Valor** (*Value*), no painel **Visualizações**. Não solte em cima do cartão: ele pode virar uma lista de códigos.
4. O cartão mostra um código, como `P0001`. Clique na setinha ao lado de `picole`, no campo **Valor**, e escolha **Contagem** (*Count*). A opção **Contagem (Distinta)** conta valores diferentes. Aqui, daria no mesmo, porque nenhum código se repete.

> **Quase sempre será assim.** Como `picole` é texto, o Power BI pode mostrar o primeiro código (*First*) em vez de contar. Nos próximos gráficos, confira sempre e troque para **Contagem**.

**O cartão mostra 1,572K ou 2 Mil?** O Power BI abrevia números grandes. Para ver o número inteiro:

1. Com o cartão selecionado, clique em **Formatar visual** (*Format your visual*), o ícone de pincel no painel **Visualizações**.
2. Na guia **Visual**, abra **Texto explicativo** (*Callout*).
3. Na lista **Cartões** (*Cards*), troque **Todos** (*All*) pelo nome do seu campo. Sem isso, a próxima opção não aparece.
4. Em **Valor** (*Value*), mude **Unidades de exibição** (*Display units*) para **Nenhuma** (*None*).

### No Tableau

1. No painel **Dados**, procure o campo `picoles.csv (Contagem)`. O Tableau o cria sozinho, para contar as linhas da tabela. Em inglês, é `picoles.csv (Count)`. Depois de solto, ele aparece como `CONT` ou `CNT`.
2. Arraste esse campo até **Texto** (*Text*), no cartão **Marcas** (*Marks*).

O resultado deve ser **1.572**.

### Contar ou somar?

Contar responde "quantos picolés?". Somar `valor` responde "quanto dinheiro?". Para somar:

- **No Power BI:** crie outro cartão e arraste `valor` até o campo **Valor**. O Power BI já soma os números. Mude as unidades de exibição, como acima, para ler o total inteiro.
- **No Tableau:** crie uma planilha nova, no primeiro ícone ao lado das abas, embaixo. Arraste `Valor` até **Texto**. O Tableau mostra `SOMA(Valor)` (*SUM*).

**Treino 1.** Quanto valem, juntos, todos os picolés que saíram do freezer, pagos ou não?

<details>
<summary>Ver resposta</summary>

R$ 6.288. Dá para conferir de cabeça: 1.572 picolés a R$ 4.
</details>

## Etapa 2: filtrar

Um **filtro** deixa só as linhas que interessam. Vamos ver só o sabor `limão`.

### No Power BI

1. Clique no cartão da contagem, para selecioná-lo.
2. No painel **Filtros** (*Filters*), arraste `sabor` para **Filtros neste visual** (*Filters on this visual*). Se o painel estiver fechado, clique na setinha dele.
3. Marque só `limão`.
4. Para tirar o filtro depois, clique no **X** do quadro de `sabor`.

Existem três lugares para soltar um filtro: ele pode valer só **neste visual**, para a página inteira ou para todas as páginas.

### No Tableau

1. Na planilha da contagem, arraste `Sabor` até o quadro **Filtros** (*Filters*).
2. Marque só `limão` e clique em **OK**.
3. Para trocar o sabor, clique na setinha de `Sabor`, no quadro **Filtros**, e escolha **Editar filtro** (*Edit Filter*). As setinhas só aparecem quando você passa o mouse sobre o campo.
4. Para tirar o filtro, arraste `Sabor` para fora do quadro.

O filtro vale só para essa planilha. Para que ele valha em outras, clique na setinha do campo, no quadro **Filtros**, e use **Aplicar a planilhas** (*Apply to Worksheets*).

**Treino 2.** Quantos picolés de limão saíram? E de morango?

<details>
<summary>Ver resposta</summary>

340 de limão e 223 de morango.
</details>

Terminou? Tire o filtro. Esquecer um filtro ligado é um dos erros mais comuns das duas ferramentas. **Quando um número parecer estranho, olhe primeiro os filtros.**

➡️ **Volte ao caso:** faça a **Missão 1**.

> **Uma página para cada coisa:** para não misturar o treino com a investigação, crie páginas (no Power BI) ou planilhas (no Tableau) novas para as missões. O botão de criar fica embaixo, ao lado das abas. Dê um nome a cada uma, como `Missão 1`: clique duas vezes na aba e escreva. Mais tarde, você vai precisar achá-las.

## Etapa 3: linhas, para ver o tempo passar

Use linhas quando a pergunta for "**quando** mudou?". Vamos contar os picolés de cada semana.

### No Power BI

1. Clique em um espaço vazio e escolha **Gráfico de linhas** (*Line chart*). Ele nasce pequeno: arraste um canto para aumentar.
2. Arraste `semana` para o **Eixo X** (*X-axis*).
3. O Power BI costuma agrupar as datas por ano, trimestre, mês e dia. Clique na setinha de `semana`, no **Eixo X**, e escolha `semana` em vez de **Hierarquia de datas** (*Date Hierarchy*).
4. **Só depois**, arraste `picole` para o **Eixo Y** (*Y-axis*) e confira se ele está contando.
5. O eixo pode começar em 140. Para começar no zero, vá a **Formatar visual > Eixo Y > Intervalo** (*Y-axis > Range*) e escreva `0` no **Mínimo** (*Minimum*).

### No Tableau

1. Crie uma planilha e arraste `Semana` até **Colunas** (*Columns*). O Tableau mostra só o ano.
2. Clique na setinha desse campo e escolha **Data exata** (*Exact Date*).
3. Arraste `picoles.csv (Contagem)` até **Linhas** (*Rows*).

Os dois devem ficar com esta forma. A sua linha pode ser curva e não ter os pontos nem os números:

![Gráfico de linha com todos os picolés por semana, sempre entre 141 e 181](imagens-aula/linhas.png)

> **Olhe para o eixo.** Se ele não começar no zero, uma diferença pequena parece enorme. No total, a semana mais fraca teve 141 picolés, e a mais forte, 181. Com o eixo começando em 140, a segunda parece dezenas de vezes maior que a primeira.

> **O eixo pode mostrar outras datas.** As ferramentas escolhem quais datas escrever, e elas nem sempre são as segundas-feiras. Para saber a data de um ponto, pare o mouse em cima dele. **Conte também os pontos:** são dez semanas. Se faltar um ponto depois de um filtro, naquela semana o total foi zero.

**Treino 3.** Quantos picolés saíram na semana de 26 de outubro?

<details>
<summary>Ver resposta</summary>

141. Passe o mouse sobre um ponto para ver a data e o número.
</details>

➡️ **Volte ao caso:** faça a **Missão 2**.

## Etapa 4: barras, para comparar grupos

Use barras quando a pergunta for "**qual** é o maior?". Vamos comparar os horários.

### No Power BI

1. Clique em um espaço vazio e escolha **Gráfico de barras clusterizado** (*Clustered bar chart*). "Clusterizado" quer dizer que as barras ficam lado a lado, e não empilhadas. Confira o nome parando o mouse no ícone.
2. Arraste `hora` para o **Eixo Y** e `picole` para o **Eixo X**.
3. O gráfico vem com a maior barra em cima. Para pôr as horas na ordem do relógio, são **duas idas** ao mesmo menu. Clique nos três pontinhos do gráfico, em **Mais opções** (*More options*), e escolha **Classificar por > `hora`** (*Sort by*).
4. Volte ao menu e escolha a **classificação crescente** (*Sort ascending*).

### No Tableau

1. Em uma planilha nova, arraste `Hora` até **Linhas** e `picoles.csv (Contagem)` até **Colunas**.
2. As horas já vêm na ordem do relógio. Se quiser a maior barra em cima, clique no botão de classificar em ordem decrescente, na barra de ferramentas.
3. Se as barras saírem finas, abra a lista **Padrão** (*Standard*), na mesma barra, e escolha **Exibição inteira** (*Entire View*).

![Gráfico de barras com os picolés por hora: 15h e 16h são os horários mais movimentados](imagens-aula/barras.png)

> **Quando ordenar?** Sabores não têm ordem própria, então a maior barra vem primeiro. Horas e dias da semana têm: mantenha a ordem do relógio e do calendário.

**Treino 4.** Quais são os dois horários em que saem mais picolés?

<details>
<summary>Ver resposta</summary>

Às 15h (323) e às 16h (282).
</details>

## Etapa 5: um filtro em um gráfico só e cores

### Dois gráficos, um filtro

Às vezes, você quer o mesmo gráfico com e sem filtro, lado a lado.

- **No Power BI:** clique no gráfico, copie com **Ctrl+C** e cole com **Ctrl+V**. A cópia cai quase em cima do original: arraste-a para o lado. Depois, solte o filtro em **Filtros neste visual** só na cópia. Ao clicar na barra de um gráfico, os outros da página reagem. Clique de novo na mesma barra para voltar ao normal.
- **No Tableau:** clique com o botão direito na aba da planilha e escolha **Duplicar** (*Duplicate*). Depois, ponha o filtro só na cópia.

➡️ **Volte ao caso:** faça a **Missão 3**.

### A cor como segunda pergunta

A altura da coluna responde a uma pergunta, e a cor pode responder a outra. Vamos ver os sabores de cada dia.

**No Power BI**

1. Escolha **Gráfico de colunas empilhadas** (*Stacked column chart*).
2. Arraste `dia` para o **Eixo X**, `picole` para o **Eixo Y** e `sabor` para a **Legenda** (*Legend*).
3. Se os dias saírem da ordem, use as duas idas ao menu da Etapa 4: classifique por `dia` e depois em ordem crescente.
4. O mouse mostra só o pedaço de **um** sabor. Para ver a altura da coluna inteira, ligue **Formatar visual > Rótulos totais** (*Total labels*). Para ver o número de cada pedaço, ligue **Rótulos de dados** (*Data labels*).

**No Tableau**

1. Em uma planilha nova, arraste `Dia` até **Colunas** e `picoles.csv (Contagem)` até **Linhas**.
2. Arraste `Sabor` até **Cor** (*Color*), no cartão **Marcas**.
3. O mouse mostra só o pedaço de **um** sabor. Para saber a altura da coluna inteira, tire `Sabor` de **Cor** por um instante, veja o número e desfaça com **Ctrl+Z**.
4. Para trocar as cores, clique em **Cor** e depois em **Editar cores** (*Edit Colors*). Na Missão 4, uma cor forte para `não` ajuda bastante.

A ordem dos sabores dentro da coluna pode ser a inversa da imagem. O que importa é a altura:

![Gráfico de colunas empilhadas: sábado tem muito mais picolés que os outros dias, com os cinco sabores](imagens-aula/colunas.png)

**Treino 5.** Quantos picolés saíram nos sábados? É mais ou menos que o dobro de uma segunda-feira?

<details>
<summary>Ver resposta</summary>

605 nos sábados e 185 nas segundas: mais que o **triplo**.
</details>

➡️ **Volte ao caso:** faça a **Missão 4**, com `pago` no lugar de `sabor`.

## Etapa 6: mapa de calor, para cruzar duas perguntas

"Em que dia?" e "a que horas?" são duas perguntas. Um **mapa de calor** responde às duas: é uma tabela em que a cor mostra o tamanho do número.

### No Power BI

1. Escolha o visual **Matriz** (*Matrix*). Cuidado com o ícone vizinho, **Tabela** (*Table*), que é muito parecido.
2. Arraste `hora` para **Linhas** (*Rows*), `dia` para **Colunas** (*Columns*) e `picole` para **Valores** (*Values*).
3. Se aparecerem códigos, clique na setinha de `picole`, em **Valores**, e escolha **Contagem**.
4. Na mesma setinha, escolha **Formatação condicional > Cor da tela de fundo** (*Conditional formatting > Background color*).
5. Em **Estilo de formato** (*Format style*), escolha **Gradiente** (*Gradient*). A janela pode abrir em **Regras** (*Rules*), que não serve aqui.
6. Escolha as cores: branco no **Mínimo** (*Minimum*) e azul-escuro no **Máximo** (*Maximum*). Clique em **OK**. Sem isso, o Power BI usa duas cores claras, e nenhum quadrado se destaca.

### No Tableau

1. Em uma planilha nova, arraste `Dia` até **Colunas** e `Hora` até **Linhas**.
2. Arraste `picoles.csv (Contagem)` até **Cor**, no cartão **Marcas**.
3. Se os quadrados não aparecerem, troque **Automático** (*Automatic*) por **Quadrado** (*Square*), no menu do cartão **Marcas**.
4. Para ver os números, arraste a contagem de novo, desta vez até **Rótulo** (*Label*).

![Mapa de calor com todos os picolés: os sábados são mais escuros, principalmente às 15h](imagens-aula/mapa.png)

**Treino 6.** Qual é o quadrado mais escuro, e com quantos picolés?

<details>
<summary>Ver resposta</summary>

Sábado às 15h, com 101.
</details>

> **Um quadrado vazio também é resposta.** Quando você filtra, algumas combinações somem do mapa. Isso quer dizer zero, e não erro.

➡️ **Volte ao caso:** faça a **Missão 5**.

## Etapa 7: um painel que responde a cliques

Um **painel** reúne os gráficos e deixa o leitor explorar. Vamos montar um com os sabores e um filtro clicável de `dia`.

### No Power BI

1. Em uma página nova, crie um gráfico de barras com `sabor` e a contagem de `picole`.
2. Clique em um espaço vazio e escolha **Segmentação de dados** (*Slicer*).
3. Arraste `dia` para o **Campo** (*Field*) dela. Se algum dia ficar escondido, aumente a caixa.
4. Clique em um dia. O gráfico muda na hora. Para marcar mais de um, segure **Ctrl** enquanto clica.
5. Para **tirar** só um dia, marque todos os outros com **Ctrl**.

### No Tableau

1. Em uma planilha nova, faça o gráfico de barras com `Sabor` e a contagem.
2. No painel **Dados**, clique na setinha de `Dia` e escolha **Mostrar filtro** (*Show Filter*). Uma lista de caixinhas aparece ao lado do gráfico.
3. Embaixo, clique no ícone **Novo painel** (*New Dashboard*).
4. Na lista **Planilhas** (*Sheets*), à esquerda, arraste a sua até o centro. O filtro vem junto. Se a lista for longa, role até o fim.
5. Se os nomes do filtro saírem cortados, aumente o painel: em **Tamanho** (*Size*), à esquerda, escolha **Automático** (*Automatic*).
6. Marque e desmarque os dias.

**Treino 7.** Só às segundas-feiras, qual é o sabor mais pedido? E em segundo lugar?

<details>
<summary>Ver resposta</summary>

Coco, seguido de uva.
</details>

➡️ **Volte ao caso:** faça a **Missão 6**.

## Etapa 8: a última prova

Para a **Missão 7**, você só precisa juntar o que já sabe: colunas, cor e **três** filtros.

- **`pago`:** só `não`.
- **`dia`:** só `2 ter` e `4 qui`.
- **`data`:** a partir de 9 de novembro.
  - **No Power BI**, monte primeiro o eixo, como explicado logo abaixo. O filtro de `data` aparece sozinho no painel **Filtros**: clique nele, mude o tipo para **Filtragem avançada** (*Advanced filtering*), escolha "está em ou após" (*is on or after*), informe a data e clique em **Aplicar filtro** (*Apply filter*).
  - **No Tableau**, ao soltar `Data` em **Filtros**, escolha **Intervalo de datas** (*Range of Dates*) e clique em **Avançar** (*Next*). Depois, escolha **Data de início** (*Starting date*) e marque o dia no calendário.

> **Cuidado com a data em inglês.** Se o programa estiver em inglês, ele pode pedir o **mês antes do dia**: 9 de novembro vira `11/9/2026`. Se você digitar `9/11/2026`, ele entende 11 de setembro. Na dúvida, escolha a data no calendário.

No eixo, use `data` com cada dia separado:

- **No Power BI**, escolha `data` em vez de **Hierarquia de datas**, como na Etapa 3.
- **No Tableau**, escolha **Data exata** e depois **Discreto** (*Discrete*), na mesma setinha.

Pinte por `monitor`: na **Legenda** do Power BI ou em **Cor** no Tableau. **No Tableau**, troque também **Automático** por **Barra** (*Bar*), no cartão **Marcas**. Sem isso, ele desenha linhas, e um dia isolado vira um pontinho difícil de ver. Se o eixo não mostrar todas as datas, pare o mouse em cima de cada coluna.

➡️ **Volte ao caso:** faça as **Missões 7 e 8**.

## Qual gráfico eu uso?

| A pergunta é... | Use |
|---|---|
| Quanto, ao todo? | Cartão |
| Quando mudou? | Linhas |
| Qual é o maior? | Barras |
| Como o total se divide? | Colunas empilhadas, com cor |
| Em que combinação de duas coisas? | Mapa de calor |
| E se eu olhar só para uma parte? | Filtro |

## Antes de abrir o gabarito

- você fez as oito missões e escreveu a sua conclusão;
- você conferiu os filtros antes de confiar em um número;
- você sabe dizer qual gráfico responde a cada pergunta;
- você separou o que os gráficos mostram do que você imagina.

Tudo certo? Escreva a sua conclusão no modelo do [guia](README.md) e abra o gabarito comentado.
