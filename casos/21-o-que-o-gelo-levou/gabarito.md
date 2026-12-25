# Gabarito do Caso 21: O que o gelo levou

> Leia depois de tentar. Se você está travado numa parte só, leia só a parte dela: cada seção começa pela resposta curta.

## A resposta, em cinco linhas

1. **O dinheiro.** Em 15 de setembro de 2025 o desconto de gelo saltou de **8,9% para 19,7%**, de um dia para o outro, por decisão escrita da diretoria. Isso tirou **R$ 675.282,31** dos catorze barcos em menos de dois meses.
2. **A carga que sumiu.** Entre 1º de outubro e 11 de novembro, **275,5 toneladas** declaradas como "mistura" entraram pelo cais em três barcos e **nunca saíram da fábrica como mistura**. Elas reapareceram como caixas de sardinha dentro de quatro lotes de setembro.
3. **A lei.** A sardinha-verdadeira está em **defeso de 1º de outubro a 28 de fevereiro** em Santa Catarina. A fábrica comprou, congelou e vendeu, durante o defeso, um peixe que não podia ser pescado, usando etiqueta de lote antigo.
4. **O álibi.** Dorival Küster está dizendo a verdade sobre o **aparelho** e mentindo sobre o **barco**. Os rastreadores do *Novo Horizonte* e do *Guarapari* foram trocados em 7 de outubro e o cadastro nunca foi atualizado. O barco dele passou aquela noite amarrado no berço 2.
5. **A noite.** Nivaldo Brum não caiu sozinho. O crachá dele registrou saída às **0h14** com a moto ainda no pátio, e a única pessoa que estava na câmara 2 depois da meia-noite, reetiquetando 420 caixas de um lote de setembro, foi **Ivo Haas**, que saiu pela portaria às **0h31** uma hora e meia depois de ter dito que foi para casa.

