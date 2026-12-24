# Aula do Caso 14: limpar, comparar e investigar

Nesta aula, você junta e limpa arquivos, cria contas que enxergam **além** do filtro e monta um caminho do resumo ao detalhe. Os treinos usam os **metros** e os **bairros**. Os passos são assunto das missões.

**Como estudar:**
- Escolha **uma** ferramenta e siga só os trechos dela.
- Deixe o [guia do caso](README.md) aberto ao lado. As missões e as dicas estão lá.
- Os nomes dos menus aparecem em português e, entre parênteses, em inglês.
- Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes do fim: eles contam o final.

> **Travou em um passo básico?** Ligar tabelas e criar contas está na [aula do Caso 12](../12-as-pecas-que-faltam/aula.md). Condições, filtros e casas decimais estão na [do Caso 13](../13-as-meias-sem-par/aula.md).

## Etapa 0: olhe antes de limpar

Abra os dois arquivos do aplicativo na sua ferramenta, sem mudar nada, e procure o que não combina.

- **No Power BI:** em **Página Inicial > Obter dados > Texto/CSV** (*Home > Get data > Text/CSV*), escolha o arquivo e clique em **Transformar dados** (*Transform Data*), em vez de Carregar. Em algumas versões, o botão fica na setinha ao lado de **Carregar** (*Load*). Abre-se o **Editor do Power Query**, a oficina de limpeza do Power BI. Traga os quatro arquivos para ele. Para os outros três, use **Nova Fonte** (*New Source*) ou **Obter dados** (*Get data*), dentro do editor.
- **No Tableau:** em **Conectar > Arquivo de texto** (*Connect > Text file*), abra o `app_antigo.csv`. Embaixo, clique em **Atualizar agora** (*Update Now*), se a tabela não aparecer. Os outros arquivos estão à esquerda.

Há quatro problemas:

| Problema | Exemplo |
|---|---|
| Colunas com nomes diferentes | `participante` e `codigo` |
| Unidades diferentes | `minutos` e `segundos` |
| O mesmo código escrito de vários jeitos | `P07`, `p07`, `P07` com espaço |
| A mesma caminhada enviada duas vezes | Dois registros, com a mesma pessoa, data e hora |

> **A ordem importa.** Para a ferramenta, `P07` e `p07` são duas pessoas. Se você tirar as repetições **antes** de arrumar os códigos, algumas escapam. Primeiro padronize, depois tire.

## Etapa 1: juntar e padronizar

### No Power BI

Tudo acontece no Editor do Power Query. Cada passo fica anotado à direita, em **Etapas Aplicadas** (*Applied Steps*). Errou? Clique no **X** do passo.

> **O editor tem duas versões, com botões um pouco diferentes.** Se não achar **Transformar > Cortar**, procure em **Transformar coluna > Transformações de texto** (*Transform column > Text transforms*). Se a faixa só mostrar ícones, abra-a na setinha do canto direito.

> **Para contar as linhas** aqui dentro, use **Transformar > Contar Linhas** (*Transform > Count Rows*). Anote o número e apague esse passo no **X**, senão a tabela vira um número só.

**Confira os cabeçalhos** das quatro consultas. Se alguma tiver `Column1`, use **Usar a Primeira Linha como Cabeçalho** (*Use First Row as Headers*).

**Na consulta `app_novo`:**

1. Clique na coluna `segundos`. Na guia **Transformar** (*Transform*), escolha **Padrão > Dividir** (*Standard > Divide*) e digite `60`.
2. Dê dois cliques no nome da coluna e troque por `minutos`.
3. Renomeie `codigo` para `participante`.

**Para juntar:**

1. Clique na consulta `app_antigo`. Na guia **Página Inicial** (*Home*), abra a setinha de **Acrescentar Consultas** (*Append Queries*) e escolha **Acrescentar Consultas como Novas** (*Append Queries as New*).
2. Escolha `app_novo` como segunda tabela e clique em **OK**.
3. À direita, em **Nome** (*Name*), troque por `registros`.

As colunas são unidas **pelo nome**. Por isso, você renomeou antes.

**Na consulta `registros`:**

