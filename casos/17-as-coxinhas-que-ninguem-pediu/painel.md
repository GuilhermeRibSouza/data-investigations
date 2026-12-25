# O painel do Caso 17

> Faça antes as Missões 1 a 7, na [aula](aula.ipynb). Este passo a passo mostra só como montar a página.

A última célula da aula cria dois arquivos, porque a página tem dois gráficos:

| Arquivo | O que contém |
|---|---|
| `painel_horas.csv` | Uma linha a cada 20 minutos: `horario` e os pedidos por mensagem em cada segunda-feira (`set_13`, `set_20`, `set_27` e `out_04`) |
| `painel_canais.csv` | Uma linha por canal: `canal` e `diferenca`, em coxinhas, entre 4 de outubro e uma segunda-feira comum |

**Por que as três segundas comuns, e não só a média?** Assim, Dona Cotinha vê quanto os dias normais variam e pode comparar com 4 de outubro.

**Para baixar os arquivos no Colab:** clique no ícone de pasta, à esquerda. Pare o mouse em cada arquivo, clique nos três pontinhos e escolha **Fazer download** (*Download*). No seu computador, eles ficam na pasta da aula.

## No Power BI

1. Em **Obter dados > Texto/CSV** (*Get data > Text/CSV*), abra o `painel_horas.csv`. Se aparecer antes a janela *Connect to data source*, indique o arquivo em *File path* e clique em **Avançar** (*Next*). Depois, clique em **Carregar** (*Load*). Repita com o `painel_canais.csv`.
2. **Primeiro gráfico:** crie um **Gráfico de linhas** (*Line chart*). Arraste `horario` para o **Eixo X** (*X-axis*) e, na setinha dele, escolha `horario` em vez de **Hierarquia de datas** (*Date Hierarchy*). Arraste as quatro segundas-feiras para o **Eixo Y** (*Y-axis*).
3. No **Eixo Y**, clique duas vezes em cada nome e escreva um mais claro, como `4 de outubro`.
4. **As cores:** com o gráfico selecionado, abra **Formatar visual > Visual > Linhas** (*Format your visual > Visual > Lines*). Em **Série** (*Series*), escolha **uma linha de cada vez**. Enquanto estiver em **Todas** (*All*), a cor fica apagada. Deixe as segundas comuns em cinza e o 4 de outubro em uma cor forte. Ali mesmo, troque o **Tipo de interpolação** (*Interpolation type*) de **Suave** (*Smooth*) para **Linear**, porque a curva disfarça a queda.
5. **A hora da queda:** a linha que marca a hora precisa de uma medida, porque o campo dela só aceita a data. São dois passos:
   - Em **Nova medida** (*New measure*), escreva `Hora da queda = DATE(2021, 10, 4) + TIME(0, 0, 0)`. No `TIME`, troque os zeros pela hora, pelos minutos e pelos segundos que você encontrou na Missão 6.
   - Selecione o gráfico e abra **Análise** (*Analytics*), que tem o desenho de uma lupa, ao lado de **Formatar visual**. Em **Linha constante do eixo X** (*X-Axis Constant Line*), adicione uma linha. Clique no botão **fx**, ao lado de **Valor** (*Value*), e escolha a medida `Hora da queda`.
6. **Segundo gráfico:** clique em uma parte vazia da página e crie um **Gráfico de barras clusterizado** (*Clustered bar chart*), com `canal` no **Eixo Y** e `diferenca` no **Eixo X**. Ligue os **Rótulos de dados** (*Data labels*).
7. Dê nome aos eixos em **Formatar visual > Visual**, no **Título** (*Title*) de cada eixo, que vem desligado. Em **Valores** (*Values*), você aumenta as letras. Para trocar o título do gráfico, use **Formatar visual > Geral > Título** (*General > Title*).
8. Para o título da página e as frases, use **Inserir > Caixa de texto** (*Insert > Text box*). Se a caixa nascer em cima de um gráfico, arraste-a pela borda.
9. Salve em **Arquivo > Salvar como** (*File > Save as*) e **confira a pasta**: o programa pode sugerir a do caso anterior.

