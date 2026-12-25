# O painel do Caso 18

> Faça antes as Missões 1 a 7, na [aula](aula.ipynb). Este passo a passo mostra só como montar a página.

A última célula da aula cria três arquivos:

| Arquivo | O que contém |
|---|---|
| `painel_lavanderia.csv` | Uma linha por dia: `dia` e `cheiro`, a porcentagem de pedidos com reclamação de fumaça |
| `painel_ar.csv` | Uma linha por dia: `dia` e `indice`, a medição oficial do Queens |
| `painel_causas.csv` | Uma linha por causa que você deu na Missão 7: `causa` e `reembolso`, em dólares |

Os dois primeiros vêm de lugares diferentes, e é o **dia** que os une. Você vai ligá-los dentro da ferramenta.

**Para baixar os arquivos no Colab:** clique no ícone de pasta, à esquerda. Pare o mouse em cada arquivo, clique nos três pontinhos e escolha **Fazer download** (*Download*). No seu computador, eles ficam na pasta da aula.

## No Power BI

1. Em **Obter dados > Texto/CSV** (*Get data > Text/CSV*), abra o `painel_lavanderia.csv`. Se aparecer antes a janela *Connect to data source*, indique o arquivo em *File path* e clique em **Avançar** (*Next*). Depois, clique em **Carregar** (*Load*). Repita com os outros dois.
2. **A ligação:** abra a **Exibição de modelo** (*Model view*), no terceiro ícone da esquerda. Procure uma linha entre `painel_lavanderia` e `painel_ar`. Ela pode não aparecer sozinha: nesse caso, arraste o `dia` de uma até o `dia` da outra. Se abrir a janela **Nova relação** (*New relationship*), confira se as duas colunas `dia` estão marcadas e clique em **Salvar** (*Save*). A tabela `painel_causas` fica sozinha. Volte à **Exibição de relatório** (*Report view*).
3. **Primeiro gráfico:** crie um **Gráfico de linha e colunas clusterizadas** (*Line and clustered column chart*). Do `painel_lavanderia`, arraste `dia` para o **Eixo X** (*X-axis*). Se ele entrar como **Hierarquia de datas** (*Date Hierarchy*), escolha `dia` na setinha. Arraste `cheiro` para o **Eixo Y da coluna** (*Column y-axis*). Do `painel_ar`, arraste `indice` para o **Eixo Y da linha** (*Line y-axis*).
4. Clique duas vezes no nome de cada campo e escreva um mais claro, como `Pedidos com cheiro (%)` e `Índice oficial do ar`.
5. **Os dois eixos:** com o gráfico selecionado, abra **Formatar visual > Visual** (*Format your visual > Visual*). Em **Eixo Y secundário** (*Secondary y-axis*), ligue **Valores** (*Values*), que pode vir desligado. Sem isso, as duas medidas usam a mesma escala, e as colunas ficam baixinhas.
6. **As cores e a linha:** na mesma tela, em **Linhas** (*Lines*), troque o **Tipo de interpolação** (*Interpolation type*) para **Linear**. Escolha uma cor para as colunas, em **Colunas** (*Columns*), e outra bem diferente para a linha.
7. **Segundo gráfico:** clique em uma parte vazia da página e crie um **Gráfico de barras clusterizado** (*Clustered bar chart*), com `causa` no **Eixo Y** e `reembolso` no **Eixo X**.
8. **Os valores:** ligue os **Rótulos de dados** (*Data labels*). Eles podem sair arredondados, como `0.3K`. Para ver o valor inteiro, abra **Rótulos de dados > Valor** (*Data labels > Value*) e, em **Exibir unidades** (*Display units*), escolha **Nenhum** (*None*).
9. **A barra de Otis:** em **Barras** (*Bars*), procure **Categorias** (*Categories*), escolha a causa dele e troque só aquela cor.
10. Dê nome aos eixos em **Formatar visual > Visual**, no **Título** (*Title*) de cada eixo, que pode vir desligado. Em **Valores** (*Values*), você aumenta as letras. O título do gráfico fica em **Formatar visual > Geral > Título** (*General > Title*).
11. Para o título da página e as frases, use **Inserir > Caixa de texto** (*Insert > Text box*). Se a caixa nascer em cima de um gráfico, arraste-a pela borda.
12. Salve em **Arquivo > Salvar como** (*File > Save as*) e **confira a pasta**: o programa pode sugerir a do caso anterior.

