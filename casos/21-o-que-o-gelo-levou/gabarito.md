# Gabarito do Caso 21: O que o gelo levou

> Leia depois de tentar. Se você está travado numa parte só, leia só a parte dela: cada seção começa pela resposta curta.

## A resposta, em cinco linhas

1. **O dinheiro.** Em 15 de setembro de 2025 o desconto de gelo saltou de **8,9% para 19,7%**, de um dia para o outro. Isso tirou **R$ 675.282,31** dos catorze barcos em menos de dois meses. A colônia pode cobrar **R$ 624.150,04**; o resto é gelo de carga ilegal.
2. **A carga.** Entre 4 de outubro e 11 de novembro, 15 viagens trouxeram **271,4 toneladas** declaradas como "mistura" que nunca viraram mistura na fábrica. Elas reapareceram como **12.349 caixas** de sardinha, dentro de quatro lotes de setembro.
3. **A lei.** A sardinha-verdadeira está em **defeso de 1º de outubro a 28 de fevereiro** em Santa Catarina. A fábrica comprou, congelou e vendeu, durante o defeso, um peixe que não podia ser pescado, com etiqueta de lote antigo.
4. **O álibi.** O rastreador diz a verdade sobre o **aparelho**. Dorival Küster mente sobre o **barco**. O aparelho do *Novo Horizonte* está no *Guarapari*, e o do *Guarapari* está no dele. O cadastro nunca foi corrigido. Naquela noite, o barco dele estava no berço 2.
5. **A noite.** Os registros não sustentam o acidente como a delegacia o contou. O crachá de Nivaldo Brum saiu às **0h14**, no meio de uma pesagem que só acabou às 0h40. Dentro da fábrica, sem entrada registrada, estava o crachá de **Ivo Haas**, que abriu a câmara 2, imprimiu 420 etiquetas de um lote de setembro e saiu às **0h31**.

