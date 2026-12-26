# O mapa no painel: qual usar com a conta que você tem

Este arquivo **não é socorro**. O mapa do Power BI depende do tipo da sua conta, e isso não é parte do desafio. Leia sem medo: aqui não há nada sobre o caso.

| A sua conta da Microsoft | No Power BI | No Tableau Public |
|---|---|---|
| De trabalho ou de escola | [Caminho 1](#caminho-1-azure-maps): o visual de mapa | [Caminho 3](#caminho-3-tableau-public) |
| Pessoal (Gmail, Hotmail, Outlook.com) ou nenhuma | [Caminho 2](#caminho-2-pontos-sobre-a-imagem): pontos sobre a imagem do mapa | [Caminho 3](#caminho-3-tableau-public) |

**Os três valem igual na entrega.** Se você só tem conta pessoal e quer um mapa que aproxima e afasta, use o Tableau Public: ele não pede conta para desenhar. O resto do painel, com filtros e contagens, funciona sem conta nos dois programas.

> **Por que é assim?** O Power BI [não aceita e-mail pessoal](https://learn.microsoft.com/en-us/power-bi/fundamentals/service-self-service-signup-purchase-for-power-bi). A Microsoft sugere abrir um teste do Microsoft 365, mas ele pede cartão de crédito. **Você não precisa disso** para este caso.

Nos três caminhos, a tabela tem uma linha por ponto, com `latitude` e `longitude`. Em português, os programas esperam vírgula nos números que você digita; em inglês, ponto.

## Caminho 1: Azure Maps

1. Entre com a sua conta de trabalho ou de escola, no alto da janela.
2. Clique em `latitude`, abra **Ferramentas de coluna** (*Column tools*) e escolha, em **Resumo** (*Summarization*), **Não resumir** (*Don't summarize*). Faça o mesmo com `longitude`. Sem isso, ele soma as latitudes.
3. Insira o visual **Azure Maps**. Arraste `latitude` para **Latitude**, `longitude` para **Longitude**, e a coluna das cores para **Legenda** (*Legend*).
4. Espere. Os pontos aparecem antes, sobre um fundo cinza, e as ruas podem levar meio minuto.

Se aparecer *"To display Azure Maps visuals, sign in"*, ou se o fundo nunca carregar, a sua conta não serve ou o administrador desligou o visual. Siga pelo caminho 2. Os visuais antigos, com *(retiring)* no nome, vão sair do programa: não conte com eles.

## Caminho 2: pontos sobre a imagem

Funciona sem conta. A imagem é o [mapa-fundo.png](mapa-fundo.png), e o segredo é fazer as bordas do gráfico coincidirem com as dela.

1. Ponha `latitude` e `longitude` em **Não resumir**, como no passo 2 do caminho 1.
2. Insira um **gráfico de dispersão** (*Scatter chart*). Arraste `longitude` para o **Eixo X**, `latitude` para o **Eixo Y**, e a coluna das cores para **Legenda**. Deixe **Valores** (*Values*) e **Tamanho** (*Size*) vazios.
3. No formato do visual, abra **Eixo X** (*X-axis*) e **Intervalo** (*Range*): mínimo **-85,385** e máximo **-85,235**.
4. No **Eixo Y** (*Y-axis*): mínimo **34,982** e máximo **35,080**.
5. Abra **Fundo da área de plotagem** (*Plot area background*) e, em **Imagem** (*Image*), escolha o `mapa-fundo.png`.
6. **Não pule este:** em **Ajuste da imagem** (*Image fit*), troque *Center* por ***Stretch***, a opção que estica a imagem até as quatro bordas. Com *Center* e com *Fill*, o mapa sai do lugar **sem avisar**, e os pontos caem na rua errada.
7. Deixe o gráfico um quarto mais largo que alto, para a cidade não ficar achatada.

**Confira:** o crédito *© OpenStreetMap contributors* tem que aparecer inteiro, no canto de baixo à direita. Se ele sumiu, a imagem foi cortada: volte ao passo 6.

Se você usar a coluna **Tamanho**, os pontos podem inchar quando só uma camada estiver ligada.

## Caminho 3: Tableau Public

1. Arraste `Longitude` para **Colunas** (*Columns*) e `Latitude` para **Linhas** (*Rows*). O mapa aparece com **um ponto só**, porque o programa tirou a média.
2. Clique com o botão direito em cada um dos dois campos, lá nas prateleiras, e escolha **Dimensão** (*Dimension*). Agora aparecem todos.
3. Arraste a coluna das cores para **Cor** (*Color*).
4. Para ver os nomes das ruas, abra **Mapa > Mapas de fundo > Ruas** (*Map > Background Maps > Streets*).

Sem internet, use **Mapa > Imagens de fundo** (*Map > Background Images*), com a mesma imagem e os mesmos quatro limites do caminho 2.

> **Não use Ctrl+S no Tableau Public:** ele publica na internet. Salve em **Arquivo > Salvar como** (*File > Save As*) e escolha o tipo `.twbx`.

---

Mapa: ruas, trilhas e rios © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), sob a licença ODbL.
