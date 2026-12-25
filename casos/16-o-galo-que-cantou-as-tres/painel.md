# O painel do Caso 16

> Faça antes as Missões 1 a 7, na [aula](aula.ipynb). Este passo a passo mostra só como montar a página.

A última célula da aula cria o arquivo `painel.csv`. Ele tem uma linha por minuto, das 13h às 17h de 8 de abril, e estas colunas:

| Coluna | O que contém |
|---|---|
| `horario` | O dia e a hora |
| `estufa`, `galinheiro`, `portao` e `varanda` | A luz em cada lugar, em **porcentagem** do maior valor daquele lugar na tarde |

**Por que porcentagem?** O portão recebe quatro vezes mais luz que a varanda. Em lux, a linha da varanda ficaria espremida embaixo. Em porcentagem, as quatro podem ser comparadas.

**Para baixar o arquivo no Colab:** clique no ícone de pasta, à esquerda. Pare o mouse em `painel.csv`, clique nos três pontinhos e escolha **Fazer download** (*Download*). No seu computador, ele fica na pasta da aula.

## No Power BI

1. Em **Obter dados > Texto/CSV** (*Get data > Text/CSV*), abra o `painel.csv`. Se aparecer a janela *Connect to data source*, clique em **Avançar** (*Next*). Depois, clique em **Carregar** (*Load*).
2. Crie um **Gráfico de linhas** (*Line chart*).
3. Arraste `horario` para o **Eixo X** (*X-axis*). Na setinha dele, escolha `horario` em vez de **Hierarquia de datas** (*Date Hierarchy*).
4. Arraste as quatro colunas de lugar para o **Eixo Y** (*Y-axis*), uma a uma. Confira se as quatro entraram.
5. Os nomes aparecem como `Soma de galinheiro` (*Sum of galinheiro*). Clique duas vezes em cada um, no **Eixo Y**, e escreva só o nome do lugar.
6. Dê nome aos eixos: com o gráfico selecionado, abra **Formatar visual > Visual** (*Format your visual > Visual*) e, em **Eixo X** e **Eixo Y**, procure **Título** (*Title*). Ali perto, em **Valores** (*Values*), você aumenta as letras.
7. Para o título da página, use **Inserir > Caixa de texto** (*Insert > Text box*).
8. Salve em **Arquivo > Salvar como** (*File > Save as*) e **confira a pasta**: o programa pode sugerir a do caso anterior.

## No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `painel.csv`. Vá para uma planilha.
2. Arraste `Horario` até **Colunas** (*Columns*). Na setinha dele, escolha **Data exata** (*Exact Date*).
3. Arraste **Valores de medida** (*Measure Values*) até **Linhas** (*Rows*) e **Nomes de medida** (*Measure Names*) até **Cor** (*Color*). Entre um passo e outro, o gráfico parece um pente. É normal.
4. No cartão **Valores de medida**, deixe só as quatro colunas de lugar. Arraste a contagem de linhas, `CNT(painel.csv)`, para fora.
5. Dê nome aos eixos: clique neles com o botão direito e escolha **Editar eixo** (*Edit Axis*). Para aumentar as letras, use **Formatar** (*Format*), no mesmo menu. Se as horas saírem quebradas, como 1:07, vá em **Editar eixo > Marcas de escala** (*Edit Axis > Tick Marks*) e fixe o intervalo em 1 hora.
6. Crie um **Painel** (*Dashboard*), com o tamanho **Automático** (*Automatic*), e leve a planilha para ele. Use **Texto** (*Text*) para o título. Se a caixa ocupar metade da página, puxe a borda dela até o gráfico voltar a crescer.

> **No Tableau Public, não use Ctrl+S:** ele publica na internet. Salve em **Arquivo > Salvar como** (*File > Save As*), e **confira duas coisas**: a pasta, que pode ser a do caso anterior, e o tipo, que precisa ser `.twbx`, e não `.twb`.

> **Horas em outro formato:** se o programa estiver em inglês, o eixo pode mostrar `3:00 PM` em vez de `15:00`. É a mesma hora.

## O que escrever na página

Ellen vai abrir isto no computador do escritório, entre uma tarefa e outra. Use letras grandes e textos curtos. A página precisa de quatro coisas:

1. **Um título com a resposta**, e não com o assunto.
2. **O gráfico**, com o nome dos eixos.
3. **Uma frase sobre Wes.**
4. **A fonte do que veio de fora:** o nome do site e o que ele informa. Seus dados não contêm essa informação, e Ellen precisa poder conferir.

➡️ Terminou? Volte ao [guia do caso](README.md), escreva a sua conclusão e só depois abra o [gabarito](gabarito.md).