A quinta linha é a única em que o caso não se fecha sozinho. Veja [o que vai para a delegacia e o que não vai](#o-que-vai-para-a-delegacia-e-o-que-não-vai).

---

## Pergunta 1: o dinheiro

**Resposta:** o desconto de gelo dobrou em 15 de setembro de 2025, para todo mundo, no mesmo dia.

```sql
SELECT substr(chegada_local, 1, 10) AS dia,
       round(avg(gelo_declarado_kg * 100.0 / peso_bruto_kg), 1) AS gelo_pct,
       count(*) AS descargas
FROM descargas
GROUP BY dia ORDER BY dia;
```

| Período | Descargas | Gelo médio | Menor | Maior |
|---|---|---|---|---|
| 1º de agosto a 14 de setembro | 99 | **8,9%** | 7,0% | 10,3% |
| 15 de setembro a 11 de novembro | 125 | **19,7%** | 17,1% | 26,8% |

A virada é limpa: a última descarga com o desconto antigo chegou em **14 de setembro, às 19h30**, e a primeira com o novo em **15 de setembro, às 7h40**. Não há transição. Não é desgaste de equipamento, não é safra e não é clima: é uma decisão, tomada num dia.

**Por que não é a balança.** Edite Fronza diz que a balança foi aferida em 10 de setembro, cinco dias antes da virada. Mas isso é a palavra dela. O argumento que se sustenta sozinho é outro: uma balança descalibrada erraria o **peso bruto**, e não a **proporção** do gelo.

### A segunda evidência: a fábrica congelou mais do que pagou

A regra da casa pede duas fontes, e a tabela `descargas` é uma só. A segunda está na linha de produção, que pesa o peixe já sem gelo. Se o desconto fosse gelo de verdade, o peso pago e o peso que passa na linha seriam quase iguais.

Compare sem a sardinha e sem a mistura, que têm um problema próprio (pergunta 2):

| Período | Pago aos barcos | Passou pela linha | Linha ÷ pago |
|---|---|---|---|
| até 14 de setembro | 564,0 t | 560,2 t | **99%** |
| de 15 de setembro em diante | 674,7 t | 756,8 t | **112%** |

Antes, a fábrica congelava o que pagava. Depois, passou a congelar **82 toneladas que não pagou a ninguém**. O gelo que ela descontou a mais não derreteu: era peixe.

```sql
SELECT sum(toneladas) FROM producao
WHERE especie NOT IN ('mistura', 'sardinha-verdadeira')
  AND dia > '2025-09-15';        -- o peixe passa na linha no dia ou no dia seguinte
```

### Quanto cada barco deixou de receber

Use a média de cada barco antes de 15 de setembro como referência, e não um número redondo: cada barco traz mais ou menos gelo, conforme a pesca e a viagem.

```python
antes = d[d["dia"] < "2025-09-15"]
base = antes.groupby("embarcacao")["gelo_pct"].mean() / 100
# para cada descarga depois da virada:
gelo_extra = g["gelo_declarado_kg"] - g["peso_bruto_kg"] * base[emb]
perda = (gelo_extra * g["preco_kg"]).sum()
```

| Barco | Viagens | Bruto (t) | Gelo antes | Gelo depois | Gelo extra (t) | Deixou de receber |
|---|---|---|---|---|---|---|
| Rainha do Mar | 10 | 129,6 | 9,2% | 18,9% | 12,5 | R$ 104.142,48 |
| Pérola Negra | 8 | 96,4 | 8,9% | 19,7% | 10,3 | R$ 77.333,72 |
| Netuno | 9 | 84,4 | 9,0% | 19,3% | 8,9 | R$ 60.458,53 |
| Novo Horizonte | 9 | 141,5 | 8,5% | 22,2% | 19,8 | R$ 58.184,38 |
| Catarina | 8 | 94,0 | 8,5% | 18,3% | 9,2 | R$ 56.162,93 |
| São Jorge | 9 | 88,8 | 9,2% | 18,8% | 8,6 | R$ 53.478,05 |
| Guarapari | 8 | 108,8 | 9,4% | 19,0% | 10,6 | R$ 46.737,67 |
| Vitória Régia | 8 | 86,5 | 9,6% | 18,9% | 8,1 | R$ 46.193,28 |
| Andorinha do Mar | 10 | 90,2 | 8,6% | 19,0% | 9,5 | R$ 41.863,63 |
| Mar Aberto | 9 | 128,0 | 8,6% | 21,6% | 17,5 | R$ 40.567,42 |
| Boa Esperança | 9 | 114,5 | 8,8% | 22,7% | 17,2 | R$ 33.448,54 |
| Tainha de Ouro | 7 | 62,9 | 9,1% | 19,3% | 5,9 | R$ 23.127,08 |
| Dois Irmãos | 11 | 32,9 | 8,5% | 19,2% | 3,6 | R$ 17.537,59 |
| Flor de Maio | 10 | 31,2 | 8,8% | 19,5% | 3,3 | R$ 16.047,02 |
| **Total** | **125** | **1.289,8** | | | **144,9** | **R$ 675.282,31** |

**O detalhe que separa duas histórias.** Onze barcos ficaram entre 18% e 20%. Três passaram de 21%: *Novo Horizonte*, *Boa Esperança* e *Mar Aberto*. Mas não foi em todas as viagens. Os três têm viagens comuns, com 19% ou 20%, e **15 viagens pesadas de "mistura", com 22% a 27%**. Guarde essas 15: são a pergunta 2.

Quem usa uma média só para a frota inteira, 9,0%, chega a R$ 673,5 mil. O total quase não muda, mas a conta de cada barco sai errada, e é barco por barco que se cobra.

**O número que a colônia pode cobrar** é o das 110 viagens comuns: **R$ 624.150,04**. Os outros **R$ 51.132,27** são gelo descontado das 15 cargas ilegais, e disso não há o que reclamar. Dizer isso na cara do cliente faz parte do trabalho. Também faz parte não jogar fora as 12 viagens honestas dos três barcos: elas valem R$ 81.068,08.

---

## Pergunta 2: a carga

**Resposta:** 271,4 toneladas de "mistura" entraram pelo cais e viraram sardinha no papel.

Faça o balanço mais simples que existe, espécie por espécie: o que entrou pelo cais e o que virou caixa.

| Espécie | Entrou pelo cais (bruto, t) | Virou caixa (t) | Caixa ÷ bruto |
|---|---|---|---|
| Anchova | 211,2 | 192,0 | 91% |
| Cavalinha | 526,0 | 476,2 | 91% |
| Corvina | 367,4 | 331,5 | 90% |
| Pescada-olhuda | 349,5 | 316,2 | 90% |
| **Mistura** | **365,9** | **85,6** | **23%** |
| **Sardinha-verdadeira** | **557,4** | **752,1** | **135%** |

Quatro espécies dizem quanto é o normal: de cada 100 quilos brutos saem 90 ou 91 de caixa, e o resto é gelo de verdade. A mistura perde três quartos do peso no caminho. A sardinha **cria** peixe.

As duas anomalias têm o mesmo tamanho. Faltam cerca de 246 toneladas de caixa de mistura e sobram cerca de 248 de sardinha. O peixe não sumiu nem nasceu: mudou de nome.

### Quais viagens

Antes de outubro, a maior viagem de mistura foi de **3,4 toneladas**. Mistura é peixe miúdo, que se junta aos poucos. A partir de 4 de outubro, três barcos passam a trazer **16 a 21 toneladas** de uma vez:

```sql
SELECT descarga, embarcacao, chegada_local, peso_bruto_kg, conferente
FROM descargas
WHERE especie_declarada = 'mistura' AND peso_bruto_kg > 5000
ORDER BY chegada_local;
```

São **15 viagens**, cinco de cada barco, com **271,4 toneladas**. Tirando essas 15, a mistura volta ao normal: 94,5 toneladas brutas, 85,6 de caixa, 91%.

E elas não têm uma linha sequer na tabela `producao`. Peixe que não passa pela linha não pode virar caixa.

### Para onde foi

```sql
SELECT e.lote, l.data_producao, l.caixas_iniciais, sum(e.caixas) AS entraram_depois,
       min(e.data) AS primeira, max(e.data) AS ultima
FROM estoque e JOIN lotes l USING (lote)
WHERE e.caixas > 0 AND e.data > l.data_producao
GROUP BY e.lote;
```

| Lote | Nasceu em | Com quantas caixas | Entraram depois | Quando |
|---|---|---|---|---|
| SV-0923 | 23 de setembro | 387 | 4.245 | 08/10 a 12/11 |
| SV-0924 | 24 de setembro | 738 | 2.451 | 07/10 a 27/10 |
| SV-0929 | 29 de setembro | 1.300 | 2.289 | 08/10 a 04/11 |
| SV-0930 | 30 de setembro | 344 | 3.364 | 13/10 a 12/11 |
| **Total** | | | **12.349** | |

São **247,0 toneladas**. Divida pelas 271,4 que entraram: **91%**, a mesma proporção das outras quatro espécies. É a carga das 15 viagens, já sem o gelo.

Um lote nasce no dia em que o peixe é congelado. Ele não pode receber caixa depois. Em 170 lotes, só esses quatro receberam.

**A confirmação independente** é o log da impressora, que não conhece o estoque:

```sql
SELECT t.lote, sum(t.caixas) AS caixas
FROM etiquetas t JOIN lotes l USING (lote)
WHERE substr(t.data_hora_local, 1, 10) > l.data_producao
GROUP BY t.lote;
```

As mesmas **12.349 caixas**, nos mesmos quatro lotes. Nos outros 166, toda etiqueta saiu no dia da produção.

**E um sinal que se vê de longe.** Em 30 de setembro havia **16.297** caixas de sardinha. Durante o defeso a fábrica vendeu **12.353**. Em 12 de novembro restavam **16.293**. Um estoque que vende doze mil caixas e não baixa está sendo reposto.

É o que a Marlene diz com outras palavras: *"caixa de peixe não envelhece para trás"*.

### O enigma da Marlene

> "Um caminhão chegou no pátio com vinte toneladas. Saiu com vinte toneladas. E no meio do caminho nasceram três toneladas de sardinha. Ninguém pôs nada, ninguém tirou nada, e a balança está certa. Como é que pode?"

O enigma tem duas metades, e só está resolvido com as duas.

**Primeira: mudou o nome.** Nada foi acrescentado. A sardinha entrou pelo cais chamada de mistura, a R$ 1,20 o quilo, e saiu da câmara chamada de sardinha de setembro, legal e cara. O peso nunca mentiu; o papel mentiu.

**Segunda: por que três toneladas, e não vinte.** Porque três é o peixe que o papel tinha chamado de gelo. Num caminhão de vinte toneladas dessas viagens, o papel tira quase cinco de gelo e paga quinze de peixe. O gelo de verdade não chega a duas. Quando a carga vira caixa, aparecem dezoito toneladas onde só quinze foram pagas. A conta das 15 viagens, reduzida a um caminhão:

| Num caminhão de 20 t | Toneladas |
|---|---|
| Peixe pago, no papel | 15,1 |
| Peixe que virou caixa | 18,2 |
| **Sardinha que "nasceu"** | **3,1** |

São as duas fraudes numa carga só. O gelo inventa um peso que não existe, para pagar menos ao pescador; a mistura esconde um peixe caro dentro de um nome barato. A fábrica ganha dos dois lados da mesma balança.

Quanto isso rendeu: as 15 viagens foram pagas por **R$ 246.391,20**. O mesmo peixe, declarado como sardinha e com 9% de gelo, custaria **R$ 938.591,11**. São **R$ 692.199,91** de diferença só na compra.

### Quem conferiu

Catorze das 15 cargas têm Nivaldo Brum como conferente. Isso precisa estar na sua entrega, porque a delegacia vai perguntar. O registro mostra que ele abriu essas descargas. **Não mostra se ele sabia, se foi mandado ou se foi por isso que começou a anotar.** Quem esconde esse dado do cliente para proteger o morto está fazendo o que a fábrica fez.

---

## Pergunta 3: a lei

**Resposta:** defeso da sardinha-verdadeira, de 1º de outubro a 28 de fevereiro, e rastreador obrigatório em doze dos catorze barcos.

Esta parte não está nos dados. Tem que ser procurada, e tem que vir de fonte oficial.

**O defeso.** A planilha de defesos vigentes do Ministério da Pesca e Aquicultura traz, na linha 55:

> Marinho · Sardinha-verdadeira (*Sardinella brasiliensis*) · IN Nº 18, de 10 de junho de 2020 · 01/out · 28/fev · Rio de Janeiro, São Paulo, Paraná e Santa Catarina · Desembarcada · Artesanal e Industrial

O nome completo é Instrução Normativa SAP/MAPA nº 18, de 10 de junho de 2020, publicada no Diário Oficial da União em 12 de junho de 2020. Ela muda dois artigos da IN IBAMA nº 15, de 2009, e os três pontos que importam aqui estão neles:

- **A captura** é proibida de 1º de outubro a 28 de fevereiro, entre os paralelos 22°00' Sul, no Cabo de São Tomé, e 28°36' Sul, no Cabo de Santa Marta (art. 4º). Itajaí está dentro dessa faixa.
- **O desembarque** ainda é permitido até **3 de outubro** (parágrafo único do art. 4º), para o barco que já estava no mar.
- **O estoque** que existe em 3 de outubro tem que ser declarado até 9 de outubro, e a declaração "deverá acompanhar o produto até seu destino final" (art. 5º).

Cuidado com cópias antigas da IN 15: as **datas** de lá são as do defeso anterior.

**E as outras espécies?** Vale conferir, para não acusar ninguém à toa. A anchova também tem defeso no Sul, mas só de 1º de dezembro a 31 de março (INI MPA/MMA nº 2, de 2009). O da corvina, na planilha, vale só para a Lagoa dos Patos. Nenhum dos outros desembarques deste caso está em época fechada.

**Por que usar etiqueta de setembro.** Peixe pescado antes do defeso pode ficar no estoque e ser vendido, desde que declarado. Uma caixa de setembro tem explicação. Uma caixa de outubro, não.

**O documento que falta pedir.** A declaração de estoque é a prova que a fábrica escreveu contra si mesma. Em 3 de outubro havia **15.908** caixas de sardinha. Depois desse dia ela vendeu **11.964**. Deviam restar menos de quatro mil, e restam 16.293. Ou a declaração diz a verdade, e o estoque de hoje não tem explicação, ou ela já nasceu falsa. A Sílvia conta que ela existe.

Confirmação dentro dos dados:

- **Nenhuma descarga de sardinha depois de 1º de outubro.** A última chegou em 29 de setembro. E nenhuma das 15 cargas de "mistura" cabe no prazo do desembarque: a primeira atracou em 4 de outubro, às 23h50.
- **Nenhuma produção de sardinha depois de 1º de outubro.** A última foi em 30 de setembro.
- **E mesmo assim** a câmara 2 recebeu 247 toneladas dela.

**O rastreador.** O PREPS, Programa Nacional de Rastreamento de Embarcações Pesqueiras por Satélite, foi criado pela Instrução Normativa Interministerial nº 2, de 4 de setembro de 2006. A participação é obrigatória para embarcações com arqueação bruta igual ou superior a 50 **ou** comprimento total igual ou superior a 15 metros.

```sql
SELECT embarcacao, comprimento_m, arqueacao_ab, rastreador,
       CASE WHEN comprimento_m >= 15 OR arqueacao_ab >= 50 THEN 'sim' ELSE 'não' END AS obrigatorio
FROM embarcacoes ORDER BY comprimento_m DESC;
```

Doze barcos precisam ter, e têm. Dois não têm, e não precisam: o *Flor de Maio*, de 14,2 metros e 38 de arqueação, e o *Dois Irmãos*, de 13,6 metros e 34. A Zenaide está dentro da lei.

Fontes para citar na entrega: a [planilha de defesos do MPA](https://www.gov.br/mpa/pt-br/assuntos/pesca/periodo-de-defeso-1/acesse-aqui-a-planilha-com-todos-os-defesos-vigentes), a [IN nº 18, de 2020, no Diário Oficial da União](https://www.in.gov.br/en/web/dou/-/instrucao-normativa-n-18-de-10-de-junho-de-2020-261278240) e a [página do PREPS na Marinha](https://www.marinha.mil.br/salvamarbrasil/node/25).

---

## Pergunta 4: o álibi

**Resposta:** o rastreador estava mesmo a 38 milhas. O barco, não. O aparelho estava em outro casco.

Quem aceita o álibi faz a conta certa com o dado errado. O cadastro diz que o rastreador do *Novo Horizonte* é o **4412**. Das 20h às 5h, o 4412 ficou entre 34,7 e 41,3 milhas náuticas do berço, a 2 ou 4 nós, que é velocidade de pesca. Se fosse o barco dele, o álibi era perfeito.

**A primeira rachadura** é que dois registros da mesma noite não podem ser verdade ao mesmo tempo. A descarga D0224 diz que o *Novo Horizonte* atracou às 22h10. O rastreador dele diz que não. Um dos dois está sendo lido errado, e não se escolhe qual pela simpatia: testa-se.

**O teste** é cruzar as posições com todas as descargas de novembro. Quando um barco descarrega, o aparelho dele tem que estar no berço:

| Descarga | Barco | Chegada | Distância do 4412 ao berço | Distância do 7781 ao berço |
|---|---|---|---|---|
| D0205 | Guarapari | 3 de novembro, 7h40 | **0 km** | 81 km |
| D0206 | Novo Horizonte | 4 de novembro, 0h40 | 70 km | **0 km** |
| D0218 | Guarapari | 10 de novembro, 17h20 | **0 km** | 52 km |
| D0224 | Novo Horizonte | 11 de novembro, 22h10 | 69 km | **0 km** |

Quatro em quatro. Os outros dez barcos com rastreador batem com o cadastro em todas as descargas de novembro. Só esses dois estão trocados, e um no lugar do outro: o 4412 anda com o *Guarapari*, e o 7781 anda com o *Novo Horizonte*. São do mesmo dono.

**Quando foi?** As posições começam em 1º de novembro, e na primeira descarga de cada um eles já estavam trocados. A tabela `manutencao_rastreador` não diz que houve troca, mas tem um dia só em que dois barcos passaram pela oficina juntos: **7 de outubro**, *Guarapari* e *Novo Horizonte*, os dois com "aparelho retirado para revisão e reinstalado". É a data mais provável, e na entrega ela vai escrita assim: provável. A troca está provada. O dia dela, não.

E o 7781, naquela noite:

| Hora | Onde | Velocidade |
|---|---|---|
| até as 18h | pescando, a mais de 25 milhas | até 4 nós |
| 19h às 22h | voltando em linha reta | 7 nós |
| **23h, 0h e 1h** | **a menos de 50 metros do berço 2** | **zero** |
| 2h em diante | saindo de novo | 6 ou 7 nós |

Três registros independentes põem o barco no cais:

1. **O rastreador 7781**, parado no berço.
2. **O abastecimento**: 2.400 litros na bomba 2, em 11 de novembro, às **22h40**. Bomba de cais não serve barco que está a 38 milhas.
3. **A descarga D0224**: chegada às 22h10, pesagem das 23h05 à 0h40, 19.200 quilos de "mistura" com 26,3% de gelo. Foi a **única descarga daquela noite**.

**A lição desta pergunta** é mais importante que a resposta. O rastreador não estava quebrado, não foi adulterado e não mentiu: informou corretamente a posição **do aparelho**. Quem errou foi quem leu "aparelho 4412" como se fosse "*Novo Horizonte*". Um registro certo, lido com um fato faltando, inocenta a pessoa errada. Guarde isso: vai acontecer de novo na pergunta 5, com um crachá.

E note o que a mentira do Dorival protegia: ele desembarcou sardinha no defeso, o que custaria o barco, a licença e a temporada de onze famílias. A mentira dele escondeu o **motivo**, e isso ajudou a manter o caso fechado como acidente.

---

## Pergunta 5: a noite

**Resposta:** os registros não sustentam o acidente como foi contado. Alguém usou o crachá do Nivaldo, e a única presença sem explicação na madrugada é a do crachá de Ivo Haas.

### A linha do tempo

| Hora | Registro | Fonte |
|---|---|---|
| 14h52 | Ivo Haas entra | `cracha`, portaria |
| **22h05** | **Ivo sai pela portaria** | `cracha` |
| 22h10 | *Novo Horizonte* atraca no berço 2 | `descargas`, `posicoes` |
| 22h40 | 2.400 litros na bomba 2 | `combustivel` |
| 22h47 | Nivaldo Brum entra | `cracha`, portaria |
| 23h05 | começa a pesagem de 19,2 t de "mistura" | `descargas` |
| 23h20 | **preamar**: daqui em diante a maré vaza | `mare` |
| 23h24 | sai o último da turma da tarde | `cracha` |
| **23h36 a 23h49** | **crachá de Ivo na câmara 2** | `cracha` |
| **23h58 e 0h06** | **420 etiquetas do lote SV-0930, usuário Ivo Haas** | `etiquetas` |
| 0h à 0h40 | o vigia faz a ronda por dentro, e a guarita fica vazia | depoimento do vigia |
| **0h14** | **crachá de Nivaldo registra saída na portaria** | `cracha` |
| **0h19 a 0h27** | **crachá de Ivo na câmara 2, outra vez** | `cracha` |
| **0h31** | **crachá de Ivo sai pela portaria** | `cracha` |
| 0h40 | última pesagem da descarga | `descargas` |
| 1h às 2h | *Novo Horizonte* deixa o berço | `posicoes` |
| 5h40 | corpo encontrado na rampa 3 | depoimento do vigia |
| 5h50 | baixa-mar: a maré vazou a noite toda | `mare` |

### Antes de usar uma estranheza, meça o normal

Um registro estranho só é prova se for raro. Conte cada um nos doze dias:

| O que aconteceu naquela noite | E nas outras? |
|---|---|
| Nivaldo sai antes das 6h | nunca: nas outras 11 saídas, ele foi embora depois das 7h |
| O conferente sai antes da última pesagem | nunca: 0 nas outras 26 descargas de novembro |
| Uma pessoa com duas saídas seguidas na portaria | nunca: 22 pessoas, só o Ivo |
| Um crachá abre câmara sem ter entrado na fábrica | nunca: só o do Ivo, duas vezes |
| Etiqueta impressa com o dono do login fora da fábrica | nunca: 0 nas outras 40 tiragens de novembro |
| Etiqueta impressa entre 22h e 7h | nunca: 0 nas outras 307 |
| Ivo vai embora antes das 23h | nunca: nos outros dias, sempre depois das 23h |

Sete coisas que nunca acontecem, todas em duas horas e meia.

### Três coisas que não fecham

**1. A saída que não foi do Nivaldo.** A versão da delegacia é esta: ele saiu mais cedo, desceu até a rampa, que fica do lado de fora do muro, e escorregou. O registro da 0h14 parece confirmar. Mas ele teria saído no meio da pesagem, 26 minutos antes do fim, quase sete horas antes do fim do turno, a pé, com a moto no pátio, coisa que não fez em nenhuma das outras 11 noites.

O crachá mede o **crachá**, não a pessoa. É a mesma lição do rastreador. E o efeito daquele registro foi exato: pôs o Nivaldo do lado de fora do muro, e tirou a fábrica da história.

Ninguém viu essa saída. O vigia conta que toda noite, à meia-noite, larga a guarita por uns quarenta minutos. As duas saídas da madrugada, a da 0h14 e a da 0h31, caem dentro dessa ronda. É só a palavra dele, então vai para a entrega como pergunta: quem conhecia esse horário?

**2. O crachá que voltou sozinho.** O de Ivo saiu às 22h05 e, sem nenhuma entrada depois disso, abriu a câmara 2 às 23h36. Voltou para dentro sem passar pelo leitor, e o portão do cais estava aberto por causa da descarga.

As três desculpas dele caem uma a uma, e **nas palavras dele**:

- *"O crachá vive em cima da mesa da balança."* Não naquela noite. Ele diz que saiu às dez, e o crachá registrou essa saída. Se foi embora com ele, não ficou em mesa nenhuma.
- *"O login é compartilhado."* Nas outras 40 tiragens de novembro, quem assina a etiqueta estava sempre na fábrica. E o Ivo nunca tinha imprimido nada em mais de três meses.
- *"Voltei buscar o celular. Entrei e saí."* Isso ele só diz a quem mostra a saída da 0h31. Entre o primeiro e o último registro são **55 minutos**, duas visitas à câmara 2 e 420 etiquetas. E, ao dizer isso, ele desmente a primeira desculpa.

**3. A maré.** O corpo estava na **rampa 3**, a 2.390 metros da barra. A maré vazou sem parar das 23h20 às 5h50, e na vazante o rio corre para a barra.

| Ponto | Metros da barra |
|---|---|
| berço 2, onde ele trabalhava | 2.300 |
| portaria | 2.360 |
| **rampa 3, onde o corpo foi achado** | **2.390** |
| porta das câmaras | 2.400 |
| trapiche velho, atrás das câmaras | 2.420 |

Quem cai no berço 2 é levado **para longe** da rampa 3. Então ele entrou na água na própria rampa ou acima dela. A maré não exclui a rampa: quem diz que ele chegou até lá é só a saída da 0h14, e essa não se sustenta. Acima da rampa, na beira da água, só há o trapiche velho, sem uso e sem luz, trinta metros adiante, atrás das câmaras.

Isso não prova crime. Prova que ele não caiu onde estava trabalhando.

### O que vai para a delegacia, e o que não vai

**Prova documental, que se sustenta sozinha:**

- a fraude do gelo, com a data da virada e o valor por barco (a circular de 12 de setembro é o que a gerente **diz** que existe: peça o documento antes de citá-lo);
- as 12.349 caixas de sardinha que entraram em lote pronto, com a etiqueta de cada uma;
- a entrada e a venda de sardinha durante o defeso;
- os rastreadores trocados, e o *Novo Horizonte* no berço;
- que o crachá do Nivaldo saiu antes do fim da pesagem, contra todos os outros dias;
- que o crachá e o login de Ivo Haas estiveram ativos dentro da fábrica das 23h36 à 0h31, depois de ele dizer que tinha ido embora.

**Indício forte, que precisa de perícia e de delegado, não de analista:**

- que Nivaldo não saiu pela portaria à 0h14, e outra pessoa usou o crachá dele;
- que ele caiu na água atrás da câmara fria;
- que Ivo Haas teve alguma coisa a ver com a morte.

**O que enfraquece a suspeita, e tem que estar escrito:**

- O portão do cais estava aberto. Alguém de fora podia entrar sem deixar registro, e a tripulação do *Novo Horizonte* estava ali.
- Everaldo Rocha também é da câmara fria e usa a mesma jaqueta. Às 23h30, hora da discussão que o Dorival diz ter visto, ele estava registrado na câmara 1, e Jair Steiner também. Mas entre 23h52 e 0h34 não há registro nenhum do Everaldo.
- Se Ivo quisesse sumir, por que saiu pela portaria, com o próprio crachá, com o portão do cais aberto? Os registros não respondem.
- Ninguém sabe a que horas o Nivaldo morreu. A última pessoa que diz tê-lo visto é o Dorival, por volta das 23h30, e ele já mentiu uma vez.
- A corrente de um rio não vira no minuto da preamar, e chuva muda tudo. Quem calcula deriva de corpo é perito.

Everaldo e Jair estavam na fábrica a noite toda. Os dois só abriram a **câmara 1**, com entrada na portaria e sem imprimir nada. A câmara 2, depois das 23h, foi só do crachá do Ivo.

Essa é a resposta certa para a pergunta 5: **nomear o que está provado, nomear o que é suspeita, e não misturar os dois.** Quem escreve "Ivo Haas é o assassino" com essas evidências está fazendo o mesmo que a delegacia fez ao escrever "acidente": fechando um caso com a conclusão mais cômoda.

---

## As três hipóteses

| Hipótese | Por que é razoável | O que pesa contra |
|---|---|---|
| **Acidente.** Chão molhado, rampa sem corrimão, homem de 58 anos de madrugada | É o que o laudo diz, é o que a gerente acredita de boa-fé, e já houve quedas ali | A maré exclui o berço. Para cair na rampa, ele teria largado a pesagem no meio e saído a pé, sem a moto, coisa que nunca fez |
| **Assalto.** O caderno sumiu, e o cais de madrugada é terra de ninguém | O portão estava aberto | A carteira com dinheiro e o relógio ficaram. Só o caderno sumiu, e caderno não tem valor para ladrão. Levou quem se importava com o que estava escrito |
| **Dorival, o mestre que brigou com ele no rádio** | Brigou na frente de todo mundo, uma semana antes, mentiu sobre onde estava e **estava no cais** | Não há registro que o exclua, e é honesto dizer isso. Mas o crachá, o login e a câmara 2 não são dele, e a mentira tem outra explicação, que se confirma: o defeso |

As três merecem aparecer na entrega. Investigação que só mostra o caminho que deu certo não mostra trabalho nenhum.

---

## O que as entrevistas acrescentam

Nenhuma delas carrega prova. Todas apontam para onde olhar.

| Pessoa | O que ela entrega | Onde confirmar |
|---|---|---|
| **Sílvia Tomazzoni** | A circular de 12 de setembro existe, é escrita, e **Aldo Vanzin** assinou. A declaração de estoque da sardinha também existe. Quem tem crachá da câmara 2. Que a linha não processa sardinha desde outubro. Que o Nivaldo pediu três vezes para falar com ela | `descargas`, `producao`, `cracha` |
| **Dorival Küster** | Que a carga era sardinha. Que por volta das 23h30 o Nivaldo discutia na porta da câmara com alguém de **jaqueta térmica azul**. Que a **empilhadeira trabalhava** com a linha parada. Que o Nivaldo **não voltou**, e a pesagem acabou sem conferente. Que os dois aparelhos **voltaram trocados** da revisão | `descargas`, `estoque`, `etiquetas`, `cracha` |
| **Marlene Cardoso** | Que em 13 de outubro mandaram imprimir quase mil etiquetas de um lote de setembro. Que o **Nivaldo mandou contar as caixas** da câmara 2. Que ele perguntou **quanto tempo a impressora guarda o que imprimiu**. Que **ninguém empresta senha** da impressora, e ela nunca viu o Ivo imprimir. Que na manhã do dia 12 o **rolo de etiqueta** tinha encolhido | `etiquetas` (943 do SV-0930 naquele dia, com o usuário dela), `estoque`, `lotes` |
| **Ivo Haas** | Nada que ele queira dar. Ele entrega a teoria do pescador, duas desculpas e uma mudança de versão | `cracha`, `etiquetas` |

Três mentiras do Ivo dá para pegar com o crachá:

- Ele diz que Everaldo e Jair entram na câmara 2 várias vezes por noite. Everaldo, sim. O crachá do **Jair nunca abriu a câmara 2**, em doze dias.
- Ele diz que saiu cedo para compensar **hora extra** da semana anterior. O turno acaba às 23h, e em nenhum outro dia de novembro ele saiu depois das 23h31.
- Ele diz que mal conhecia o Nivaldo, por ser de outro turno. Quando ele ia embora, o Nivaldo já estava na fábrica em oito das noites registradas: os dois se cruzavam na troca de turno.

E uma frase da Sílvia não é mentira, mas engana. A "camada protetora de gelo" que o comprador pede existe, e chama-se glaciamento. Só que ela é aplicada no **produto pronto**. Não tem nada a ver com o gelo que vem no porão do barco, que é o que se desconta do pescador.

Duas observações para quem entrevistou:

- **A pergunta do Nivaldo sobre a impressora é o caso inteiro em uma frase.** Ele começou juntando prova de que o peso dos pescadores era roubado, e tropeçou na câmara 2. O log de que ele queria saber é o mesmo que, quatro semanas depois, mostra quem imprimiu etiqueta naquela madrugada.
- **Ivo não confessa, e não deve confessar.** Se a sua IA fez ele confessar, ela saiu do personagem. A folha dele não diz o que ele fez, então uma confissão ali é invenção da IA.

---

## O painel

O modelo está em [imagens/painel-modelo.png](imagens/painel-modelo.png). Ele não é o único jeito certo.

O que um bom painel desta investigação tem:

- **Um título que afirma**, não um rótulo. "O desconto de gelo dobrou em um único dia" diz alguma coisa; "Análise de descargas" não diz nada.
- **A virada do gelo no tempo**, com a linha de 15 de setembro marcada. É o gráfico que convence sozinho.
- **O dinheiro por barco**, em barras ordenadas, com a parte que a colônia pode cobrar separada da carga de defeso.
- **O balanço da mistura**: 271,4 t entraram, nenhuma passou pela linha, 247,0 t apareceram em lotes prontos.
- **A linha do tempo da noite**, das 22h à 1h, com cada registro no seu horário.
- **Nenhum nome acusado.** O modelo usa o número do crachá, e não o nome da pessoa. "Crachá C-087 abre a câmara 2" é registro. "Fulano matou" é acusação, e não é trabalho de painel.

O erro mais comum aqui é fazer seis gráficos bonitos de coisas verdadeiras e nenhuma frase. Um painel de uma página tem uma mensagem; o resto é prova dessa mensagem.

---

## Erros comuns

1. **Usar 9% para a frota toda como referência do gelo.** O total sai parecido, R$ 673,5 mil, mas cobra de cada barco um valor que não é o dele.
2. **Entregar o total de R$ 675 mil à colônia**, ou cortar os três barcos inteiros. O primeiro cobra gelo de carga ilegal; o segundo joga fora 12 viagens honestas. A separação é por viagem, não por barco.
3. **Provar o gelo com uma tabela só.** A segunda evidência está na produção, e quase ninguém olha.
4. **Aceitar o rastreador**, que é o que o Dorival quer que você faça. Ou descartá-lo como quebrado, que é o mesmo erro do outro lado.
5. **Parar na fraude do gelo.** É grande, tem prova e é o que o cliente pediu. Também é a parte que não explica por que alguém morreu.
6. **Chamar de prova uma coisa que acontece todo dia.** Antes de escrever "estranhamente", conte.
7. **Fechar com "Ivo é o assassino".** Ou com "foi acidente". Os dois pulam a mesma etapa.
8. **Confundir o que a Marlene contou com prova.** Ela conta que mandaram imprimir. O log é que prova que imprimiram.
9. **Esconder que o Nivaldo conferiu 14 das 15 cargas.** Incomoda, e por isso mesmo tem que estar na entrega.

---

## O que este caso ensina

Ele foi construído sobre cinco ideias que você vai reencontrar nos próximos:

1. **O enigma que só faz sentido no fim.** O caminhão da Marlene parece adivinhação de quem não quer falar. É a planta do crime inteiro, dita por quem não podia acusar ninguém.
2. **A hipótese razoável que perde para um detalhe.** Três explicações boas, cada uma enfrentando os registros.
3. **A prova correta que aponta para o lado errado.** Duas vezes: um rastreador que não estava no barco, e um crachá que não estava com o dono.
4. **A pista de ausência.** A mistura que não passou pela linha. A entrada de crachá que não existe. O conferente que não voltou. O que falta fala tão alto quanto o que está lá.
5. **O fim humano.** Um homem anotava peso de barco num caderno de capa azul, dizendo que era conta de pescador. Pediu três vezes para falar com a gerente, e ela adiou as três.

Se você chegou até aqui com as cinco respostas e com a diferença entre prova e suspeita escrita na sua entrega, você fez o trabalho de um analista de verdade. O resto é a delegacia.