## No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `painel_lavanderia.csv`. A janela pode começar na pasta do caso anterior: confira. Na mesma tela, arraste o `painel_ar.csv` da lista da esquerda até o lado da primeira tabela. O programa liga as duas com um fio. Confira se ele usa o dia dos dois lados: aparece algo como `Dia = Dia (Painel Ar.Csv)`.
2. Para o `painel_causas.csv`, use **Dados > Nova fonte de dados** (*Data > New Data Source*). Ele não se liga aos outros.
3. **Primeiro gráfico:** em uma planilha, escolha no alto à esquerda a fonte que tem as duas tabelas, com um nome como `painel_lavanderia+`. O programa costuma abrir com a outra. Arraste o `Dia` da lavanderia até **Colunas** (*Columns*) e, na setinha dele, escolha **Data exata** (*Exact Date*).
4. Arraste `Cheiro` até **Linhas** (*Rows*). Depois, arraste `Indice` até **Linhas**, à direita do primeiro. Aparecem dois gráficos, um em cima do outro.
5. No cartão **Marcas** (*Marks*), há uma aba para cada medida. Na de `Cheiro`, troque **Automático** (*Automatic*) por **Barra** (*Bar*). Na de `Indice`, escolha **Linha** (*Line*).
6. Na setinha do `Indice`, em **Linhas**, escolha **Eixo duplo** (*Dual Axis*). Os dois gráficos viram um. Se as barras mudarem de forma, repita o passo 5. No menu do eixo direito, **não** clique em **Sincronizar eixo** (*Synchronize Axis*): isso igualaria as escalas, e as barras ficariam baixinhas.
7. **Segundo gráfico:** crie outra planilha e escolha a fonte `painel_causas`. Arraste `Causa` até **Linhas** e `Reembolso` até **Colunas**. Para ver os números, clique em **Mostrar rótulos de marca** (*Show Mark Labels*), o botão com um **T**. Se as barras saírem pequenas, troque **Padrão** (*Standard*), na barra de cima, por **Visualização inteira** (*Entire View*). Para destacar a barra de Otis, arraste `Causa` também até **Cor** (*Color*), clique em **Cor > Editar cores** (*Edit Colors*) e deixe as outras em cinza.
8. Dê nome aos eixos: clique neles com o botão direito e escolha **Editar eixo** (*Edit Axis*). Para aumentar todas as letras de uma vez, use **Formatar > Fonte** (*Format > Font*), no menu de cima, e mude a opção **Planilha** (*Worksheet*). Para trocar o título do gráfico, dê dois cliques nele. Se o nome `Causa` sair cortado no alto, clique nele com o botão direito e escolha **Ocultar rótulos de campo para linhas** (*Hide Field Labels for Rows*).
9. Crie um **Painel** (*Dashboard*), e leve as duas planilhas para ele. Em **Tamanho** (*Size*), abra a lista e escolha **Automático** (*Automatic*). Use **Texto** (*Text*) para o título e as frases. Se a caixa ocupar metade da página, clique nela e só depois puxe a borda. Legendas repetidas podem sair: clique em cada uma e no **X**.

> **No Tableau Public, não use Ctrl+S:** ele publica na internet. Salve em **Arquivo > Salvar como** (*File > Save As*), e **confira duas coisas**: a pasta, que pode ser a do caso anterior, e o tipo, que precisa ser `.twbx`, e não `.twb`. Cuidado também com a opção vizinha, *Save to Tableau Public As*: ela publica.

> **Cuidado com dois eixos.** Cada medida tem a sua escala: uma é porcentagem, e a outra, um índice. A altura de uma não se compara com a da outra. O que importa é se sobem **nos mesmos dias**. Escreva isso na página.

## O que escrever na página

Marge e Otis vão ler juntos, no computador da lavanderia. Use letras grandes e textos curtos. A página precisa de cinco coisas:

1. **Um título com a resposta**, e não com o assunto.
2. **O gráfico dos dias**, com uma frase sobre o dia em que o cheiro subiu e o índice não.
3. **O gráfico da conta**, com o valor de Otis em destaque.
4. **Uma frase para cada um:** em que Marge tem razão e em que Otis tem.
5. **As fontes:** a da medição e a da causa de cada grupo.

➡️ Terminou? Volte ao [guia do caso](README.md), escreva a sua conclusão e só depois abra o [gabarito](gabarito.md).
