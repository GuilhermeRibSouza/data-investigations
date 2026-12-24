# Gabarito do Caso 11

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os gráficos abaixo foram feitos à parte, para você comparar a forma e os números. No Power BI e no Tableau, as cores e as letras serão diferentes, e isso não é erro. Se o seu número não bater, confira primeiro os filtros.

## Missão 1: o tamanho do problema

| Pergunta | Conta | Resultado |
|---|---|---|
| Quantos saíram? | Contagem de `picole` | 1.572 |
| Quantos não foram pagos? | A mesma, com `pago` = `não` | **129** |
| Quanto dinheiro? | Soma de `valor`, com `pago` = `não` | **R$ 516** |

São 8% dos picolés. Não é uma fortuna, mas é bem mais que um esquecimento de vez em quando.

## Missão 2: quando começou?

**Gráfico:** linhas. `semana` no eixo horizontal, contagem no vertical, filtro `pago` = `não`.

![Gráfico de linha: até 2 de novembro, no máximo cinco picolés não pagos por semana; de 9 de novembro em diante, de 13 a 30](imagens/missao-2.png)

Nas cinco primeiras semanas, houve no máximo 5 por semana. Na de **9 de novembro**, foram 25, e o número não voltou mais ao normal. Um problema que começa de repente costuma ter uma causa que também começou de repente.

Entre os depoimentos, só Beto fala de algo que mudou: os cartazes na parede da piscina. Ele não diz a data, então, por enquanto, é só uma ideia a conferir.

> **Olhe com cuidado:** a semana de 12 de outubro não tem ponto no gráfico, porque nela **ninguém** deixou de pagar. A linha passa direto por cima dela, como se houvesse alguma coisa ali.

A queda na semana de 30 de novembro também é uma pista. Ela volta na Missão 7.

## Missão 3: qual sabor?

**Gráfico:** barras por `sabor`, uma vez sem filtro e outra com `pago` = `não`.

![Dois gráficos de barras: coco lidera no total, mas uva domina entre os não pagos](imagens/missao-3.png)

No total, o preferido é **coco**, com 441. Entre os não pagos, **111 dos 129 são de uva**. Quem não paga por amizade ou por esquecimento pega qualquer sabor. Alguém está escolhendo uva por um motivo.

## Missão 4: que dia engana?

**Gráfico:** colunas empilhadas. `dia` no eixo, contagem na altura, `pago` na cor.

![Colunas empilhadas: sábado é a mais alta, mas os não pagos estão nas terças e quintas](imagens/missao-4.png)

| Dia | Total | Não pagos |
|---|---|---|
| seg | 185 | 5 |
| ter | 221 | 53 |
| qua | 166 | 1 |
| qui | 224 | 62 |
| sex | 171 | 2 |
| sáb | 605 | 6 |

**A armadilha:** o sábado tem a coluna mais alta, com 605 picolés. Quem olha só para a altura acha que o problema está ali. Mas só 6 não foram pagos. O problema está na cor: **terça e quinta** somam 115 dos 129.

São os dias de Nina. Até aqui, Rui parece ter razão.

## Missão 5: a que horas?

**Gráfico:** mapa de calor. `hora` nas linhas, `dia` nas colunas, contagem na cor, filtro `pago` = `não`.

![Mapa de calor: só dois quadrados escuros, terça e quinta às 15h](imagens/missao-5.png)

Só dois quadrados se destacam: **terça às 15h** (50) e **quinta às 15h** (61). Nas outras oito horas desses mesmos dias, com Nina no mesmo lugar, quase nada some.

O gráfico por `atividade` diz o que há às 15h: **111 dos 129** saíram na hora da **hidroginástica**.

## Missão 6: foi Nina?

**Painel:** barras por `monitor`, com `pago` = `não`, e um filtro clicável de `atividade`.

![Dois gráficos de barras: com todas as atividades, Nina tem 103; sem a hidroginástica, tem 3](imagens/missao-6.png)

| Quem cuidava da piscina | Não pagos, com tudo | Não pagos, sem a hidroginástica | Picolés no total, sem a hidroginástica |
|---|---|---|---|
| Nina | 103 | 3 | 298 |
| Otto | 20 | 9 | 538 |
| Sofia | 6 | 6 | 605 |

1. **A conta de Rui está certa:** 103 dos 129 saíram em turnos de Nina.
2. **A conclusão dele está errada.** Sem a hidroginástica, sobram só 3. É menos que Otto e Sofia, que também têm mais picolés passando por seus turnos. Nina não é diferente de ninguém.