1. Clique com o botão direito no título de `participante` e escolha **Transformar > Cortar** (*Transform > Trim*), que tira os espaços das pontas.
2. De novo com o botão direito, escolha **Transformar > MAIÚSCULA** (*Transform > UPPERCASE*).
3. Renomeie a coluna para `pessoa`.
4. Na setinha do título, desmarque `TESTE`. Se ele não aparecer na lista, clique em **Carregar mais** (*Load more*).

Por fim, clique com o botão direito em `app_antigo` e desmarque **Habilitar carga** (*Enable load*). Aparece um aviso de possível perda de dados: clique em **Continuar** (*Continue*). Faça o mesmo com `app_novo`. Elas continuam alimentando `registros`, mas não ocupam lugar no modelo. Clique em **Fechar e Aplicar** (*Close & Apply*).

### No Tableau

1. Arraste o `app_novo.csv` para **baixo** do `app_antigo.csv`, até aparecer **União** (*Union*). Solte ali, e não em **Nova tabela de base** (*New Base Table*), que fica logo abaixo. Uma **união** empilha as linhas de dois arquivos. Ela continua com o nome `app_antigo.csv`.
2. Como os nomes são diferentes, `Participante` fica vazio nas linhas do aplicativo novo, e `codigo` fica vazio nas do antigo. O mesmo acontece com `Minutos` e `segundos`. Você resolve isso com campos calculados.
3. Vá a uma planilha e crie dois campos, em **Análise > Criar campo calculado** (*Analysis > Create Calculated Field*).

Nome: `Pessoa limpa`

```text
UPPER(TRIM(IFNULL([Participante], [codigo])))
```

Nome: `Duracao`

```text
IFNULL([Minutos], [segundos] / 60)
```

- `codigo` e `segundos` só existem no segundo arquivo, e o Tableau os deixa em **minúsculas**. A fórmula precisa do nome exato, como aparece no painel **Dados**.
- `IFNULL` usa o primeiro valor. Se ele estiver vazio, usa o segundo.
- `TRIM` tira os espaços das pontas. `UPPER` põe tudo em maiúsculas.

### Ligue as tabelas

São três: os registros no centro, os participantes de um lado e os dias do outro.

![Desenho das três tabelas: registros no centro, ligada a participantes pelo código e a dias pela data](imagens-aula/modelo.png)

- **No Power BI:** na **Exibição de modelo** (*Model view*), ligue `pessoa` com `pessoa` e `data` com `dia`. O programa pode já ter feito a primeira ligação sozinho. As duas são de **Muitos para um** (*Many to one*).
- **No Tableau:** volte à página da fonte de dados e arraste `participantes.csv` e `dias.csv` para a direita da união. Na ligação dos dias, escolha `Data` e `Dia`. Na dos participantes, abra a lista do lado dos registros, escolha **Criar cálculo de relacionamento** (*Create Relationship Calculation*) e escreva a mesma fórmula de `Pessoa limpa`. Do outro lado, escolha `Pessoa`.

**Treino 1.** Quantas linhas a união tem, com os testes? E sem eles?

<details>
<summary>Ver resposta</summary>

3.234 com os testes e 3.228 sem eles. No Power BI, o primeiro número é a soma das linhas dos dois arquivos, que estão no guia. No Tableau, conte `Registro`. Os testes aparecem com `Nome` **nulo** (*Null*), porque `TESTE` não está na lista de participantes.
</details>

➡️ **Volte ao caso:** faça as **Missões 1 e 2**. No Tableau, tire o nome nulo dos gráficos: clique nele com o botão direito e escolha **Excluir** (*Exclude*).

> **Anote os totais antes de seguir.** Na próxima etapa, as repetições saem, e no Power BI os números antigos somem junto. Guarde os envios e os passos dos cinco primeiros.

## Etapa 2: tirar as repetições

O que torna uma caminhada única? Não é o `registro`: cada envio ganha um número novo. É a combinação de **pessoa, data e hora de início**. Ninguém começa duas caminhadas no mesmo minuto.

### No Power BI

