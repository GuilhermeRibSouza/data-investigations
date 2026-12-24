# Aula do Caso 13: comparar períodos com justiça

Nesta aula, você liga duas tabelas de acontecimentos a um calendário e aprende a comparar um período com outro. Os treinos usam as **lavagens**. As meias são assunto das missões.

**Como estudar:**
- Escolha **uma** ferramenta e siga só os trechos dela.
- Deixe o [guia do caso](README.md) aberto ao lado. As missões e as dicas estão lá.
- Os nomes dos menus aparecem em português e, entre parênteses, em inglês.
- Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes do fim: eles contam o final.

> **Travou em um passo básico?** Importar, salvar, criar uma medida e fazer um mapa de calor estão, com todos os cliques, na [aula do Caso 12](../12-as-pecas-que-faltam/aula.md).

## Etapa 0: um calendário no meio

Lavagens e meias são duas **tabelas fato**: cada uma guarda os seus acontecimentos. Não dá para ligar uma à outra diretamente. Em um mesmo dia, há várias linhas de lavagens e várias de meias, e a ferramenta não saberia qual vai com qual.

A saída é uma tabela em que cada dia aparece **uma vez só**: o calendário. As duas se ligam a ele.

![Desenho das três tabelas: o calendário no centro, ligado às lavagens e às meias pela data](imagens-aula/modelo.png)

O calendário tem **todos** os dias, até os que a lavanderia não abriu. Isso é importante: em uma tabela só de acontecimentos, um dia sem nada simplesmente não existe, e você não percebe o zero.

### No Power BI

1. Em **Página Inicial > Obter dados > Texto/CSV** (*Home > Get data > Text/CSV*), importe `calendario.csv`, `lavagens.csv` e `meias.csv`, um de cada vez. Se o programa pedir um e-mail, clique em **Cancelar** (*Cancel*): você não precisa de conta. Salve o arquivo no seu computador.
2. Na **Exibição de modelo** (*Model view*), arraste `data_lavagem`, de `lavagens`, até `data`, de `calendario`. Abre-se a janela **Novo relacionamento** (*New relationship*). Confira se está em **Muitos para um** (*Many to one*) e clique em **Salvar** (*Save*). O `1` deve ficar do lado do calendário.
3. Faça o mesmo com `data_sumico`, de `meias`.
4. Se houver uma linha direta entre `lavagens` e `meias`, exclua.
5. Agora, avise que esta é a sua tabela de datas. **Volte à exibição de relatório**, no primeiro ícone à esquerda. No painel **Dados** (*Data*), clique em `calendario`. Na guia **Ferramentas da tabela** (*Table tools*), clique em **Marcar como tabela de data** (*Mark as date table*), ligue a opção, escolha a coluna `data` e salve.

O passo 5 faz as contas de período, da Etapa 3, funcionarem com segurança. O Power BI só aceita se a coluna não tiver dias repetidos nem faltando.

### No Tableau

1. Em **Conectar > Arquivo de texto** (*Connect > Text file*), abra primeiro o `calendario.csv`. Ele será a tabela central.
2. Arraste `lavagens.csv` para a direita dele. Embaixo, há duas listas para escolher os campos (*Select a field*): escolha `Data` em uma e `Data Lavagem` na outra.
3. Arraste `meias.csv` para perto do **calendário**, e não das lavagens, e ligue `Data` a `Data Sumico`.
4. Confira: as duas linhas saem do calendário. Salve em **Arquivo > Salvar como** (*File > Save As...*). Em **Tipo** (*Save as type*), troque `.twb` por `.twbx`. Lembre-se: **Ctrl+S publica na internet**.

> **A regra de ouro:** para separar por mês, dia da semana ou evento, use sempre as colunas do **calendário**. Se você usar `data_lavagem` em um gráfico de meias, a conta sai errada.

## Etapa 1: os totais

Crie a primeira conta.

**No Power BI**, com a tabela `lavagens` selecionada, em **Nova medida** (*New measure*):

```dax
Total de lavagens = SUM(lavagens[quantidade])
```

**No Tableau**, em **Análise > Criar campo calculado** (*Analysis > Create Calculated Field*), com o nome `Total de lavagens`:

```text
SUM([Quantidade])
```

Faça um gráfico de colunas de `Total de lavagens` por `ano_mes`. Se as colunas vierem pela altura, ordene por `ano_mes`, em ordem crescente, para o tempo andar da esquerda para a direita. No Power BI, isso fica nos três pontinhos do visual, em **Classificar por** (*Sort by*). Abra o menu duas vezes: na primeira, escolha `ano_mes`; na segunda, **Classificação crescente** (*Sort ascending*). No Tableau, o botão **T**, na barra do alto, mostra os números no gráfico.

