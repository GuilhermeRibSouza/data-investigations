# O painel do Caso 19

> **Só leia depois da Missão 7.** Este arquivo conta a resposta da Missão 5. Ele mostra só como montar a página, com o que você achou na [aula](aula.ipynb).

A última célula da aula cria dois arquivos, com o que você preencheu nas Missões 5 e 6:

| Arquivo | O que contém |
|---|---|
| `painel_minutos.csv` | Uma linha a cada cinco minutos: `minuto`, contado a partir do começo de cada jogo, uma coluna de consumo para cada dia do seu dicionário `momentos` e a coluna `comparacao`, com a média dos outros jogos |
| `painel_situacoes.csv` | Uma linha para cada situação da sua comparação: `situacao`, `ocasioes` e `quedas` |

**Por que contar os minutos, e não as horas?** Os jogos começaram em horários diferentes. Alinhados pelo minuto, os saltos ficam um em cima do outro.

**Para baixar os arquivos no Colab:** clique no ícone de pasta, à esquerda. Pare o mouse em cada arquivo, clique nos três pontinhos e escolha **Fazer download** (*Download*). No seu computador, eles ficam na pasta da aula.

## No Power BI

1. Em **Obter dados > Texto/CSV** (*Get data > Text/CSV*), abra o `painel_minutos.csv`. Se aparecer antes a janela *Connect to data source*, indique o arquivo em *File path* e clique em **Avançar** (*Next*). Depois, clique em **Carregar** (*Load*). Repita com o `painel_situacoes.csv`. Os dois não se ligam.
2. **Primeiro gráfico:** crie um **Gráfico de linhas** (*Line chart*). Arraste `minuto` para o **Eixo X** (*X-axis*). Se ele aparecer como soma, abra a setinha dele e escolha **Não resumir** (*Don't summarize*). Arraste as colunas dos dias e a `comparacao` para o **Eixo Y** (*Y-axis*).
3. No **Eixo Y**, clique duas vezes em cada nome e escreva um mais claro, como `Sérvia, 24/11`.
4. **As cores:** com o gráfico selecionado, abra **Formatar visual > Visual > Linhas** (*Format your visual > Visual > Lines*). Em **Série** (*Series*), escolha **uma linha de cada vez** e, mais abaixo, abra o grupo **Cor** (*Color*). Use tons diferentes de vermelho para os dias em que a luz caiu, azul para o dia em que não caiu e cinza para a `comparacao`. Ainda em **Linhas**, troque o **Tipo de interpolação** (*Interpolation type*) para **Linear**.
5. **O limite de 60 kW:** abra a **Análise** (*Analytics*), com o ícone de lupa, ao lado de **Formatar visual**. Em **Linha constante do eixo Y** (*Y-Axis Constant Line*), adicione uma linha e escreva `60` em **Valor** (*Value*). Ela nasce clara e meio transparente: em **Linha** (*Line*), escolha uma cor escura e baixe a **Transparência** (*Transparency*).
6. **Segundo gráfico:** clique em uma parte vazia da página e crie um **Gráfico de barras clusterizado** (*Clustered bar chart*), com `situacao` no **Eixo Y** e, no **Eixo X**, `ocasioes` e `quedas`. Ligue os **Rótulos de dados** (*Data labels*).
7. Dê nome aos eixos em **Formatar visual > Visual**, no **Título** (*Title*) de cada eixo, que pode vir desligado. Ele nasce com o nome das colunas: escreva o seu em **Texto do título** (*Title text*). Em **Valores** (*Values*), você aumenta as letras. O título do gráfico fica em **Formatar visual > Geral > Título** (*General > Title*).
8. Para o título da página e as frases, use **Inserir > Caixa de texto** (*Insert > Text box*). Se a caixa nascer em cima de um gráfico, arraste-a pela borda. Se não conseguir, use **Geral > Propriedades** (*General > Properties*) e mude o **Tamanho** (*Size*) e a **Posição** (*Position*).
9. Salve em **Arquivo > Salvar como** (*File > Save as*). Se aparecer a tela *Save a copy*, clique em **Procurar neste dispositivo** (*Browse this device*). **Confira a pasta**: o programa pode sugerir a do caso anterior.

## No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `painel_minutos.csv`. A janela pode começar na pasta do caso anterior: confira. Para o `painel_situacoes.csv`, use **Dados > Nova fonte de dados** (*Data > New Data Source*). Não ligue um ao outro.
2. **Primeiro gráfico:** em uma planilha, escolha no alto à esquerda a fonte `painel_minutos`. O programa costuma abrir com a outra. Arraste o `Minuto` até **Colunas** (*Columns*). Ele entra como soma: na setinha dele, escolha **Dimensão** (*Dimension*) e confira se **Contínuo** (*Continuous*) está marcado.
3. Arraste **Valores de medida** (*Measure Values*) até **Linhas** (*Rows*) e **Nomes de medida** (*Measure Names*) até **Cor** (*Color*). Se o gráfico parecer um pente, falta esse segundo passo.
4. No cartão **Valores de medida**, deixe só as colunas dos dias e a `Comparacao`. Tire a contagem de linhas, `CNT(painel_minutos.csv)`, e a soma do `Minuto`, se ela aparecer: arraste cada uma até a lista de campos, à esquerda. Soltar em cima do gráfico não funciona. Para dar nomes mais claros às linhas, clique no campo, na lista da esquerda, e aperte **F2**.
5. **As cores:** clique em **Cor > Editar cores** (*Color > Edit Colors*). Use tons diferentes de vermelho para os dias em que a luz caiu, azul para o dia em que não caiu e cinza para a `Comparacao`. A lista de cores tem poucos vermelhos: dê dois cliques em um item para escolher o tom.
6. **O limite de 60 kW:** na aba **Análise** (*Analytics*), à esquerda, arraste **Linha constante** (*Constant Line*) até o gráfico e solte em **Valores de medida**. Escreva `60`. Se precisar mudar, clique nela com o botão direito e escolha **Editar** (*Edit*). Se o menu não abrir, clique no eixo e use **Editar linha de referência** (*Edit Reference Line*).
7. **Segundo gráfico:** crie outra planilha e escolha a fonte `painel_situacoes`. Arraste `Situacao` até **Linhas**. Depois, arraste `Ocasioes` e `Quedas` até **Colunas**: ficam dois gráficos, lado a lado. Para ver os números, clique em **Mostrar rótulos de marca** (*Show Mark Labels*), o botão com um **T**. Se as barras saírem pequenas, troque **Padrão** (*Standard*), na barra de cima, por **Visualização inteira** (*Entire View*).
8. Os dois eixos precisam da **mesma escala**, ou uma barra pequena vai parecer grande. Clique em cada um com o botão direito, escolha **Editar eixo** (*Edit Axis*) e marque **Personalizado** (*Custom*), que em algumas versões se chama **Fixo** (*Fixed*). Use o mesmo começo, `0`, e o mesmo fim. Ali você também muda o nome do eixo. A janela não tem botão de OK: feche no **X**.
9. Para aumentar todas as letras de uma vez, use **Formatar > Fonte** (*Format > Font*), no menu de cima, e mude a opção **Planilha** (*Worksheet*). Para trocar o título de um gráfico, dê dois cliques nele. Se os nomes das situações ficarem cortados, puxe a linha que os separa das barras. No painel, puxe também a borda da legenda.
10. Crie um **Painel** (*Dashboard*) e leve as duas planilhas para ele. Em **Tamanho** (*Size*), abra a lista e escolha **Automático** (*Automatic*). Use **Texto** (*Text*) para o título e as frases. Se a caixa ocupar metade da página, clique nela e só depois puxe a borda.

> **No Tableau Public, não use Ctrl+S:** ele publica na internet. Salve em **Arquivo > Salvar como** (*File > Save As*), e **confira duas coisas**: a pasta, que pode ser a do caso anterior, e o tipo, que precisa ser `.twbx`, e não `.twb`. Cuidado também com a opção vizinha, *Save to Tableau Public As*: ela publica.

> **As linhas que caem a zero** não são erro: é o prédio no escuro. Diga isso na página.

## O que escrever na página

Os moradores vão ver isso na parede do salão, em uma reunião em que todos falam ao mesmo tempo. Use letras grandes e textos curtos. A página precisa de cinco coisas:

1. **Um título com o veredito**, e não com o assunto.
2. **O gráfico dos minutos**, com o limite de 60 kW marcado.
3. **O gráfico da comparação**, com uma frase que responda à conta de Seu Valter.
4. **Uma recomendação** com número.
5. **A fonte externa:** quem mediu o mesmo efeito no país.

➡️ Terminou? Volte ao [guia do caso](README.md), escreva a sua conclusão e só depois abra o [gabarito](gabarito.md).
