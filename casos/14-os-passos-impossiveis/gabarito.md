# Gabarito do Caso 14

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os gráficos foram feitos à parte, para você comparar a forma e os números. Se o seu número não bater, confira primeiro a limpeza, depois os filtros.

## Missão 1: arrume a casa

| Passo | Linhas |
|---|---|
| Aplicativo antigo | 1.675 |
| Aplicativo novo | 1.559 |
| Os dois juntos | 3.234 |
| Sem os testes | **3.228** |

Com os códigos sem espaços e em maiúsculas, são **40 pessoas**. Sem a limpeza, `P07`, `p07` e `P07` com espaço seriam três participantes diferentes.

## Missão 2: a lista da cidade

![Barras dos cinco primeiros antes da limpeza: dona Nair em primeiro, Evaldo em segundo, e os outros bem atrás](imagens/missao-2.png)

Dona Nair tem 1.172.469 passos, e Evaldo, 1.045.204. É a lista que a cidade viu. O terceiro lugar, Ângela, tem metade disso. Os **dois** primeiros são fora do comum, mas a cidade só desconfiou de uma.

## Missão 3: a lista limpa

![Barras dos cinco primeiros depois da limpeza: Evaldo passa para o primeiro lugar](imagens/missao-3.png)

| | Envios | Caminhadas | Passos antes | Passos depois |
|---|---|---|---|---|
| Nair Lopes | 290 | 229 | 1.172.469 | 919.972 |
| Evaldo Pires | 120 | 118 | 1.045.204 | 1.040.562 |

Dos 104 envios repetidos, 61 eram de dona Nair. Ela mesma avisou: apertava "enviar" sem saber se tinha ido.

Agora **Evaldo lidera**. Parece que ele tinha razão, e é aqui que muita gente pararia. Mas a limpeza só provou que o total dela estava **inflado**, e não que ela mentiu. E ninguém ainda olhou para o novo primeiro lugar.

## Missão 4: dona Nair é um ser humano?

| | Caminhadas | Minutos por caminhada | Passos por minuto |
|---|---|---|---|
| Média de todos | 78,1 | 38,5 | 101,2 |
| Nair Lopes | **229** | 42,9 | 92,9 |
| Evaldo Pires | 118 | **77,2** | 106,2 |

A primeira coluna é por pessoa. As outras duas são médias de todas as caminhadas.

O total de dona Nair vem da **quantidade**: 4,1 caminhadas por dia. Elas têm duração comum, e o ritmo dela é até **mais lento** que o dos outros. É exatamente o que se espera de quem entrega marmitas a pé, no morro, várias vezes ao dia. Nada de impossível.

## Missão 5: e quando chove?

Cada número é a divisão dos passos por dia de chuva pelos passos por dia seco. Quem tem 0,50 anda a metade quando chove.

![Barras por pessoa: quase todos ficam bem abaixo de 1 na chuva, menos Evaldo e Regina](imagens/missao-5.png)

Dona Nair cai para 0,50. Só duas pessoas se destacam:

- **Regina, com 1,13.** Ela caminha na esteira. Está explicado.
- **Evaldo, com 0,85.** Ele não falou em esteira nenhuma.

Uma pista sozinha não condena ninguém. Se condenasse, Regina iria junto.

## Missão 6: um limite que se move

![Dois gráficos da diferença entre o ritmo mais alto e o mais baixo: com mínimo de 0 minutos, Evaldo parece normal; com 60, a diferença dele é zero](imagens/missao-6.png)

Com o mínimo em 0, Evaldo parece uma pessoa que varia **muito**, até mais que os outros. É que a conta mistura dois tipos de caminhada. Com o mínimo em 60 minutos, tudo muda:

| Pessoa | Caminhadas de 60 minutos ou mais | Ritmo mais baixo | Ritmo mais alto |
|---|---|---|---|
| Evaldo Pires | 44 | 120,0 | 120,0 |
| Nair Lopes | 8 | 99,0 | 113,9 |
| Davi Castro | 34 | 146,4 | 170,2 |
| Regina Alves | 9 | 100,4 | 115,3 |

São 44 caminhadas, todas com **120 passos por minuto exatos**. Nem 119, nem 121. Com o mínimo em 120 minutos, só sobra ele.

Repare no que **não** funcionou: procurar o ritmo mais **alto**. Davi e Bruna correm a mais de 135 passos por minuto, e são honestos. O estranho não é ser rápido, é ser **sempre igual**.

E cuidado com os números pequenos. Com o mínimo em 45, Zilda tem diferença de só 0,8, mas são 4 caminhadas. É coincidência, não é prova.

## Missão 7: do resumo ao detalhe

![Dois gráficos de dispersão, do ritmo por data: os pontos de dona Nair se espalham, e os de Evaldo formam uma linha reta em 120, com um buraco em maio](imagens/missao-7.png)

Evaldo tem dois tipos de caminhada:

