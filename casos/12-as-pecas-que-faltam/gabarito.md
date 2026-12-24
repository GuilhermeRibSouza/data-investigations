# Gabarito do Caso 12

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os gráficos foram feitos à parte, para você comparar a forma e os números. Se o seu número não bater, confira primeiro os filtros e depois os relacionamentos.

## Missão 1: ligue as tabelas

| De `emprestimos` | Para | Leia assim |
|---|---|---|
| `jogo` | `jogos`, em `codigo_jogo` | Um jogo aparece em muitos empréstimos |
| `mesa` | `mesas`, em `codigo_mesa` | Uma mesa recebe muitos empréstimos |
| `atendente` | `atendentes`, em `codigo_atendente` | Um atendente faz muitos empréstimos |

São **1.210 empréstimos** e **98 peças** que faltaram.

As contas usadas daqui em diante:

| Conta | No Power BI | No Tableau |
|---|---|---|
| Empréstimos | `COUNTROWS(emprestimos)` | `COUNT([Emprestimo])` |
| Peças que faltaram | `SUM(emprestimos[pecas_faltando])` | `SUM([Pecas Faltando])` |
| Peças por 100 | `100 * DIVIDE(SUM(emprestimos[pecas_faltando]), [Empréstimos])` | `100 * SUM([Pecas Faltando]) / COUNT([Emprestimo])` |

> **"Por 100" não é porcentagem.** Um empréstimo pode perder duas ou três peças, então o número pode até passar de 100.

## Missão 2: refaça a conta de Dalva

![Dois gráficos de barras: Theo lidera em peças que faltaram e também em empréstimos](imagens/missao-2.png)

A soma está **certa**: Theo tem 44 das 98 peças, e a segunda, Marisa, tem 25. Só que ele também fez 551 dos 1.210 empréstimos. Quem abre mais caixas encontra mais caixas incompletas.

## Missão 3: uma conta mais justa

| Atendente | Peças | Empréstimos | Peças por 100 |
|---|---|---|---|
| Lúcia | 13 | 150 | 8,7 |
| Marisa | 25 | 295 | 8,5 |
| Theo | 44 | 551 | 8,0 |
| Igor | 16 | 214 | 7,5 |
| **Todos** | **98** | **1.210** | **8,1** |

![Gráfico de barras: as peças por 100 empréstimos são parecidas para os quatro atendentes](imagens/missao-3.png)

Os quatro ficaram entre 7,5 e 8,7. A diferença é pequena demais para acusar alguém. **Theo está até um pouco abaixo da média do café.** E Lúcia, que tem o menor total, tem a maior proporção, também por acaso.

Repare no que aconteceu: a pergunta "quem?" deixou de separar as pessoas. Quando uma pista não separa nada, é hora de trocar de pergunta.

## Missão 4: quais jogos?

![Dois gráficos de barras: quatro jogos concentram as perdas, e todos têm peças pequenas](imagens/missao-4.png)

| Tamanho | Peças | Empréstimos | Peças por 100 |
|---|---|---|---|
| pequenas | 94 | 468 | 20,1 |
| grandes | 3 | 314 | 1,0 |
| médias | 1 | 428 | 0,2 |

Castelos de Bolso, Corrida dos Dados, Fazenda em Miniatura e Ilhas e Navios têm mais perdas. Os quatro têm **peças pequenas**. Nos outros oito jogos, quase nada some.

Parece resolvido: "peça pequena se perde". Mas falta explicar por que Igor, que varre o salão inteiro, quase nunca acha uma.

## Missão 5: em que lugar?

![Gráfico de barras: a mesa do sofá tem 38,7 peças por 100 empréstimos, e as outras, no máximo 1,5](imagens/missao-5.png)

| Posição | Peças | Empréstimos | Peças por 100 |
|---|---|---|---|
| sofá | 92 | 238 | 38,7 |
| fundo | 3 | 201 | 1,5 |
| janela | 2 | 268 | 0,7 |
| centro | 1 | 218 | 0,5 |
| balcão | 0 | 132 | 0,0 |
| corredor | 0 | 153 | 0,0 |

A **mesa do sofá** tem 92 das 98 peças. E não é por ser a mais usada: a da janela teve mais empréstimos e perdeu só 2.

## Missão 6: as duas pistas juntas

![Mapa de calor: só um quadrado escuro, o das peças pequenas na mesa do sofá](imagens/missao-6.png)

Um quadrado só: **peças pequenas na mesa do sofá**, com 96,8 peças por 100 empréstimos.

- **Peças pequenas nas outras cinco mesas:** 2 peças em 373 empréstimos. Então, não é só o tamanho.
- **Peças médias e grandes na mesa do sofá:** 0 em 143. Então, não é só o lugar.