1. Volte ao editor, em **Página Inicial > Transformar dados** (*Home > Transform data*), e abra a consulta `registros`.
2. Clique em `pessoa`. Segurando **Ctrl**, clique em `data` e em `inicio`. As três ficam marcadas.
3. Com o botão direito em uma delas, escolha **Remover Duplicadas** (*Remove Duplicates*).
4. Clique em **Fechar e Aplicar** (*Close & Apply*).

Se você marcar **todas** as colunas, nada sai, porque o `registro` é sempre diferente.

### No Tableau

Aqui, você não apaga as linhas. Você marca quais valem. Crie o campo `Vale`:

```text
[Pessoa limpa] <> "TESTE"
AND [Registro] = {FIXED [Pessoa limpa], [Data], [Inicio] : MIN([Registro])}
```

O trecho entre chaves é novo. Leia assim: "**para cada** combinação de pessoa, data e início, ache o menor número de registro". Se a caminhada foi enviada duas vezes, só o primeiro envio tem esse número.

Agora, crie um campo com os metros que valem, `Metros unicos`:

```text
IF [Vale] THEN [Metros] END
```

Daqui em diante, use `Metros unicos` em vez de `Metros`. Para os passos e a duração, crie campos do mesmo jeito. Se você contar os registros em que `Vale` é falso, os 6 testes entram junto com as repetições.

**Treino 2.** Quantas caminhadas diferentes há? Quantos envios eram repetidos?

<details>
<summary>Ver resposta</summary>

3.124 caminhadas, e 104 envios repetidos. Se você tivesse tirado as repetições **antes** de arrumar os códigos, 54 delas teriam escapado.
</details>

➡️ **Volte ao caso:** faça a **Missão 3**.

## Etapa 3: contas que enxergam além do filtro

Em uma tabela por participante, cada linha só enxerga **aquele** participante. É o que você quer quase sempre. Mas, para dizer "ele fez 5% do total", a mesma linha precisa enxergar **dois** números: o dele e o de todos.

### A fatia do total

**No Power BI**, com `registros` selecionada, clique em **Nova medida** (*New measure*), na guia **Ferramentas da tabela** (*Table tools*), e crie uma de cada vez:

```dax
Total de metros = SUM(registros[metros])
```

```dax
Fatia dos metros = DIVIDE([Total de metros], CALCULATE([Total de metros], ALL(participantes)))
```

`ALL(participantes)` manda **ignorar** qualquer filtro que venha da tabela `participantes`. Em cada linha, a parte de baixo da divisão é sempre o total geral.

**No Tableau:**

```text
SUM([Metros unicos]) / MIN({SUM([Metros unicos])})
```

Uma conta entre chaves, sem dizer "para cada", vale para a **tabela inteira**. Ela dá o mesmo número em todas as linhas. O `MIN` só está ali porque o Tableau exige uma conta dos dois lados da divisão.

Mostre o resultado como porcentagem. **No Power BI,** clique na medida e no botão **%**, em **Ferramentas de medida** (*Measure tools*). **No Tableau,** clique no campo com o botão direito e escolha **Propriedades padrão > Formato de número > Porcentagem** (*Default Properties > Number Format > Percentage*).

### A fatia do grupo

E se a comparação for com o **bairro** da pessoa, e não com todos?

**No Power BI:**

```dax
Metros do bairro = CALCULATE([Total de metros], ALLEXCEPT(participantes, participantes[bairro]))
```

`ALLEXCEPT` ignora todos os filtros da tabela, **exceto** o do bairro. Ponha `bairro` **e** `nome` na tabela: sem a coluna do bairro à vista, não há filtro para manter. Para a fatia, divida: `Fatia do bairro = DIVIDE([Total de metros], [Metros do bairro])`.

**No Tableau**, com o nome `Metros do bairro`:

```text
{FIXED [Bairro] : SUM([Metros unicos])}
```

Leia: "para cada bairro, some os metros". O resultado se repete em todas as pessoas do bairro. Em um gráfico, use com **Mínimo** (*Minimum*), e não com soma, para ele não ser somado várias vezes. Para a fatia, crie `SUM([Metros unicos]) / MIN([Metros do bairro])`.