**Treino 1.** Qual foi o mês com mais lavagens? O que parece ter mudado em setembro de 2026?

<details>
<summary>Ver resposta</summary>

Dezembro de 2026, com 1.915 lavagens. Em setembro de 2026, o movimento deu um salto. Você descobre o motivo na próxima etapa.
</details>

➡️ **Volte ao caso:** faça as **Missões 1 e 2**.

## Etapa 2: uma conta com condição

Às vezes, você quer somar só uma parte: as lavagens de **uma** máquina, por exemplo. Um filtro resolve, mas ele muda o gráfico inteiro. Quando a condição fica dentro da conta, você pode mostrar a parte e o todo lado a lado.

### No Power BI

```dax
Lavagens da L5 = CALCULATE([Total de lavagens], lavagens[maquina] = "L5")
```

- A primeira parte diz **o que** calcular.
- A segunda diz **em que condição**. Textos vão entre aspas.
- Para exigir duas condições, acrescente outra depois de uma vírgula.

`CALCULATE` é a função mais importante do DAX. Leia assim: "calcule isto, como se o filtro fosse este".

> **Cuidado:** ela **troca** o filtro daquela coluna. Em um gráfico separado por `maquina`, a medida `Lavagens da L5` mostra o valor da L5 em **todas** as barras. Não é defeito: você pediu sempre a L5. Separe por outra coluna, como `ano_mes`.

### No Tableau

Crie o campo `Lavagens da L5`:

```text
SUM(IF [Maquina] = "L5" THEN [Quantidade] END)
```

- O `IF` olha linha por linha: se a máquina é a L5, fica com a quantidade; se não é, fica com nada.
- O `SUM` soma o que ficou. Todo `IF` termina com `END`.
- Se a tabela tem uma linha para cada coisa, em vez de uma quantidade, **conte**: troque `SUM` por `COUNT` e, depois do `THEN`, ponha a coluna do código.
- Para exigir duas condições, junte com `AND`: `IF [Maquina] = "L5" AND [Quantidade] > 10 THEN ...`

> **Apareceu um aviso de valores nulos** (*nulls*)**?** São os meses em que nenhuma linha atende à condição. Aqui, isso é esperado.

**Treino 2.** Mostre `Lavagens da L5` por `ano_mes`. Em que mês ela aparece pela primeira vez? Quantas lavagens ela fez ao todo?

<details>
<summary>Ver resposta</summary>

Setembro de 2026. A L5 é uma máquina **nova**, e fez 2.150 lavagens. É ela que explica o salto do Treino 1.
</details>

## Etapa 3: o mesmo período do ano anterior

A lavanderia lava mais em janeiro do que em outubro. Ela está crescendo? Não dá para saber: no inverno, sempre se lava mais. Isso se chama **sazonalidade**, um sobe e desce que se repete todo ano.

Para saber se algo **mudou**, compare janeiro com o janeiro anterior.

### No Power BI

```dax
Lavagens no ano anterior = CALCULATE([Total de lavagens], SAMEPERIODLASTYEAR(calendario[data]))
```

`SAMEPERIODLASTYEAR` pega as datas que estão na tela e volta um ano. É por isso que o calendário precisa estar completo.

Depois, a variação:

```dax
Variação das lavagens = DIVIDE([Total de lavagens] - [Lavagens no ano anterior], [Lavagens no ano anterior])
```

Com a medida selecionada, clique no botão **%**, em **Ferramentas de medida** (*Measure tools*).

Para conferir, crie um visual **Tabela** (*Table*) com `ano_mes` e as três medidas. Depois, no painel **Filtros** (*Filters*), arraste `temporada` até **Filtros nesta página** (*Filters on this page*) e marque só `2026_27`. Sem esse filtro, os primeiros meses ficam vazios, porque o ano anterior deles não está nos dados, e a linha de total compara 18 meses com 6.

### No Tableau

Aqui, a coluna `temporada` faz o trabalho. Crie dois campos:

```text
Lavagens 2025_26:  SUM(IF [Temporada] = "2025_26" THEN [Quantidade] END)
Lavagens 2026_27:  SUM(IF [Temporada] = "2026_27" THEN [Quantidade] END)
```

O nome antes dos dois-pontos vai no alto da janela. A conta vai na área grande. Depois, a variação:

```text
([Lavagens 2026_27] - [Lavagens 2025_26]) / [Lavagens 2025_26]
```