## Missão 7: os dois dias que decidem

**Gráfico:** colunas por `data`, pintadas por `monitor`, com `pago` = `não`, só terças e quintas a partir de 9 de novembro.

![Colunas por data: em 26 de novembro, com Otto, houve 12; em 1º de dezembro, com Nina e sem aula, houve 1](imagens/missao-7.png)

| Dia | Nina estava? | Houve hidroginástica? | Não pagos |
|---|---|---|---|
| 26 de novembro | Não, era Otto | Sim | **12** |
| 1º de dezembro | Sim | Não | **1** |

Sem Nina, os picolés somem do mesmo jeito. Sem a turma, param de sumir, mesmo com Nina lá. **É a turma, e não a monitora.**

Essa é a melhor prova do caso. Quando duas coisas acontecem sempre juntas, os dias em que elas se separam valem mais que todos os outros.

E está explicada a queda da Missão 2: a semana de 30 de novembro teve uma aula só.

## Missão 8: por quê?

O mural fecha a história. O terceiro cartaz é da colônia de férias e diz: **"picolé de uva incluído na aula!"**. Beto o pendurou em 9 de novembro.

| O que os gráficos mostram | O que o cartaz explica |
|---|---|
| Começou na semana de 9 de novembro | Foi o dia em que ele foi pendurado |
| Quase só uva | É o sabor que ele promete |
| Só na hora da hidroginástica | Ele fala em "aula" |
| Eles registram no tablet, mas não pagam | Quem acha que está incluído não esconde nada |

**O que é suposição:** nenhum dado diz que a turma leu o cartaz. Também há outras aulas na piscina, e nelas o problema não apareceu. Talvez as crianças da natação já conheçam o cartaz antigo e saibam que ele não vale mais. Só perguntando para a turma dá para ter certeza.

## Conclusão modelo

> **O que provavelmente aconteceu:** a turma de hidroginástica acredita que o picolé de uva está incluído na aula, por causa de um cartaz antigo pendurado em 9 de novembro.
>
> **O gráfico que mais me convenceu:** o das terças e quintas. Sem Nina e com aula, 12 picolés. Com Nina e sem aula, 1.
>
> **O gráfico que quase me enganou:** o de barras por monitor, porque Nina e a turma estão no clube nos mesmos dias. O dos dias também: sábado tem a maior coluna, mas quase tudo foi pago.
>
> **O que eu diria a Rui:** 103 dos 129 picolés saíram nos turnos de Nina, mas 100 deles foram na hora da hidroginástica. Fora dela, sobram 3, menos que nos turnos dos outros.
>
> **O que os dados não mostram:** quem pegou cada picolé e se a turma leu mesmo o cartaz.
>
> **Confiança:** alta de que é a turma, e não Nina. Média para o motivo, até alguém perguntar.
>
> **O que o clube deveria fazer amanhã:** conversar com a turma, sem acusar ninguém, e tirar o cartaz.

## Epílogo

Na terça-feira, às 15h45, Rui esperou ao lado do freezer. A turma saiu da piscina cantando. Dona Lourdes, de 78 anos, registrou o picolé dela no tablet, com todo o cuidado, e ofereceu um a ele.

"Pegue, meu filho, está incluído na aula!", disse, apontando para o cartaz. "Foi a melhor ideia que o clube já teve."

Rui olhou para o cartaz, olhou para a touca florida de Dona Lourdes e não teve coragem de dizer nada. Foi procurar Nina e pediu desculpas.

Quando souberam, os alunos quiseram pagar tudo, e a turma inteira fez fila. O clube aceitou, com uma condição: que o cartaz ficasse. Agora ele tem uma linha a mais, escrita à mão por Beto: *"Só na hidroginástica, e só às quintas."*

Às terças, eles pagam. Quase sempre.

## O que levar deste caso

- **Cada pergunta tem o seu gráfico.** Linhas para "quando", barras para "qual", mapa de calor para "em que combinação".
- **A maior barra nem sempre é a resposta.** Sábado tinha mais picolés, mas não mais problemas.
- **Um gráfico certo pode levar a uma conclusão errada.** O de Rui não tinha erro nenhum. Faltava perguntar o que mais acontecia naqueles dias.
- **Procure os dias em que as coisas se separam.** Dois dias bastaram para inocentar Nina.
- **Confira os filtros.** Quase todo número estranho em um painel vem de um filtro esquecido.
