# Preparação para o Caso 15: investigar e mostrar

Este caso não traz comandos novos. O que muda é que ninguém vai dizer qual gráfico fazer. Esta página ajuda você a se organizar e **não dá pistas sobre a solução**.

Deixe o [guia do caso](README.md) aberto ao lado.

## Como investigar sem uma lista de missões

1. **Conheça as fontes.** O que é uma linha em cada tabela? Quem a registrou, uma pessoa ou um aparelho?
2. **Refaça o número da acusação.** Se você não chega ao mesmo total, ainda não entendeu a conta.
3. **Escreva perguntas pequenas.** "Quem foi?" é grande demais. "A diferença é igual em todos os meses?" já vira um gráfico.
4. **Procure o que contradiz a sua ideia.** Se ela sobreviver, fica mais forte.
5. **Confirme por outro caminho.** Prefira uma fonte diferente a outra conta sobre a mesma tabela.
6. **Leia os depoimentos por último.** Forme a sua ideia com os números e só depois compare com o que cada um diz.

Um caderno de investigação ajuda. **Anote os números antes de limpar os dados:** depois, eles mudam.

| Pergunta | Gráfico ou conta | O que encontrei | O que isso supõe | Como posso conferir |
|---|---|---|---|---|
| | | | | |

## Como ligar as tabelas

Antes de ligar, confira se cada tabela abriu com os nomes das colunas. Em `depoimentos`, que só tem textos, o Power BI pode mostrar `Column1`: no editor, clique em **Usar a primeira linha como cabeçalho** (*Use First Row as Headers*). Em algumas versões, a importação de **Texto/CSV** pede o caminho completo do arquivo, em **File path**.

As duas balanças formam uma tabela só, `entregas`. Repare que duas colunas mudam de nome de um arquivo para o outro. Um jeito que funciona de ligar o resto:

![Desenho das tabelas: entregas no centro, ligada a apicultores, dias, envase e alteracoes; galpao ligado a dias](imagens-aula/modelo.png)

- **Ligue `envase` e `alteracoes` pelo código da `entrega`**, e não pela data. Cada linha delas fala de um balde.
- **`depoimentos` não se liga a nada.** Basta ler.
- **No Power BI,** o programa cria ligações sozinho, ao carregar os arquivos e **de novo** quando você junta as balanças. No fim, confira na **Exibição de modelo** (*Model view*): apague as que não estão no desenho e crie as que faltam. Uma linha tracejada é uma ligação **inativa**, que não funciona. Clique nela duas vezes e marque **Tornar esta relação ativa** (*Make this relationship active*).
- **Também no Power BI,** uma cópia das balanças antes da limpeza pode atrapalhar as ligações. É mais simples anotar os números antigos e ficar só com `entregas`. Nas duas tabelas de origem, desmarque **Habilitar carga** (*Enable load*), como no Caso 14.
- **No Tableau,** arraste as tabelas para a direita da união. Na ligação com `apicultores`, use um cálculo de relacionamento, como no Caso 14. `Galpao` fica à direita de `dias`. O programa só acerta sozinho quando os nomes são iguais. Nas outras, escolha os campos: `Data` com `Dia`, `Dia` com `Noite` e `Entrega` com `Entrega`.
- **Também no Tableau,** a união deixa um vazio onde a coluna tem outro nome no outro arquivo. Junte cada par com `IFNULL`, como no Caso 14.

> **Para comparar duas tabelas linha por linha,** você não precisa copiar colunas de uma para a outra. Ponha o código em uma tabela do relatório e, ao lado, uma soma de cada tabela. A ligação cuida do resto, e a mesma conta funciona em qualquer gráfico.

> **No Tableau, linhas podem sumir sem aviso.** Em uma planilha só com textos e datas, uma linha que não tem par na outra tabela não aparece. Ponha sempre uma conta na planilha, como a soma do peso, e ela volta.

> **Atenção à safra.** Quase toda pergunta é sobre 2027. Confira se o filtro de `safra` está ligado.

## Qual recurso usar?

