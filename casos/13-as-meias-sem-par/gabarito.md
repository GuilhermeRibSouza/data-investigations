# Gabarito do Caso 13

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os gráficos foram feitos à parte, para você comparar a forma e os números. Se o seu número não bater, confira primeiro os filtros e depois os relacionamentos.

## As contas

| Conta | No Power BI | No Tableau |
|---|---|---|
| Lavagens | `SUM(lavagens[quantidade])` | `SUM([Quantidade])` |
| Meias que sumiram | `COUNTROWS(meias)` | `COUNT([Meia])` |
| Meias no ano anterior | `CALCULATE([Meias que sumiram], SAMEPERIODLASTYEAR(calendario[data]))` | `COUNT(IF [Temporada] = "2025_26" THEN [Meia] END)` |
| Meias por 100 lavagens | `100 * DIVIDE([Meias que sumiram], [Total de lavagens])` | `100 * COUNT([Meia]) / SUM([Quantidade])` |
| Meias coloridas | `CALCULATE([Meias que sumiram], meias[tipo] = "colorida")` | `COUNT(IF [Tipo] = "colorida" THEN [Meia] END)` |
| Dias | `COUNTROWS(calendario)` | `COUNT([Data])` |

No Tableau, use a conta `Meias coloridas`, e não um filtro em `tipo`. O filtro esconde os dias em que nenhuma meia colorida sumiu, e são eles que resolvem as Missões 7 e 8.

## Missão 1: um calendário para duas tabelas

São **27.148 lavagens** e **598 meias** que sumiram, em 18 meses.

Se a sua conta de lavagens deu 2.338, você contou as linhas. Cada linha é uma máquina em um dia, então é preciso **somar** a coluna `quantidade`.

## Missão 2: a conta de Gus

![Colunas das meias que sumiram por mês: há um pico em cada inverno, e o segundo é mais alto](imagens/missao-2.png)

Gus somou certo: 50 meias em setembro e outubro, 138 em janeiro e fevereiro. É 2,8 vezes o número do outono.

Mas o gráfico inteiro mostra **dois** morros. No inverno anterior, sem Caleb, também subiu: de 39 para 82. No frio, as pessoas usam mais meias, e mais meias ficam para trás. Rosa avisou.

Gus comparou o inverno com o outono e deu a culpa do inverno a Caleb.

## Missão 3: inverno com inverno

| Janeiro e fevereiro | Meias que sumiram |
|---|---|
| 2026 | 82 |
| 2027 | 138 |
| **Variação** | **+68%** |

O aumento é bem menor do que "quase o triplo". Mas não é zero: ainda são 56 meias a mais. **Gus errou a comparação, e mesmo assim há algo acontecendo.**

## Missão 4: havia mais roupa para lavar?

| Janeiro e fevereiro | Meias | Lavagens | Meias por 100 lavagens |
|---|---|---|---|
| 2026 | 82 | 2.911 | 2,82 |
| 2027 | 138 | 3.617 | 3,82 |
| **Variação** | **+68%** | **+24%** | **+35%** |

A máquina nova trouxe 24% mais lavagens, e isso explica uma parte. Descontado o movimento, o sumiço ainda cresceu 35%. **Diminuiu, mas não desapareceu.**

Repare no caminho: "quase o triplo" virou 68%, que virou 35%. Cada comparação mais justa tirou um pedaço do exagero. O que sobra é o que precisa de explicação.

## Missão 5: quando começou?

![Meias por 100 lavagens, mês a mês, nas duas temporadas: juntas em setembro e outubro, separadas a partir de novembro](imagens/missao-5.png)

| Mês | 2025_26 | 2026_27 | Diferença |
|---|---|---|---|
| Setembro | 1,23 | 1,43 | +0,20 |
| Outubro | 1,67 | 1,51 | −0,16 |
| Novembro | 1,81 | 2,81 | +1,00 |
| Dezembro | 2,76 | 3,39 | +0,63 |
| Janeiro | 2,84 | 3,69 | +0,85 |
| Fevereiro | 2,79 | 3,95 | +1,16 |

Em setembro e outubro, as duas temporadas andam juntas. De **novembro** em diante, a segunda fica sempre acima.

Caleb chegou em **janeiro**. Em novembro e dezembro, quem estava no balcão de segunda a quinta era Dennis. O problema é dois meses mais velho que o suspeito.

## Missão 6: que dia e que meia?

![Dois mapas de calor, de novembro a fevereiro: na temporada 2025_26, nenhum quadrado se destaca; na 2026_27, só o das meias coloridas às quintas](imagens/missao-6.png)

De novembro de 2026 a fevereiro de 2027, sumiram **84 meias coloridas às quintas-feiras**. Nos mesmos meses da temporada anterior, tinham sido 5.

- **Coloridas nos outros dias:** 74, contra 64 antes, com mais lavagens. Normal.
- **Neutras, em qualquer dia:** 91, contra 78. Normal também.

Quem se esquece de assinar o caderno não escolhe o dia nem a cor. Alguém está **escolhendo** meias bonitas, uma vez por semana.

## Missão 7: o que há nesse dia?