Dê a ela o nome `Variação das lavagens`. No painel **Dados**, clique nela com o botão direito e escolha **Propriedades padrão > Formato de número > Porcentagem** (*Default Properties > Number Format > Percentage*).

Para conferir, ponha `Mes` em **Linhas** (*Rows*), dê dois cliques em cada uma das três contas e filtre `Mes` para ficar só com `01_jan`, `02_fev`, `09_set`, `10_out`, `11_nov` e `12_dez`. Os outros meses só existem em uma temporada. **Ponha sempre a coluna antes das contas.** Em uma planilha vazia, os dois cliques criam gráficos de pontos. Para ver o total dos meses filtrados, tire `Mes` de **Linhas** depois.

### As duas temporadas em um gráfico

Nas duas ferramentas, também dá para **ver** a comparação: um gráfico de colunas com `mes` no eixo e `temporada` separando as cores. No Power BI, use o **Gráfico de colunas clusterizado** (*Clustered column chart*), com `temporada` em **Legenda** (*Legend*). No Tableau, ponha `Mes` e depois `Temporada` em **Colunas** (*Columns*), e `Temporada` também em **Cor** (*Color*).

Como `mes` segue o ano do calendário, janeiro e fevereiro ficam à esquerda, embora venham **depois** de dezembro na temporada. Leia de setembro a dezembro e volte para janeiro.

![Colunas das lavagens por mês, com as duas temporadas lado a lado: a segunda é mais alta em todos os meses comparáveis](imagens-aula/temporadas.png)

**Treino 3.** De setembro a fevereiro, em que mês as lavagens mais cresceram em relação ao ano anterior? Quanto?

<details>
<summary>Ver resposta</summary>

Setembro, com 30%. Todos os meses cresceram entre 23% e 30%. Faz sentido: eram quatro máquinas, e agora são cinco.
</details>

> **Atenção ao dia da semana.** 9 de janeiro de 2027 foi sábado. 9 de janeiro de 2026 foi **sexta**. "O mesmo dia do ano anterior" quase nunca cai no mesmo dia da semana. Para comparar sábados com sábados, não use `SAMEPERIODLASTYEAR`: filtre `dia_semana` e separe por `temporada`.

> **Para filtrar só alguns meses,** use a coluna `ano_mes` do mesmo jeito: em **Filtros nesta página**, no Power BI, ou em **Filtros** (*Filters*), no Tableau. Marque os meses que interessam.

➡️ **Volte ao caso:** faça a **Missão 3**.

## Etapa 4: dividir para comparar

Fevereiro teve menos lavagens que janeiro. O movimento caiu? Fevereiro também tem menos dias. Para comparar, divida pelos dias em que a lavanderia abriu.

**No Power BI:**

```dax
Lavagens por dia aberto = DIVIDE([Total de lavagens], DISTINCTCOUNT(lavagens[data_lavagem]))
```

**No Tableau**, com o mesmo nome, `Lavagens por dia aberto`:

```text
SUM([Quantidade]) / COUNTD([Data Lavagem])
```

`DISTINCTCOUNT` e `COUNTD` contam valores **diferentes**. São cinco linhas por dia, uma por máquina, mas o dia conta uma vez só.

> **O resultado apareceu sem casas decimais?** Em uma divisão, elas importam: 2,6 e 3,4 viram "3" e "3". No Power BI, escreva o número de casas em **Ferramentas de medida** (*Measure tools*). No Tableau, clique no campo com o botão direito, no painel **Dados**, e escolha **Propriedades padrão > Formato de número > Número (personalizado)** (*Default Properties > Number Format > Number (Custom)*). Use duas casas.

**Treino 4.** De janeiro para fevereiro de 2027, quanto caiu o total de lavagens, em porcentagem? E as lavagens por dia aberto?

<details>
<summary>Ver resposta</summary>

O total caiu 9%, de 1.897 para 1.720. Por dia aberto, a queda foi de só 3%, de 63,2 para 61,4. Quase toda a "queda" era o mês mais curto.
</details>

A mesma ideia vale para qualquer divisão. As duas partes podem até vir de **tabelas diferentes**: se as duas estão ligadas ao calendário, a ferramenta calcula cada uma no mesmo mês e depois divide.

➡️ **Volte ao caso:** faça as **Missões 4 e 5**.

## Etapa 5: foi o evento ou foi o dia?

Aos sábados, de maio a outubro, a cidade tem feira de produtores. Será que a feira traz gente para a lavanderia?