| Preciso... | No Power BI | No Tableau | Relembre em |
|---|---|---|---|
| Filtrar, ordenar e colorir | **Filtros** (*Filters*) e **Formatar** (*Format*) | **Filtros** (*Filters*) e **Marcas** (*Marks*) | [Caso 11](../11-os-picoles-de-uva/aula.md) |
| Montar um painel | Página do relatório | **Painel** (*Dashboard*) | [Caso 11](../11-os-picoles-de-uva/aula.md) |
| Ligar tabelas | **Exibição de modelo** (*Model view*) | Página da fonte de dados | [Caso 12](../12-as-pecas-que-faltam/aula.md) |
| Dividir uma soma por outra | Medida com `DIVIDE` | `SUM` dividido por `SUM` | [Caso 12](../12-as-pecas-que-faltam/aula.md) |
| Calcular só uma parte | `CALCULATE` | `IF` dentro da conta | [Caso 13](../13-as-meias-sem-par/aula.md) |
| Comparar safras ou grupos justos | Filtros e `CALCULATE` | Filtros e `IF` | [Caso 13](../13-as-meias-sem-par/aula.md) |
| Juntar arquivos e limpar códigos | Editor do Power Query (*Transform data*) | União (*Union*), `TRIM` e `UPPER` | [Caso 14](../14-os-passos-impossiveis/aula.md) |
| Contar cada coisa uma vez | **Remover Duplicadas** (*Remove Duplicates*) | `FIXED` com `MIN` | [Caso 14](../14-os-passos-impossiveis/aula.md) |
| Ver um ponto para cada linha | Gráfico de dispersão (*Scatter chart*) | Uma medida em cada eixo e o código em **Detalhe** (*Detail*) | [Caso 14](../14-os-passos-impossiveis/aula.md) |
| Ir do resumo ao detalhe | **Drill-through** | Ação de filtro (*Filter action*) | [Caso 14](../14-os-passos-impossiveis/aula.md) |

## Como fazer um painel para outras pessoas

O painel que você usa para **investigar** tem muitos filtros e gráficos. O que você usa para **mostrar** é outro. Faça em uma página nova.

1. **Escreva a mensagem primeiro**, em uma frase. Ela vira o título.
2. **Escolha um gráfico para cada parte da mensagem.** Se um gráfico não ajuda a contar a história, tire.
3. **Ponha a unidade e o período** em cada título. Quem está no fundo da sala não vai perguntar.
4. **Comece as barras no zero** e use uma cor de destaque só.
5. **Diga o que ainda não se sabe**, em uma linha.
6. **Releia cada nome.** Uma pessoa precisa mesmo aparecer ali?

> **Para mostrar várias contas em um gráfico de barras só:** no Power BI, arraste todas as medidas para o mesmo eixo. No Tableau, ponha **Nomes de medida** (*Measure Names*) em **Linhas** (*Rows*) e **Valores de medida** (*Measure Values*) em **Colunas** (*Columns*). Depois, filtre **Nomes de medida** e deixe só as contas que você quer.

> **O painel do Tableau ficou pequeno?** À esquerda, em **Tamanho** (*Size*), escolha **Automático** (*Automatic*).

> **As letras não crescem no Power BI?** Em gráficos pequenos, o programa encolhe os textos. Com o gráfico selecionado, abra **Formatar** (*Format*) e, nas opções gerais, desligue **Responsivo** (*Responsive*).

> **Ao salvar no Tableau Public, não use Ctrl+S:** ele publica na internet. Use **Arquivo > Salvar como** (*File > Save As*) e escolha o tipo `.twbx`, que leva os dados junto.

Para testar, mostre a alguém por um minuto, tire da frente e pergunte: "O que você entendeu?"

## Aquecimento (opcional)

Três exercícios com a **safra de 2026**, para conferir se a sua montagem está certa. Eles não têm relação com o mistério.

**1.** Quantas entregas houve na safra de 2026, e quantas libras elas somam?

<details>
<summary>Ver resposta</summary>

355 entregas e 11.478 libras. Se o seu número é maior, falta filtrar a safra.
</details>

**2.** Em que mês de 2026 houve mais entregas?

<details>
<summary>Ver resposta</summary>

Julho, com 102. Outubro tem poucas porque as entregas acabaram no dia 9.
</details>

**3.** Em 2026, quem entregou os baldes mais cheios, em média? E os mais vazios?

<details>
<summary>Ver resposta</summary>

Gordon Pike, com 48,0 libras por balde, e Thelma York, com 16,3. Se os nomes não aparecem, confira a ligação com `apicultores`.
</details>

## Antes de abrir o gabarito

- [ ] você respondeu às cinco perguntas de Harold;
- [ ] as partes da diferença, somadas, dão o total;
- [ ] cada nome tem pelo menos duas evidências independentes;
- [ ] você testou pelo menos uma explicação que acabou descartando;
- [ ] o seu painel tem uma página e passou no teste de um minuto;
- [ ] você decidiu o que não vai para o telão;
- [ ] você disse o que ficou em aberto.

Tudo marcado? Volte ao [guia do caso](README.md), escreva a sua conclusão e abra o [gabarito comentado](gabarito.md).