As quintas, de novembro de 2026 a fevereiro de 2027:

| Quinta-feira | Dias | Meias coloridas |
|---|---|---|
| Com oficina na biblioteca | 12 | 82 |
| Sem oficina, com a lavanderia aberta | 4 | 2 |

As quatro quintas sem oficina foram as de 24 e 31 de dezembro (recesso escolar), 21 de janeiro (nevasca) e 11 de fevereiro. Na quinta que falta, 26 de novembro, a lavanderia nem abriu.

![Colunas das meias coloridas em cada quinta, mais a sexta 12 de fevereiro: só há sumiço grande nos dias de oficina](imagens/missao-7.png)

Dois momentos decidem o caso:

- **21 de janeiro.** A nevasca fechou a biblioteca. A lavanderia abriu, e Caleb foi trabalhar. Sumiram **0** meias coloridas.
- **11 e 12 de fevereiro.** Naquela semana, a oficina foi na sexta. Na quinta, sumiram 0. Na sexta, **8**.

**Caleb estava lá em todas?** Não. Nas 13 vezes em que houve oficina, o balcão era de Dennis em 6, de Caleb em 6 e de Rosa em 1, na sexta que mudou tudo. Quem muda é o atendente. O que não muda é a oficina.

## Missão 8: quantas foram?

| Passo | Conta | Resultado |
|---|---|---|
| Dias abertos sem oficina, de novembro a fevereiro | 104 dias, 68 meias coloridas | 0,65 por dia |
| O normal para 13 dias | 13 × 0,65 | 8,5 |
| O que sumiu nos dias de oficina | | 90 |
| **Além do normal** | 90 − 8,5 | **81,5** |

O programa do teatro lista **81 fantoches**, um por meia. Sua estimativa deve ter ficado bem perto. Não precisa ser igual: uma ou outra meia some por esquecimento também nos dias de oficina.

E o programa agradece a quem as levou: **Opal Jensen**, a cliente das cortinas, voluntária da biblioteca. Ela leu o cartaz da cesta, *"Sem par? Leve para casa!"*, e entendeu que meia sem par era **doação**. Gus queria dizer: "A sua está sem par? Procure aqui e leve."

## Conclusão modelo

> **Para onde foram as meias:** para a oficina de fantoches da biblioteca. Opal levou cerca de 80, sempre coloridas, achando que eram doação.
>
> **A comparação de Gus:** ele comparou o inverno com o outono. As meias somem mais no frio todos os anos, com ou sem Caleb.
>
> **A que eu usei no lugar:** janeiro e fevereiro de 2027 contra os mesmos meses de 2026, a cada 100 lavagens: de 2,82 para 3,82.
>
> **O que eu diria a Gus sobre Caleb:** o aumento começou em novembro, e ele chegou em janeiro. Na quinta em que ele trabalhou e a biblioteca fechou, não sumiu nenhuma colorida.
>
> **Os dias que mais me convenceram:** 21 de janeiro, sem oficina e sem sumiço, e a semana em que a oficina foi para a sexta e o sumiço foi junto.
>
> **O que os dados não mostram:** ninguém anotou quem pegou cada meia. Os dados apontam para a oficina. O nome só aparece no programa.
>
> **Confiança:** alta de que Caleb não tem culpa e de que a oficina está ligada ao sumiço. Alta para Opal, depois do programa.
>
> **O que a lavanderia deveria fazer:** manter Caleb e trocar o cartaz.

## Epílogo

No sábado, a biblioteca lotou. Gus foi, de braços cruzados, e sentou-se na primeira fila.

Quando as lagartas entraram em cena, um senhor se levantou: "Aquela é minha!" Depois, uma moça reconheceu a sua no nariz de um sapo. Na metade da peça, meia plateia já procurava as próprias meias no palco, às gargalhadas.

Opal ficou da cor das raposas. Quis devolver tudo, meia por meia. Ninguém aceitou. A moça do sapo pediu só que ele ganhasse um nome, e as crianças o batizaram de Gus.

Na segunda, havia dois cartazes novos na Bolha Azul. O da cesta de sempre: *"Perdeu uma meia? Procure aqui."* E o de uma cesta ao lado, pintado por Caleb: *"Sem par e sem saudade? Doe para o teatro."*

A segunda enche mais rápido. E Caleb, que só usa chinelo, foi o primeiro a doar: um pé de meia listrada, novinho, que a avó tinha lhe dado no Natal.

## O que levar deste caso

- **Compare períodos iguais.** Inverno com inverno, sábado com sábado, mês inteiro com mês inteiro.
- **"Depois de" não é "por causa de".** Caleb chegou, e o número subiu. Também chegou o frio.
- **Desconte o que cresceu junto.** Mais lavagens trazem mais meias.
- **Uma comparação errada pode esconder um problema de verdade.** Gus acusou a pessoa errada, mas as meias sumiam mesmo.
- **Procure o dia sem o evento e o evento em outro dia.** É o que separa coincidência de causa.
- **O calendário mostra o que não aconteceu.** Sem ele, a quinta da nevasca nem apareceria na tabela.