> **`FIXED` não liga para os filtros comuns.** Se você filtrar um bairro, a conta entre chaves continua usando todos os dados. Para que ela obedeça a um filtro, clique nele com o botão direito e escolha **Adicionar ao contexto** (*Add to Context*).

**Treino 3.** Que bairro somou mais metros, e que fatia do total ele tem? Em Coqueiral, quem andou mais, e que fatia do **bairro** essa pessoa tem?

<details>
<summary>Ver resposta</summary>

Centro, com 25% do total, quase empatado com Praia. Em Coqueiral, Davi Castro, com 27% dos metros do bairro.
</details>

### Cada um comparado consigo mesmo

Uma pessoa que anda pouco e outra que anda muito podem ter o mesmo **hábito**. Para enxergar o hábito, compare a pessoa com ela mesma em duas situações.

Exemplo: as pessoas andam mais no fim de semana? Não basta somar, porque há 40 dias úteis e só 16 de fim de semana. Compare **por dia**.

**No Power BI:**

```dax
Metros por dia = DIVIDE([Total de metros], COUNTROWS(dias))
```

```dax
Metros por dia no fim de semana = CALCULATE([Metros por dia], dias[dia_semana] IN {"6 sáb", "7 dom"})
```

```dax
Metros por dia útil = CALCULATE([Metros por dia], NOT dias[dia_semana] IN {"6 sáb", "7 dom"})
```

`IN` quer dizer "é um destes".

**No Tableau**, crie `Metros por dia no fim de semana`:

```text
SUM(IF [Dia Semana] IN ("6 sáb", "7 dom") THEN [Metros unicos] END)
/ MIN({COUNTD(IF [Dia Semana] IN ("6 sáb", "7 dom") THEN [Data] END)})
```

A parte de cima soma os metros. A de baixo conta os dias diferentes, na tabela **inteira**. Assim, uma pessoa que não andou em um sábado é dividida pelos 16 dias mesmo assim. Para `Metros por dia util`, escreva `NOT` antes do campo, nas duas partes: `IF NOT [Dia Semana] IN ("6 sáb", "7 dom") THEN ...`

Depois, divida um pelo outro. Acima de 1, a pessoa anda mais no fim de semana. Abaixo de 1, anda menos. Mostre duas casas decimais: sem elas, 1,3 e 0,8 viram "1" e "1".

**Treino 4.** Em que bairro o hábito de andar mais no fim de semana é mais forte? Quantas vezes mais?

<details>
<summary>Ver resposta</summary>

Praia, com 1,6 vezes os metros de um dia útil. O mais fraco é Vila Nova, com 1,3.
</details>

➡️ **Volte ao caso:** faça as **Missões 4 e 5**. Para o ritmo, você vai precisar de uma conta **em cada linha** da tabela de registros:

- **No Power BI:** selecione `registros` e clique em **Nova coluna** (*New column*), e não em Nova medida. Uma **coluna calculada** guarda um valor para cada linha. Exemplo: `velocidade = DIVIDE(registros[metros], registros[minutos])`.
- **No Tableau:** é um campo calculado comum, sem `SUM`: `[Metros unicos] / [Duracao]`.

## Etapa 4: um limite que você move

Quantas caminhadas passam de 3 quilômetros? E de 5? Em vez de criar uma conta para cada limite, crie **um parâmetro**: um número que quem lê o painel muda com o mouse.

### No Power BI

1. Na guia **Modelagem** (*Modeling*), clique em **Novo parâmetro > Intervalo numérico** (*New parameter > Numeric range*).
2. Nome: `Distancia minima`. Tipo: **Número inteiro** (*Whole number*). Mínimo `0`, máximo `10000`, incremento `500`, padrão `0`.
3. Deixe marcada a opção de adicionar a segmentação à página e clique em **Criar** (*Create*).

Aparece uma barra na página e uma tabela nova no painel **Dados** (*Data*). Dentro dela, há uma medida com o valor escolhido. Em inglês, ela se chama `Distancia minima Value`. Em português, o nome pode ser outro: use o que aparecer no **seu** painel.