A quinta linha é a única em que o caso não se fecha sozinho. Veja [o que é prova e o que é suspeita](#o-que-vai-para-a-delegacia-e-o-que-nao-vai).

---

## Pergunta 1: o dinheiro

**Resposta:** o desconto de gelo dobrou em 15 de setembro de 2025, e dobrou para todo mundo, no mesmo dia.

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

A virada é limpa: a última descarga abaixo de 15% foi em **14 de setembro, às 18h20**; a primeira acima foi em **15 de setembro, às 7h40**. Não há transição. Isso não é desgaste de equipamento, não é safra e não é clima: é uma decisão, tomada num dia.

**Por que não é a balança.** Edite Fronza diz, no depoimento, que a balança foi aferida em 10 de setembro, cinco dias antes da virada, e que o desconto "não sai da balança, sai da planilha que a produção manda". Uma balança descalibrada erraria o **peso bruto**, não a **proporção** do gelo, e erraria de forma gradual, não num degrau.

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
| Rainha do Mar | 10 | 129,6 | 9,2% | 18,9% | 12,5 | R$ 104.142,50 |
| Pérola Negra | 8 | 96,4 | 8,9% | 19,7% | 10,3 | R$ 77.333,70 |
| Netuno | 9 | 84,4 | 9,0% | 19,3% | 8,9 | R$ 60.458,50 |
| Novo Horizonte | 9 | 141,5 | 8,5% | 22,2% | 19,8 | R$ 58.184,40 |
| Catarina | 8 | 94,0 | 8,5% | 18,3% | 9,2 | R$ 56.162,90 |
| São Jorge | 9 | 88,8 | 9,2% | 18,8% | 8,6 | R$ 53.478,00 |
| Guarapari | 8 | 108,8 | 9,4% | 19,0% | 10,6 | R$ 46.737,70 |
| Vitória Régia | 8 | 86,5 | 9,6% | 18,9% | 8,1 | R$ 46.193,30 |
| Andorinha do Mar | 10 | 90,2 | 8,6% | 19,0% | 9,5 | R$ 41.863,60 |
| Mar Aberto | 9 | 128,0 | 8,6% | 21,6% | 17,5 | R$ 40.567,40 |
| Boa Esperança | 9 | 114,5 | 8,8% | 22,7% | 17,2 | R$ 33.448,50 |
| Tainha de Ouro | 7 | 62,9 | 9,1% | 19,3% | 5,9 | R$ 23.127,10 |
| Dois Irmãos | 11 | 32,9 | 8,5% | 19,2% | 3,6 | R$ 17.537,60 |
| Flor de Maio | 10 | 31,2 | 8,8% | 19,5% | 3,3 | R$ 16.047,00 |
| **Total** | **125** | **1.289,8** | **8,9%** | **19,7%** | **144,9** | **R$ 675.282,31** |

**O detalhe que separa duas histórias.** Onze barcos ficaram entre 18% e 20%. Três ficaram acima de 21%: *Novo Horizonte* (22,2%), *Boa Esperança* (22,7%) e *Mar Aberto* (21,6%). Esses três são exatamente os três da pergunta 2. Guarde o nome deles.

**O número que a colônia pode cobrar** é o dos onze barcos: **R$ 543.081,96**. Os R$ 132.200,34 dos outros três saem de carga ilegal, e sobre isso a colônia não tem o que reclamar. Dizer isso na cara do cliente faz parte do trabalho.

---

## Pergunta 2: a carga que sumiu

**Resposta:** 275,5 toneladas de "mistura" entraram pelo cais e viraram sardinha no papel.

Comece pelo balanço mais simples que existe: o que entrou, o que saiu, o que sobrou.

```sql
-- entrou pelo cais
SELECT embarcacao, count(*) AS viagens, round(sum(peso_bruto_kg)/1000.0, 1) AS toneladas
FROM descargas
WHERE especie_declarada = 'mistura' AND chegada_local >= '2025-10-01'
GROUP BY embarcacao ORDER BY toneladas DESC;
```

| | Toneladas |
|---|---|
| Mistura desembarcada de 1º/10 a 11/11 | **318,6** |
| … só do *Mar Aberto*, *Boa Esperança* e *Novo Horizonte* (17 viagens) | **275,5** |
| … dos outros dez barcos somados | 43,2 |
| Mistura que **entrou** no estoque no período | 13,8 |
| Mistura **vendida** no período | 10,8 |
| Mistura **processada** (tabela `producao`) | **nenhuma linha** |

Duas coisas gritam aqui:

1. **A escala.** Antes de outubro, a maior viagem de mistura de toda a base foi de **3,4 toneladas**. Mistura é peixe miúdo, que se junta aos poucos. Depois de 1º de outubro, esses três barcos passam a trazer **16 a 21 toneladas por viagem**. Nenhum dos outros onze muda de patamar.
2. **O destino.** A mistura dos dez barcos pequenos aparece no estoque e nas vendas, em lotes `MX`. As 275,5 toneladas dos três não aparecem em lugar nenhum: nem no estoque, nem na produção, nem na venda. Carga que entra e não sai não evaporou. Ela mudou de nome.

### Para onde foi

```sql
SELECT e.lote, l.data_producao, sum(e.caixas) AS caixas, round(sum(e.kg)/1000.0, 1) AS t,
       min(e.data) AS primeira, max(e.data) AS ultima
FROM estoque e JOIN lotes l USING (lote)
WHERE e.caixas > 0 AND e.data > l.data_producao
GROUP BY e.lote;
```

| Lote | Produzido em | Entradas depois disso | Caixas | Toneladas |
|---|---|---|---|---|
| SV-0812 | 12 de agosto | 13/10 a 12/11 | 2.966 | 59,3 |
| SV-0826 | 26 de agosto | 08/10 a 10/11 | 3.442 | 68,8 |
| SV-0909 | 9 de setembro | 05/10 a 05/11 | 2.785 | 55,7 |
| SV-0928 | 28 de setembro | 06/10 a 12/11 | 4.579 | 91,6 |
| **Total** | | | **13.772** | **275,4** |

**275,4 toneladas.** A mistura dos três barcos somou **275,5**. A diferença é de uma caixa, por arredondamento.

Um lote nasce no dia em que o peixe é congelado. Um lote **não pode receber peixe depois**, porque isso seria peixe de outro dia dentro de uma data antiga. Os quatro lotes de sardinha receberam 275 toneladas semanas depois de nascer.

E há a confirmação independente, no log da impressora:

```sql
SELECT t.lote, sum(t.caixas) AS caixas
FROM etiquetas t JOIN lotes l USING (lote)
WHERE julianday(substr(t.data_hora_local, 1, 10)) - julianday(l.data_producao) > 5
GROUP BY t.lote;
```

Exatamente **13.772 caixas** de etiqueta foram impressas mais de cinco dias depois da produção do lote, e só nesses quatro lotes. Todos os outros dezoito lotes da fábrica têm etiqueta impressa no dia da produção ou até dois dias depois, que é o normal de uma linha terminando o serviço.

É o que a Marlene diz com outras palavras: *"caixa de peixe não envelhece para trás"*.

### O enigma da Marlene

> "Um caminhão chegou no pátio com vinte toneladas. Saiu com vinte toneladas. E no meio do caminho nasceram três toneladas de sardinha. Ninguém pôs nada, ninguém tirou nada, e a balança está certa. Como é que pode?"

**Resposta:** nada foi acrescentado. O que mudou foi o **nome escrito no peixe**, e com o nome, o preço. O peso nunca mentiu; a planilha mentiu. A sardinha entrou pelo portão chamada de mistura, a R$ 1,20 o quilo, e saiu da câmara chamada de sardinha de setembro, legal e cara.

É o mesmo truque do gelo, só que ao contrário: o gelo inventa peso que não existe para pagar menos ao pescador; a mistura esconde um peixe caro dentro de um nome barato para que ele passe pela fiscalização. A fábrica ganha dos dois lados da mesma balança.

Quanto isso rendeu: as 17 viagens foram pagas por **R$ 250.293,60**. O mesmo peixe, declarado como sardinha e com o gelo antigo de 9%, custaria **R$ 952.568,34**. Diferença de **R$ 702.274,74** só na compra, sem contar que a sardinha foi vendida a preço de sardinha legal.

---

## Pergunta 3: a lei

**Resposta:** defeso da sardinha-verdadeira, de 1º de outubro a 28 de fevereiro, e rastreador obrigatório em doze dos catorze barcos.

Esta parte não está nos dados. Tem que ser procurada, e tem que vir de fonte oficial.

**O defeso.** A planilha de defesos vigentes do Ministério da Pesca e Aquicultura traz, na linha 55:

> Marinho · Sardinha-verdadeira (*Sardinella brasiliensis*) · IN Nº 18, de 10 de junho de 2020 · 01/out · 28/fev · Rio de Janeiro, São Paulo, Paraná e Santa Catarina · Desembarcada · Artesanal e Industrial

Itajaí fica em Santa Catarina. A norma mais antiga que delimita a área, a IN IBAMA nº 15 de 2009, descreve a faixa entre os paralelos 22°00' Sul, no Cabo de São Tomé, e 28°36' Sul, no Cabo de Santa Marta, e Itajaí está dentro dela.

Confirmação dentro dos dados, que fecha o raciocínio:

- **Nenhuma descarga de sardinha depois de 1º de outubro.** Zero, em 125 viagens. Os barcos sabem a lei.
- **Nenhuma produção de sardinha depois de 1º de outubro.** A linha parou de processar sardinha em 29 de setembro.
- **E mesmo assim** a câmara 2 recebeu 275 toneladas de sardinha e vendeu caixas dela em outubro e novembro.

Uma fábrica que não comprou e não processou sardinha não pode ter produzido caixa de sardinha. O estoque de setembro foi usado como depósito de uma coisa que não podia existir.

**O rastreador.** O PREPS, Programa Nacional de Rastreamento de Embarcações Pesqueiras por Satélite, foi criado pela Instrução Normativa Interministerial nº 2, de 4 de setembro de 2006. A participação é obrigatória para embarcações com arqueação bruta igual ou superior a 50 **ou** comprimento total igual ou superior a 15 metros.

```sql
SELECT embarcacao, comprimento_m, arqueacao_ab, rastreador,
       CASE WHEN comprimento_m >= 15 OR arqueacao_ab >= 50 THEN 'sim' ELSE 'não' END AS obrigatorio
FROM embarcacoes ORDER BY comprimento_m DESC;
```

Doze barcos têm rastreador e precisam ter. Dois não têm, e não precisam: o *Flor de Maio*, de 14,2 metros e 38 de arqueação, e o *Dois Irmãos*, de 13,6 metros e 34. O cadastro está coerente, e é por isso que a Zenaide diz, no depoimento, que o barco dela não tem rastreador: ela está dentro da lei.

Fontes para citar na entrega: a [planilha de defesos do MPA](https://www.gov.br/mpa/pt-br/assuntos/pesca/periodo-de-defeso-1/acesse-aqui-a-planilha-com-todos-os-defesos-vigentes) e a [página do PREPS na Marinha](https://www.marinha.mil.br/salvamarbrasil/node/25).

---

## Pergunta 4: o álibi

**Resposta:** o rastreador estava mesmo a 38 milhas. O barco, não. O aparelho tinha mudado de casco cinco semanas antes.

Quem aceita o álibi faz a conta certa com o dado errado. O cadastro diz que o rastreador do *Novo Horizonte* é o **4412**, e o 4412 passou a noite inteira longe da costa:

```python
# distância entre cada posição e o berço 2, em milhas náuticas
# 1 milha náutica = 1.852 metros
```

De 37 a 47 milhas náuticas do berço, das 20h às 5h, a 2 a 4,4 nós, que é velocidade de pesca. Fosse o barco dele, o álibi era perfeito.

**O fato que faltava** está numa tabela de seis linhas:

```sql
SELECT * FROM manutencao_rastreador WHERE data = '2025-10-07';
```

| Data | Rastreador | Embarcação | Serviço |
|---|---|---|---|
| 2025-10-07 | 4412 | Guarapari | aparelho retirado do Novo Horizonte e instalado aqui |
| 2025-10-07 | 7781 | Novo Horizonte | aparelho retirado do Guarapari e instalado aqui |

Os dois aparelhos trocaram de barco em 7 de outubro. O cadastro da tabela `embarcacoes` nunca foi corrigido. Então, desde aquele dia, **a posição do 4412 é a do *Guarapari*** e a do 7781 é a do *Novo Horizonte*.

E o 7781, naquela noite:

| Hora | Onde | Velocidade |
|---|---|---|
| 13h às 20h | voltando do mar em linha reta | 7 a 8 nós |
| 21h | manobrando no rio | 1 nó |
| **22h às 4h** | **a 32 metros do berço 2** | **zero** |
| 5h em diante | saindo de novo | 7 nós |

Três confirmações independentes de que o barco estava no cais:

1. **O rastreador 7781**, parado no berço por seis horas.
2. **O abastecimento**: 2.400 litros na bomba 2, em **11 de novembro às 22h40**. Uma bomba de cais não serve barco que está a 38 milhas.
3. **A descarga D9001**: chegada 22h10, descarga das 23h05 às 0h40, *Novo Horizonte*, 19.200 kg de "mistura", 26,3% de gelo, conferida por **Nivaldo Brum**. Foi a **única descarga daquela noite**.

**A lição desta pergunta** é mais importante que a resposta. O rastreador não estava quebrado, não foi adulterado e não mentiu: ele informou corretamente a posição **do aparelho**. Quem errou foi quem leu, porque leu "aparelho 4412" como se fosse "*Novo Horizonte*", e essa ligação tinha vencido cinco semanas antes. Um registro certo, lido com um fato faltando, inocenta a pessoa errada.

E note o que a mentira do Dorival protegia. Ele não estava escondendo um crime contra o Nivaldo: estava escondendo que desembarcou sardinha no defeso, o que custaria o barco, a licença e a temporada de onze famílias. A mentira dele não encobriu o assassino de propósito. Encobriu o **motivo**, que é o que manteve o caso fechado como acidente por um mês.

---

## Pergunta 5: a noite

**Resposta:** os registros não sustentam o acidente, e a única pessoa sem explicação para a madrugada é Ivo Haas.

### A linha do tempo

| Hora | Registro | Fonte |
|---|---|---|
| 14h52 | Ivo Haas entra | `cracha`, portaria |
| 19h38 | **Nivaldo Brum entra** | `cracha`, portaria |
| 21h14 a 21h29 | Nivaldo entra e sai da câmara 2 | `cracha` |
| 21h50 | **preamar**: daqui em diante a maré vaza | `mare` |
| 22h05 | **Ivo sai pela portaria** | `cracha` |
| 22h10 | *Novo Horizonte* atraca no berço 2 | `descargas`, `posicoes` |
| 22h40 | 2.400 litros na bomba 2 | `combustivel` |
| 23h05 | começa a descarga de 19,2 t de "mistura" | `descargas` |
| **23h52 a 0h01** | **crachá de Ivo abre a câmara 2, por nove minutos** | `cracha` |
| **23h58 e 0h06** | **420 etiquetas do lote SV-0928, usuário Ivo Haas** | `etiquetas` |
| 0h14 | **crachá de Nivaldo registra saída na portaria** | `cracha` |
| **0h31** | **Ivo sai pela portaria** | `cracha` |
| 0h40 | termina a descarga, assinada por Nivaldo | `descargas` |
| 04h10 | baixa-mar: a maré vazou a noite toda | `mare` |
| 05h40 | corpo encontrado na rampa 3 | depoimento do vigia |

### Três coisas que não fecham

**1. Duas saídas seguidas, sem entrada.** O crachá de Ivo registra saída às 22h05 e **outra saída às 0h31**, sem nenhuma entrada no meio, e no intervalo abre a câmara 2. Ele é a única pessoa em doze dias de registro com duas saídas seguidas pela portaria. Ou seja: ele voltou para dentro sem passar pelo leitor, e ficou lá dentro mais de duas horas depois de ter dito que foi embora.

```sql
SELECT * FROM cracha WHERE pessoa = 'Ivo Haas'
  AND data_hora_local BETWEEN '2025-11-11 00:00' AND '2025-11-12 12:00';
```

**2. A saída que não aconteceu.** O crachá do Nivaldo registra saída às 0h14 e nunca mais nada. Mas:

- a **moto dele continuava no pátio de manhã**, no mesmo lugar de sempre, segundo o vigia;
- a **descarga que ele estava conferindo terminou às 0h40**, vinte e seis minutos depois da saída dele, e está no papel com o nome dele;
- o corpo estava na água.

Um homem não vai embora a pé, deixando a moto, no meio de uma conferência que ele assina depois. Alguém passou o crachá dele pelo leitor da portaria às 0h14. Esse é o momento em que o registro passou a mentir, e é por isso que a delegacia fechou como acidente: no sistema, Nivaldo tinha ido para casa.

**3. A maré.** O corpo foi achado na **rampa 3**, a 2.600 metros da barra. Entre a preamar de 21h50 e a baixa-mar de 4h10, a maré estava **vazando**, e num rio a vazante corre para o mar, ou seja, no sentido de diminuir a distância até a barra.

| Ponto | Metros da barra |
|---|---|
| berço 2, onde ele trabalhava | 2.300 |
| portaria | 2.500 |
| **rampa 3, onde o corpo foi achado** | **2.600** |
| trapiche velho, atrás da câmara fria | 2.720 |

Quem cai no berço 2 desce **em direção à barra**, afastando-se da rampa 3. Para ter ficado presa nos cabos da rampa 3, a pessoa entrou na água **na própria rampa ou acima dela**, e o único lugar acima é o trapiche velho, a plataforma sem luz e sem uso atrás da câmara fria.

Isso não prova crime. Prova que ele não caiu onde estava trabalhando. E o lugar de onde a maré o traria é a porta da câmara que foi aberta às 23h52.

### O que vai para a delegacia, e o que não vai

**Prova documental, que se sustenta sozinha:**

- a fraude do gelo, com a data da virada e o valor por barco, tudo tirado dos próprios registros da fábrica (a circular de 12 de setembro é o que a gerente **diz** que existe: peça o documento antes de citá-lo);
- as 275 toneladas que entraram como mistura e viraram sardinha em lote de setembro, caixa por caixa, com etiqueta;
- a venda de sardinha durante o defeso;
- a troca de rastreadores e o barco no berço;
- que o crachá do Nivaldo foi usado depois de ele não poder mais usá-lo;
- que Ivo Haas estava dentro da fábrica entre 23h52 e 0h31, reetiquetando 420 caixas do lote que o Nivaldo tinha mandado contar.

**Indício forte, que precisa de perícia e de delegado, não de analista:**

- que foi Ivo Haas quem matou Nivaldo Brum.

Os registros colocam Ivo no lugar, na hora e no meio do serviço que o Nivaldo ia denunciar. Eles **não** mostram o encontro, não mostram a agressão e não excluem que outra pessoa estivesse no trapiche. Everaldo Rocha e Jair Steiner, do turno da noite, também abriram câmara naquela madrugada, mas a **câmara 1**, nos horários e no padrão de sempre, com entrada e saída registradas e sem imprimir nada. Depois da meia-noite, o único registro na câmara 2 é a saída do Ivo às 0h01.

Vale olhar a impressora inteira, e não só aquela noite: em 137 tiragens, há três usuárias da etiquetagem, que respondem por tudo, e **duas tiragens do Ivo Haas**, as duas naquela madrugada. Não é o jeito dele de trabalhar. É a única vez em toda a base.

A defesa do Ivo é razoável e tem que ser escrita na entrega: *"o crachá fica em cima da mesa"*, *"o login é compartilhado"*, *"voltei buscar o celular"*. Cada uma dessas frases explica **uma** evidência. Nenhuma explica as três juntas, e nenhuma explica por que as 420 caixas precisavam de etiqueta à meia-noite, com a linha parada, no único turno em que o Nivaldo estava contando caixa.

Essa é a resposta certa para a pergunta 5: **nomear o que está provado, nomear o que é suspeita, e não misturar os dois.** Quem escreve "Ivo Haas é o assassino" com essas evidências está fazendo o mesmo que a delegacia fez ao escrever "acidente": fechando um caso com a conclusão mais cômoda.

---

## As três hipóteses que caem

| Hipótese | Por que é razoável | O que a derruba |
|---|---|---|
| **Acidente.** Chão molhado, rampa sem corrimão, homem de 58 anos de madrugada | É o que o laudo diz, é o que a gerente acredita de boa-fé, e já houve quedas ali | A maré vazante: o corpo estava **acima** do berço onde ele trabalhava. E a moto no pátio contra a saída das 0h14 |
| **Assalto ou briga de cais.** O caderno sumiu | Sumiu mesmo, e o cais de madrugada é terra de ninguém | A carteira com dinheiro ficou. Só o caderno sumiu, e caderno não tem valor para ladrão nenhum. Levou quem sabia o que estava escrito |
| **Dorival, o mestre que brigou com ele no rádio** | Brigou na frente de todo mundo, uma semana antes, e mentiu sobre onde estava | O rastreador do barco dele mostra o barco amarrado e ele descarregando até 0h40, diante de uma tripulação inteira. A mentira dele era sobre o defeso, não sobre a morte |

As três merecem aparecer na entrega. Investigação que só mostra o caminho que deu certo não mostra trabalho nenhum.

---

## O que as entrevistas acrescentam

Nenhuma delas carrega prova. Todas apontam para onde olhar.

| Pessoa | O que ela entrega | Onde confirmar |
|---|---|---|
| **Sílvia Tomazzoni** | A circular de 12 de setembro existe, é escrita, e **Aldo Vanzin** assinou. Quem tem crachá da câmara 2. Que a linha não processa sardinha desde outubro | `descargas`, `producao`, `cracha` |
| **Dorival Küster** | Que a carga era sardinha anotada como mistura. Que às 23h30 havia uma discussão na porta da câmara, com alguém de **jaqueta térmica azul**. Que a **empilhadeira estava trabalhando** com a linha parada | `descargas`, `estoque`, `etiquetas`, `cracha` |
| **Marlene Cardoso** | Que a ordem de imprimir etiqueta velha veio de cima. Que o **Nivaldo mandou contar as caixas** da câmara 2 e deu muito mais que o papel. Que ele perguntou **quanto tempo a impressora guarda o que imprimiu** | `etiquetas`, `estoque`, `lotes` |
| **Ivo Haas** | Nada que ele queira dar. Ele entrega a teoria do pescador, três desculpas isoladas e uma mudança de versão sobre a 0h31 | `cracha`, `etiquetas` |

Duas observações para quem entrevistou:

- **A pergunta da Marlene sobre a impressora é o caso inteiro em uma frase.** Nivaldo não estava investigando um crime: estava juntando prova de que o peso dos pescadores era roubado, e tropeçou na câmara 2. Ele morreu por causa de um log de impressora, que é exatamente a evidência que o pegou de volta, quatro semanas depois.
- **Ivo não confessa, e não deve confessar.** Se a sua IA fez ele confessar, ela saiu do personagem. Caso real não termina com confissão: termina com registro.

---

## O painel

O modelo está em [imagens/painel-modelo.png](imagens/painel-modelo.png). Ele não é o único jeito certo.

O que um bom painel desta investigação tem:

- **Um título que afirma**, não um rótulo. "O desconto de gelo dobrou em 15 de setembro" diz alguma coisa; "Análise de descargas" não diz nada.
- **A virada do gelo no tempo**, com a linha de 15 de setembro marcada. É o gráfico que convence sozinho.
- **O dinheiro por barco**, em barras ordenadas, com os onze barcos da colônia separados dos três.
- **O balanço da mistura**: entrou 275,5, saiu 0. Dois números grandes bastam; não precisa de gráfico.
- **A linha do tempo da noite**, das 22h às 1h, com cada registro no seu horário.
- **Nenhum nome acusado.** "Crachá X abriu a câmara 2 às 23h52" é registro. "X matou" é acusação, e não é trabalho de painel.

O erro mais comum aqui é fazer seis gráficos bonitos de coisas verdadeiras e nenhuma frase. Um painel de uma página tem uma mensagem; o resto é prova dessa mensagem.

---

## Erros comuns

1. **Usar 9% redondo como referência do gelo.** Dá um total parecido, mas cobra de cada barco um valor que não é o dele. A média de cada barco antes de 15 de setembro é a referência honesta.
2. **Somar as perdas dos catorze barcos e entregar o total para a colônia.** Três daqueles barcos estavam no esquema. Juntar tudo num número só entrega ao cliente uma conta que ele não pode cobrar.
3. **Aceitar o rastreador.** Foi o que a delegacia fez.
4. **Parar na fraude do gelo.** Ela é grande, é provável e é o que o cliente pediu. Também é a parte que não explica por que alguém morreu.
5. **Fechar com "Ivo é o assassino".** Ou com "foi acidente". Os dois pulam a mesma etapa.
6. **Confundir o que a Marlene contou com prova.** Ela conta que mandaram imprimir. O log é que prova que imprimiram.
7. **Não perceber que a descarga termina depois da saída do crachá.** É o detalhe mais barato de achar e um dos mais fortes.

---

## O que este caso ensina

Ele foi construído sobre cinco ideias que você vai reencontrar nos próximos:

1. **O enigma que só faz sentido no fim.** O caminhão da Marlene parece adivinhação de quem não quer falar. É a planta do crime inteiro, dita por quem não podia acusar ninguém.
2. **A hipótese razoável que morre num detalhe.** Três explicações boas, cada uma derrubada por uma única linha de registro.
3. **A prova correta que aponta para o lado errado.** O rastreador funcionando perfeitamente e inocentando quem estava no cais.
4. **A pista de ausência.** A mistura que não saiu. A entrada de crachá que não existe. A saída que não aconteceu. O que falta fala tão alto quanto o que está lá.
5. **O fim humano.** Um homem anotava peso de barco num caderno de capa azul para devolver dinheiro a pescadores que ele conhecia pelo nome. Não era herói, não era detetive e não ia à polícia: ia conversar com a gerente, que adiou três vezes.

Se você chegou até aqui com as cinco respostas e com a diferença entre prova e suspeita escrita na sua entrega, você fez o trabalho de um analista de verdade. O resto é a delegacia.