É a **combinação**. Alguma coisa naquele canto gosta de peças pequenas. Compare com o mapa do Treino 4, em que uma coluna inteira era mais escura.

## Missão 7: e quando ele não estava?

Quem fica no sofá e passou um tempo fora? **Bispo**, o gato. Dalva contou que ele ficou em casa de 15 a 28 de fevereiro.

| Peças pequenas na mesa do sofá | Empréstimos | Peças que faltaram |
|---|---|---|
| Com Bispo no café | 76 | 92 |
| Sem Bispo, de 15 a 28 de fevereiro | 19 | **0** |

![Gráfico de colunas por semana: as peças somem todas as semanas, menos nas duas em que Bispo ficou em casa](imagens/missao-7.png)

Foram 19 oportunidades sem ele, e nenhuma peça faltou. Aliás, nesses 14 dias não faltou peça em mesa **nenhuma**. No resto do tempo, a mesma mesa e os mesmos jogos perderam, em média, mais de uma peça por empréstimo.

> **Confira os empréstimos, e não só as peças.** Se ninguém tivesse usado a mesa naqueles dias, o zero não provaria nada.

## Missão 8: o conselho e o envelope

O conselho: **arraste o sofá da Mesa 4.** Se tudo o que faltou ali estiver escondido no mesmo lugar, devem aparecer até 92 peças.

| Jogo | Faltaram na mesa do sofá | Dalva encontrou |
|---|---|---|
| Castelos de Bolso | 33 | 31 |
| Corrida dos Dados | 27 | 26 |
| Fazenda em Miniatura | 23 | 22 |
| Ilhas e Navios | 9 | 8 |
| **Total** | **92** | **87** |

Os jogos são os mesmos, e as quantidades quase batem. As 5 que não apareceram podem ter sido perdidas do jeito comum, por gente, ou estar em outro esconderijo. Os dados não dizem.

O envelope é uma evidência **independente**: Dalva contou as peças no chão, e não na tabela. Quando duas fontes diferentes contam a mesma história, a confiança aumenta.

## Conclusão modelo

> **Para onde vão as peças:** para baixo do sofá da Mesa 4. Bispo, o gato, provavelmente as derruba e leva para o ninho dele.
>
> **As duas pistas que, juntas, resolveram o caso:** o tamanho das peças e a posição da mesa. Sozinha, nenhuma explicava tudo.
>
> **O que eu diria a Dalva sobre Theo:** ele tem o maior total porque faz 46% dos empréstimos. São 8,0 peças a cada 100, contra 8,1 no café todo.
>
> **Por que a conta dela enganava:** comparava totais de pessoas que trabalham quantidades muito diferentes.
>
> **O que os dados não mostram:** ninguém registrou o gato com uma peça na boca. O pelo no ninho e as duas semanas sem perdas apontam para ele, mas ninguém viu.
>
> **Confiança:** alta de que Theo não tem culpa e de que o problema é a mesa do sofá. Alta também para Bispo, depois do envelope. Antes dele, média.
>
> **O que o café deveria fazer:** devolver os jogos a Theo, pedir desculpas e oferecer só jogos de peças médias ou grandes na mesa do sofá.

## Epílogo

Na quarta-feira, Theo encontrou sobre o balcão uma caixa de sapatos com 87 peças, todas lavadas, e um bilhete: *"Fiz a conta errada. Os jogos são seus. Dalva."*

Ele passou a tarde devolvendo cada peão à sua caixa, com Bispo sentado ao lado, atento, fingindo que não era com ele.

O café tentou de tudo: fechou a fresta do sofá, comprou bolinhas, comprou um rato de corda. Bispo ignorou o rato e dormiu dentro da caixa da bolinha.

No fim, Marisa teve a ideia. Hoje, quem senta à Mesa 4 encontra um cartaz: *"Nesta mesa, joga-se contra o gato. Se ele levar uma peça, o café é por conta da casa."*

A fila para a mesa do sofá dobra a esquina. E Lúcia jura que os clientes empurram as peças para ele.

## O que levar deste caso

- **Total não é proporção.** Quem trabalha mais aparece mais, nas coisas boas e nas ruins.
- **Uma pista que não separa ninguém também ajuda.** Ela diz que está na hora de trocar de pergunta.
- **Procure a combinação.** Nem o tamanho nem a mesa explicavam tudo. Juntos, sim.
- **Zero só prova alguma coisa quando houve oportunidade.** Confira sempre de quantos.
- **Ligue as tabelas antes de confiar no gráfico.** Barras todas iguais são sinal de um relacionamento que falta.
- **Faça a previsão antes de abrir o envelope.** Acertar antes vale mais do que explicar depois.