```dax
Caminhadas longas = COUNTROWS(FILTER(registros, registros[metros] >= [Distancia minima Value]))
```

`FILTER` passa por cada linha de `registros` e fica só com as que atendem à condição. `COUNTROWS` conta o que sobrou.

```dax
Maior menos menor =
VAR longas = FILTER(registros, registros[metros] >= [Distancia minima Value])
RETURN MAXX(longas, registros[metros]) - MINX(longas, registros[metros])
```

- `VAR` guarda um resultado com um nome, para usar depois do `RETURN`.
- `MAXX` e `MINX` acham o maior e o menor valor **dentro daquela lista**.

### No Tableau

1. No painel **Dados** (*Data*), abra a setinha do alto e escolha **Criar parâmetro** (*Create Parameter*).
2. Nome: `Distancia minima`. Tipo: **Inteiro** (*Integer*). Valores permitidos: **Intervalo** (*Range*). Marque as três caixas e preencha: **Mínimo** (*Minimum*) `0`, **Máximo** (*Maximum*) `10000` e **Tamanho da etapa** (*Step size*) `500`.
3. Clique nele com o botão direito e escolha **Mostrar parâmetro** (*Show Parameter*). Mude o valor pelas setinhas do controle.

Sozinho, o parâmetro não faz nada. Ele precisa estar em uma conta. Crie `Caminhadas longas`:

```text
COUNT(IF [Metros unicos] >= [Distancia minima] THEN [Registro] END)
```

E `Maior menos menor`:

```text
MAX(IF [Metros unicos] >= [Distancia minima] THEN [Metros unicos] END)
- MIN(IF [Metros unicos] >= [Distancia minima] THEN [Metros unicos] END)
```

### Leia com cuidado

A diferença entre o maior e o menor mostra se uma pessoa **varia**. Mas ela engana quando sobram poucas caminhadas: com uma só, a diferença é sempre **zero**. Mostre as duas contas juntas.

**Treino 5.** Filtre o bairro **Praia** (no Power BI, arraste `bairro` até **Filtros nesta página**, *Filters on this page*; no Tableau, até **Filtros**, *Filters*) e ponha o limite em 3.000 metros. Quantas caminhadas sobram? Quem tem mais? E quem ficou com menos de cinco?

<details>
<summary>Ver resposta</summary>

181 caminhadas. Ângela Serra tem 41. Raul Teles e Wanda Peixoto ficaram com menos de cinco: para essas duas pessoas, a diferença não diz muito.
</details>

➡️ **Volte ao caso:** faça a **Missão 6**.

## Etapa 5: do resumo ao detalhe

Um resumo diz **quem** olhar. O detalhe mostra **o que** a pessoa fez. Vamos ligar os dois.

### O detalhe: um ponto para cada caminhada

O **gráfico de dispersão** usa um número em cada eixo. No treino, minutos na horizontal e metros na vertical. Enquanto monta, filtre `nome` e deixe só **Bruna Lins**. Tire esse filtro só depois de criar a ligação.

- **No Power BI:** em uma página nova, chamada `Detalhe`, crie um **Gráfico de dispersão** (*Scatter chart*). Ponha `minutos` no **Eixo X**, `metros` no **Eixo Y** e `registro` em **Valores** (*Values*). Os eixos aparecem como **Soma** (*Sum*). Deixe assim: cada ponto é um registro só, então a soma é o próprio valor. Não troque por "Não resumir", que faz o gráfico dar erro.
- **No Tableau:** em uma planilha chamada `Detalhe`, ponha `Duracao` em **Colunas** (*Columns*), `Metros unicos` em **Linhas** (*Rows*) e `Registro` em **Detalhe** (*Detail*), no cartão **Marcas** (*Marks*). Se aparecer um aviso sobre muitos valores, clique em **Adicionar todos os membros** (*Add all members*). O aviso de valores nulos (*nulls*) vem dos envios repetidos, que ficaram sem valor: pode ignorar.

![Gráfico de dispersão de Bruna Lins: quanto mais minutos, mais metros, com os pontos espalhados em volta de uma linha](imagens-aula/detalhe.png)