| | Caminhadas | Duração | Ritmo |
|---|---|---|---|
| De manhã cedo ou no fim do dia | 74 | de 15 a 48 minutos | varia, de 89 a 105 |
| Do meio da manhã ao começo da tarde | 44 | de 130 a 179 minutos | sempre 120 |

- **As constantes começam em 14 de abril.** Nos nove primeiros dias do desafio, não há nenhuma.
- **Elas acontecem todos os dias**, com chuva ou sem, **menos em 11, 12 e 13 de maio**.
- **Nesses três dias, Evaldo não viajou nem adoeceu.** As caminhadas normais dele continuam lá.

No Power BI, com o número do dia no eixo, 14 de abril é o dia 10, e o buraco vai do 37 ao 39.

Se ele andasse mesmo assim, por que pararia só esse tipo de caminhada, só nesses três dias?

## Missão 8: a classificação justa

Sem as 44 caminhadas constantes, saem 808.680 passos:

| Lugar | Pessoa | Passos |
|---|---|---|
| 1º | **Nair Lopes** | 919.972 |
| 2º | Ângela Serra | 513.818 |
| 3º | Davi Castro | 490.148 |
| 28º | Evaldo Pires | 231.882 |

**A rede é de dona Nair**, com 79% a mais que o segundo lugar. E isso já sem as repetições dela.

A condição que descreve essas caminhadas é o comportamento, e não o nome:

- **No Power BI:** `CALCULATE([Total de passos], FILTER(registros, registros[passos] <> 120 * registros[minutos]))`
- **No Tableau:** `SUM(IF [Passos unicos] <> 120 * [Duracao] THEN [Passos unicos] END)`

Nenhum outro participante perde um passo com ela.

**E a prova lacrada?** É uma ficha de conserto. O relógio de parede do Hotel Farol entrou na oficina em 14 de abril, regulado para **120 batidas por minuto**. Saiu em 11 de maio, de manhã, e voltou no fim do dia 13. Evaldo amarrou o contador no **pêndulo**. Cada batida virou um passo.

E as caminhadas normais daqueles três dias? O regulamento deixava gravar também com o celular. O contador estava no hotel, mas o celular continuava no bolso dele.

A data de entrada, o número de batidas e os três dias de ausência estavam nos dados antes de você abrir a ficha.

## Conclusão modelo

> **Quem merece a rede:** dona Nair, com 919.972 passos.
>
> **De onde vêm os passos dela:** de 229 caminhadas curtas, em um ritmo tranquilo, que diminuem na chuva. É o trabalho dela.
>
> **O que a limpeza mudou, e por que quase me enganou:** tirou 61 envios repetidos e pôs Evaldo em primeiro. Parecia dar razão a ele.
>
> **O que não é humano nos passos do outro:** 44 caminhadas de mais de duas horas com exatamente 120 passos por minuto.
>
> **Os dias que confirmaram a suspeita:** 11, 12 e 13 de maio, quando só essas caminhadas pararam.
>
> **O que os dados não mostram:** ninguém viu o contador no pêndulo, e os dados não dizem o que Evaldo pretendia. Só a ficha explica o como.
>
> **Confiança:** alta de que os passos de dona Nair são dela e de que os constantes não são de uma pessoa. Alta para o relógio, depois da ficha.
>
> **O que o próximo desafio deveria mudar:** recusar envios repetidos, usar uma lista de códigos em vez de digitação e olhar caminhadas com ritmo constante.

## Epílogo

Evaldo leu a própria ficha em voz alta, até a parte do aparelhinho. Depois, ficou um tempo ouvindo os relógios da oficina.

"Começou de brincadeira", disse. "Eu queria ver se contava. Contou. Aí eu já estava em segundo."

No sábado, foi ele quem pendurou a rede na varanda de dona Nair, e pediu desculpas na frente da rua inteira. Como castigo, propôs consertar de graça o relógio da igreja, parado havia nove anos. Ela aceitou o pedido, mas achou o castigo pequeno. "Amanhã, às seis, o senhor vem entregar marmita comigo."

Ele foi. No meio da primeira subida, sentou-se no meio-fio, sem ar. Dona Nair esperou, tomando a sua água de coco.

O relógio da igreja voltou a bater numa sexta-feira, na hora do forró. Evaldo dança mal, mas dança. Sérgio, o carteiro, jura que contou os passos dele: não há dois iguais.

## O que levar deste caso

- **Limpe antes de julgar, e na ordem certa.** Primeiro padronize, depois tire as repetições.
- **Dado inflado não é o mesmo que trapaça.** Um celular com sinal ruim não é uma mentira.
- **Um total alto pede uma pergunta, e não uma sentença.** Descubra de onde ele vem.
- **O estranho nem sempre é o maior valor.** Às vezes, é a falta de variação.
- **Olhe para quem acusa com a mesma régua.** Dona Nair só pediu isso.
- **Confira quantos casos há por trás de cada número.** Zero de diferença em uma caminhada não é nada. Em 44, é uma confissão.