## No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `painel_horas.csv`. Para o segundo arquivo, use **Dados > Nova fonte de dados** (*Data > New Data Source*). Não ligue um ao outro.
2. **Primeiro gráfico:** em uma planilha, escolha a fonte `painel_horas`, no alto à esquerda. O programa costuma abrir com a outra. Arraste `Horario` até **Colunas** (*Columns*). Na setinha dele, escolha **Data exata** (*Exact Date*).
3. Arraste **Valores de medida** (*Measure Values*) até **Linhas** (*Rows*) e **Nomes de medida** (*Measure Names*) até **Cor** (*Color*). Entre um passo e outro, o gráfico parece um pente. É normal.
4. No cartão **Valores de medida**, deixe só as quatro segundas-feiras. Arraste a contagem de linhas, `CNT(painel_horas.csv)`, para fora.
5. **As cores:** clique em **Cor > Editar cores** (*Color > Edit Colors*). Deixe as segundas comuns em cinza e o 4 de outubro em uma cor forte.
6. **A hora da queda:** na aba **Análise** (*Analytics*), à esquerda, arraste **Linha constante** (*Constant Line*) até o gráfico e solte em `Horario`. Ela nasce no começo do dia. Clique nela com o botão direito e escolha **Editar** (*Edit*). No campo da data, **não escreva tudo de uma vez**, porque ele se refaz a cada tecla. Clique duas vezes em cada parte, primeiro na hora, depois nos minutos e no `AM/PM`, se houver, e troque uma por vez pela hora que você encontrou na Missão 6.
7. **Segundo gráfico:** crie outra planilha e escolha a fonte `painel_canais`, no alto à esquerda. Arraste `Canal` até **Linhas** e `Diferenca` até **Colunas**. Para ver os números, clique em **Mostrar rótulos de marca** (*Show Mark Labels*), o botão com um **T**. Se as barras saírem pequenas, troque **Padrão** (*Standard*), na barra de cima, por **Visualização inteira** (*Entire View*).
8. Dê nome aos eixos: clique neles com o botão direito e escolha **Editar eixo** (*Edit Axis*). Para aumentar todas as letras de uma vez, use **Formatar > Fonte** (*Format > Font*), no menu de cima, e mude a opção **Planilha** (*Worksheet*).
9. Crie um **Painel** (*Dashboard*), com o tamanho **Automático** (*Automatic*), e leve as duas planilhas para ele. Use **Texto** (*Text*) para o título e as frases. Se a caixa ocupar metade da página, puxe a borda dela.

> **No Tableau Public, não use Ctrl+S:** ele publica na internet. Salve em **Arquivo > Salvar como** (*File > Save As*), e **confira duas coisas**: a pasta, que pode ser a do caso anterior, e o tipo, que precisa ser `.twbx`, e não `.twb`. Cuidado também com a opção vizinha, *Save to Tableau Public As*: ela publica.

> **A linha constante não funcionou?** Escreva a hora da queda no título do gráfico. A página continua funcionando.

> **Horas em outro formato:** se o programa estiver em inglês, o eixo pode mostrar `1:00 PM` em vez de `13:00`. É a mesma hora.

## O que escrever na página

Dona Cotinha vai abrir isto no computador da loja. Use letras grandes e textos curtos. A página precisa de cinco coisas:

1. **Um título com a resposta**, e não com o assunto.
2. **O gráfico das horas**, com a queda marcada.
3. **O gráfico dos canais**, com uma frase sobre quanto se perdeu.
4. **Uma frase sobre Nina** e o bônus.
5. **A fonte do horário:** quem mediu, o que mediu e a conversão para a hora de Brasília.

➡️ Terminou? Volte ao [guia do caso](README.md), escreva a sua conclusão e só depois abra o [gabarito](gabarito.md).