Repare que os pontos se espalham. Mesmo quem anda sempre do mesmo jeito varia um pouco.

### Uma data no eixo

- **No Tableau:** ponha `Data` no eixo e, na setinha dela, escolha **Data exata** (*Exact Date*). O Tableau troca os pontos por linhas: no cartão **Marcas** (*Marks*), mude **Automático** (*Automatic*) para **Círculo** (*Circle*).
- **No Power BI:** com um ponto para cada registro, o gráfico de dispersão não aceita datas. Use o **número do dia**. Com `registros` selecionada, em **Nova coluna** (*New column*), crie:

```dax
dia_numero = DATEDIFF(DATE(2027, 4, 5), registros[data], DAY) + 1
```

`DATEDIFF` conta os dias entre duas datas. O dia 1 é 5 de abril, o primeiro do desafio. Para saber a data exata de um ponto, ponha também uma **Tabela** (*Table*) na página, com `data`, `inicio` e os números.

### A ligação

**No Power BI, com o drill-through:**

1. Na página `Detalhe`, clique em um espaço vazio. No painel **Visualizações** (*Visualizations*), procure **Drill-through** e arraste `nome` até lá. Aparece um botão de voltar, com uma seta. No editor, use **Ctrl+clique** nele. Se ele cobrir um título, arraste-o.
2. Volte ao resumo: um gráfico de barras por `nome`.
3. Clique com o **botão direito** em uma barra e escolha **Drill-through > Detalhe**. A página abre só com aquela pessoa.

**No Tableau, com uma ação:**

1. Crie uma planilha chamada `Resumo`, com um gráfico de barras de `Metros unicos` por `Nome`.
2. Crie um painel, no ícone **Novo painel** (*New Dashboard*). À esquerda, em **Tamanho** (*Size*), escolha **Automático** (*Automatic*). Arraste para ele o `Resumo` e o `Detalhe`.
3. No menu **Painel > Ações** (*Dashboard > Actions*), clique em **Adicionar ação > Filtrar** (*Add Action > Filter*).
4. Na origem, deixe só `Resumo`. No destino, só `Detalhe`. Em **Executar ação em** (*Run action on*), escolha **Selecionar** (*Select*). Em **Limpar a seleção** (*Clearing the selection will*), escolha **Excluir todos os valores** (*Exclude all values*): sem ninguém selecionado, o detalhe fica vazio.
5. Clique em uma barra do resumo: o detalhe mostra só aquela pessoa.

**Treino 6.** Abra o detalhe de **Bruna Lins**. Qual foi a distância da maior caminhada dela, e quanto tempo levou?

<details>
<summary>Ver resposta</summary>

11.129 metros, em 105 minutos. Ela é triatleta.
</details>

➡️ **Volte ao caso:** faça as **Missões 7 e 8**.

> **Para tirar só algumas caminhadas de uma conta,** use uma condição que as descreva, como na Etapa 2 do Caso 13. Descreva o **comportamento**, e não só o nome da pessoa: as caminhadas honestas dela continuam valendo.

## O que você aprendeu, nas duas ferramentas

| Ideia | No Power BI | No Tableau |
|---|---|---|
| Empilhar arquivos | Acrescentar Consultas | União |
| Padronizar textos | Cortar e MAIÚSCULA | `TRIM` e `UPPER` |
| Contar cada caminhada uma vez | Remover Duplicadas | `{FIXED ... : MIN([Registro])}` |
| Comparar com o total | `ALL` | Conta entre chaves |
| Comparar com o grupo | `ALLEXCEPT` | `FIXED` |
| Limite que se move | Parâmetro e `FILTER` | Parâmetro e `IF` |
| Do resumo ao detalhe | Drill-through | Ação de filtro |

## Antes de abrir o gabarito

- você arrumou os códigos antes de tirar as repetições;
- você sabe dizer se cada conta enxerga a pessoa, o grupo ou todos;
- você conferiu quantas caminhadas há por trás de cada comparação;
- você escreveu a sua explicação **antes** de abrir a prova.

Tudo certo? Escreva a sua conclusão no modelo do [guia](README.md) e abra o gabarito comentado.