Primeiro, filtre `temporada` e deixe só `2025_26`. Depois, mostre `Lavagens por dia aberto` por `evento`. Os dias de feira têm 56,1 lavagens, contra 45,7 nos dias sem evento. Parece que sim.

Mas a feira é sempre no **sábado**, e sábado já é um dia cheio. Para saber se foi a feira, compare **sábado com sábado**:

1. Filtre `dia_semana` e deixe só `6 sáb`.
2. Separe de novo por `evento`.

![Dois gráficos: entre todos os dias, a feira parece trazer movimento; entre os sábados, não](imagens-aula/feira.png)

Entre os sábados, os de feira têm 56,1, e os sem evento, 59,4. **O efeito desapareceu.** Era o sábado, não a feira.

> **Quando algo acontece sempre no mesmo dia, há dois suspeitos: o evento e o dia.** Para separar os dois, procure o dia **sem** o evento, ou o evento **em outro dia**.

### Quantos dias foram?

Antes de confiar em uma comparação, veja quantos dias há em cada grupo. Conte as linhas do calendário:

- **No Power BI:** `Dias = COUNTROWS(calendario)`
- **No Tableau:** `COUNT([Data])`

Como o calendário tem todos os dias, essa conta funciona até para os dias em que **nada** aconteceu. Uma média por dia feita com ela inclui os zeros. Só não se esqueça de tirar os dias em que a lavanderia fechou.

> **No Tableau, um filtro pode esconder os zeros.** Filtros nas colunas do **calendário** não causam problema. Mas, se você filtrar uma coluna de `lavagens` ou de `meias`, os dias sem nenhuma linha daquele tipo **desaparecem**, e a contagem de dias sai errada. Em vez do filtro, ponha a condição **dentro da conta**, com `IF`, como na Etapa 2.

### Ver dia por dia

Para uma lista com as datas, ponha `data` nas linhas, ao lado de `evento` e `atendente`.

- **No Power BI:** use o visual **Tabela** (*Table*). Se vierem ano, trimestre e mês, clique na setinha do campo e escolha `data`.
- **No Tableau:** a data vira `ANO(Data)`. Na setinha dela, escolha **Data exata** (*Exact Date*) e, depois, **Discreto** (*Discrete*).

**Treino 5.** Na temporada `2025_26`, quantos sábados tiveram feira? E quantos ficaram sem evento?

<details>
<summary>Ver resposta</summary>

26 com feira e 25 sem evento. São dois grupos de bom tamanho.
</details>

### Relembre: o mapa de calor

Você vai precisar dele na próxima missão.

- **No Power BI:** use o visual **Matriz** (*Matrix*), com uma coluna em **Linhas** (*Rows*), outra em **Colunas** (*Columns*) e a medida em **Valores** (*Values*). Na setinha da medida, escolha **Formatação condicional > Cor da tela de fundo** (*Conditional formatting > Background color*). Troque as cores: branco no **Mínimo** e azul médio no **Máximo**. As que vêm prontas são claras demais.
- **No Tableau:** ponha uma coluna em **Colunas** (*Columns*) e outra em **Linhas** (*Rows*). Arraste a conta até **Cor** (*Color*) e de novo até **Rótulo** (*Label*). Depois, troque **Automático** (*Automatic*) por **Quadrado** (*Square*).

> **Dois mapas, duas escalas.** Em cada mapa, o maior número fica com a cor mais forte, mesmo que seja pequeno. Para comparar um mapa com outro, olhe os **números**, e não só a cor.

➡️ **Volte ao caso:** faça as **Missões 6, 7 e 8**.

> **Confira sempre quais filtros estão ligados.** É comum esquecer um da missão anterior.

## O que você aprendeu, nas duas ferramentas

| Ideia | No Power BI | No Tableau |
|---|---|---|
| Unir duas tabelas fato | Ligar as duas ao calendário | Ligar as duas ao calendário |
| Conta com condição | `CALCULATE(conta, condição)` | `SUM(IF condição THEN valor END)` |
| Ano anterior | `SAMEPERIODLASTYEAR` | Uma conta para cada temporada |
| Contar valores diferentes | `DISTINCTCOUNT` | `COUNTD` |
| Contar dias, com os zeros | `COUNTROWS(calendario)` | `COUNT([Data])` |

## Antes de abrir o gabarito

- as duas tabelas estão ligadas ao calendário, e não uma à outra;
- você comparou inverno com inverno;
- você separou o que é movimento maior do que é sumiço maior;
- você escreveu a sua estimativa **antes** de abrir o programa.

Tudo certo? Escreva a sua conclusão no modelo do [guia](README.md) e abra o gabarito comentado.
