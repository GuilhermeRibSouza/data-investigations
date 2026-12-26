# Gabarito do Caso 22: O mapa dos ausentes

> Leia depois de tentar. Se você está travado numa parte só, leia só a parte dela: cada seção começa pela resposta curta.

## A resposta, em cinco linhas

1. **O mapa.** Os seis pontos ficam juntos porque corpos são achados **onde alguém caminha**. Os objetos perdidos nas trilhas formam a mesma mancha, em volta da mesma casa. O mapa diz onde as pessoas foram encontradas. Não diz onde mora ninguém.
2. **A série.** São **quatro** mortes, e não seis: Marcus Tillery, Hannah Boyd, Denise Okafor e Peter Lindqvist. Os quatro pegaram o último ônibus da linha 6 em noites em que ele perdeu a conexão com o último 9. Isso só acontece em **43 de 549 noites**. Quatro em quatro, por acaso, é uma chance em **30 mil**.
3. **O lugar.** O ponto da **Broad St com a W 27th St**, na calçada do Halloran Yards. É o ponto com mais embarques da noite, e não há **um único** chamado ao 911 num raio de 500 metros.
4. **Os álibis.** Kimball fica em outro fuso, uma hora atrás. O recibo de Walter Boone é das **23h58** daqui, e o inocenta. O de Neal Hargrove é de **0h58**, e derruba o álibi dele.
5. **O nome.** As provas apontam para **Neal Hargrove**, vigia da noite do Halloran Yards, nas quatro mortes. **Carol Ann Whitfield** caiu da trilha no escuro, no dia em que o relógio mudou. **Dennis Rourke** foi morto por outra pessoa, que copiou o jornal, inclusive no erro.

---

## Pergunta 1: o mapa

**Resposta:** o mapa não prova nada sobre Walter Boone. Ele prova que há trilhas ali.

A conta da força-tarefa está certa: o centro dos seis pontos cai a uns **80 metros** da casa dele. O problema é a frase que veio depois.

Ponha no mesmo mapa os 240 objetos perdidos que alguém achou e entregou no posto do parque:

```python
vit = pd.read_sql("SELECT * FROM vitimas", conexao)
obj = pd.read_sql("SELECT * FROM achados_trilha", conexao)
casa = pd.read_sql("SELECT * FROM lugares WHERE lugar = 'Casa de Walter Boone'", conexao).iloc[0]

ax = abre_mapa(quadro=[-85.365, -85.315, 34.985, 35.028])
ax.scatter(obj["longitude"], obj["latitude"], s=14, alpha=0.6, color="#257de0", label="objeto perdido")
ax.scatter(vit["longitude"], vit["latitude"], s=120, color="#f47230", edgecolor="white", label="corpo")
ax.scatter(casa["longitude"], casa["latitude"], s=120, marker="s", color="#191919", label="casa do Walter")
ax.legend(); plt.show()
```

Luvas, bonés e garrafas fazem a mesma mancha. Ninguém diria que quem perdeu as luvas mora no meio delas.

**A conta que confirma.** Sorteie seis objetos da encosta, muitas vezes, e meça a que distância da casa cai o centro:

```python
encosta = obj[obj["latitude"] < 35.03]                      # 213 dos 240; os outros são de um parque ao norte
perto = 0
for n in range(5000):
    seis = encosta.sample(6, random_state=n)
    perto += distancia_km(seis["latitude"].mean(), seis["longitude"].mean(),
                          casa["latitude"], casa["longitude"]) < 0.5
print(perto / 5000)
```

Em **52%** dos sorteios, seis luvas "acusam" o Walter a menos de 500 metros. Cair a menos de 100, como os corpos, é mais raro, uns 3%. Mas "menos de 100" foi escolhido **depois** de ver o resultado, e a encosta inteira cabe em três quilômetros. O centro de qualquer coisa achada ali cai perto da casa de quem mora no meio dela.

**"Ele achou dois dos corpos."** Achou também **36 dos 240 objetos**, 15% de tudo, sempre entre 6h e 7h30 da manhã. Quem anda todo dia no mesmo lugar acha o que há para achar. Com 15% de chance em cada, achar dois ou mais de seis acontece em uma de cada quatro ou cinco vezes.

**"Cinco das seis vítimas moravam a poucos minutos dele."** É verdade, e é a única pista boa do memorando, lida ao contrário. Quatro delas não moravam perto **dele**: moravam na **linha 9**.

---

## Pergunta 2: a série

**Resposta:** quatro mortes contam a mesma história. As outras duas entraram na lista porque foram achadas no mesmo lugar.

### Primeiro, transforme palavras em pontos

Nenhuma tabela diz onde as vítimas foram vistas pela última vez. O registro de desaparecimento traz o endereço de casa. O resto está nos depoimentos:

| Pessoa | Quem viu | Como contou | O que virou |
|---|---|---|---|
| Marcus | Rosa Delgado | "debaixo da baleia", às onze e dez de quarta | Hospital St. Brendan, 14/08/2024, 23h10 |
| Hannah | Earl Simmons | "em frente ao pato de neon", depois das onze de sexta | Ducky Wash & Dry, 21/02/2025, depois das 23h |
| Denise | Tasha Reed | "na porta da velha fábrica de pianos", antes das onze | Edifício Corwin, 15/05/2025, antes das 23h |
| Peter | Samuel Price | saiu quarenta minutos antes da "meia-noite de quarta-feira, dia 20" | Hotel Marlow, **19**/08/2025, 23h20 |
| Carol | Robert Whitfield, Leon Tate | "aquela pedra virada para o oeste", o carro em Cravens | Sunset Rock, 03/11/2024, à tarde |
| Dennis | Grant Sewell | "fechamos a loja às sete, no sábado" | loja em Brainerd, 27/09/2025, 19h |

**A data do Peter está errada no arquivo da polícia.** O porteiro não mentiu e não errou. A "meia-noite de quarta-feira" é o instante em que a terça acaba. Quarenta minutos antes disso ainda era **terça-feira, dia 19**. A polícia copiou "quarta-feira, dia 20" para `sumiu_em`. A filha confirma, sem saber: na quarta de manhã, no café, ele já não estava. E o cartão do ônibus também: a última validação é de 19 de agosto, às 23h23.

Quem não corrigiu a data ficou com três noites em vez de quatro, e a série perdeu a força.

### Depois, ache os cartões

As quatro primeiras paradas acima ficam todas na **linha 6**. Os depoimentos dizem qual é o cartão de cada um:

| Pessoa | A pista | Cartões possíveis | O que decide |
|---|---|---|---|
| Marcus | "termina em 0619" | 2 | só o **2520-0619** embarca no ponto do hospital |
| Hannah | comprado "no primeiro dia de outubro" | 3 | só o **3864-4993** embarca na E 3rd com a N Holly |
| Denise | "terminava em 0707" | 2 | só o **6087-0707** embarca na Dodson com a Sherman |
| Peter | o hotel dá o cartão | 6 | só o **1186-3116** para de ser usado em agosto |

A rotina dos quatro é a mesma: último 6 até o fim da linha, último 9 para casa. Na última noite, falta a segunda metade:

```sql
SELECT v.cartao, v.data_hora, p.nome
FROM validacoes v
JOIN paradas p ON p.parada = v.parada AND p.linha = v.linha
WHERE v.cartao IN ('2520-0619', '3864-4993', '6087-0707', '1186-3116')
  AND v.linha = '6'
  AND date(v.data_hora) IN ('2024-08-14', '2025-02-21', '2025-05-15', '2025-08-19')
  AND NOT EXISTS (SELECT 1 FROM validacoes n
                  WHERE n.cartao = v.cartao AND n.linha = '9'
                    AND n.data_hora > v.data_hora
                    AND n.data_hora <= datetime(v.data_hora, '+60 minutes'))
GROUP BY v.cartao HAVING v.data_hora = max(v.data_hora)
ORDER BY v.data_hora;
```

| Cartão | Último embarque no 6 | Onde |
|---|---|---|
| 2520-0619 | 14/08/2024, 23h16 | E 3rd St / Hampton St |
| 3864-4993 | 21/02/2025, 23h09 | E 3rd St / N Holly St |
| 6087-0707 | 15/05/2025, 22h55 | Dodson Ave / Sherman St |
| 1186-3116 | 19/08/2025, 23h23 | E 4th St / Cherry St |

Eles subiram no 6 e nunca subiram no 9. Por quê?

### A noite em que a conexão falha

"O último ônibus sai na hora, com ou sem quem estava para chegar", explicou Renata Prado. O 6 acaba no mesmo ponto em que o 9 começa. Junte a tabela com ela mesma:

```sql
SELECT seis.noite, seis.chegada_real AS chegou_o_6, nove.saida_real AS saiu_o_9
FROM ultimas_viagens seis
JOIN ultimas_viagens nove ON nove.noite = seis.noite
WHERE seis.linha = '6' AND nove.linha = '9'
  AND seis.chegada_real > nove.saida_real
ORDER BY seis.noite;
```

São **43 noites em 549**, ou 7,8%. As quatro estão entre elas:

| Noite | O 6 chegou | O 9 tinha saído |
|---|---|---|
| 14/08/2024, Marcus | 23h40 | 23h36 |
| 21/02/2025, Hannah | 23h39 | 23h37 |
| 15/05/2025, Denise | 23h42 | 23h36 |
| 19/08/2025, Peter | 23h38 | 23h36 |

"Fiquei a pé **de novo**", escreveu Denise.

### Será coincidência?

```python
falhas = np.zeros(549, dtype=bool)
falhas[:43] = True
sorteio = np.random.default_rng(22)
vezes = 200_000
quatro = sum(falhas[sorteio.choice(549, 4, replace=False)].all() for _ in range(vezes))
print(quatro, "em", vezes)
```

Saem **7 em 200 mil**. A conta exata é (43 × 42 × 41 × 40) ÷ (549 × 548 × 547 × 546): uma em **30.337**. Mesmo que você tenha testado vinte ideias antes desta, continua sendo pouco provável demais para acaso.

**Existe mais de uma conta certa.** Dá para sortear só entre as noites em que cada um pegou o 6, e aí sai uma em **15.084**. Dá para descontar o fato de você ter escolhido quatro mortes entre seis, e aí sai perto de uma em mil. Todas contam a mesma história. O que não pode faltar é dizer **o que** você sorteou.

E o costume é o contrário. Nas noites normais, quem costuma trocar do 6 para o 9 troca em **98%** das vezes.

### O que mais as quatro têm em comum

- **O cartão sumiu.** `pertences` é tudo o que estava com cada um. Marcus tinha o cordão com o crachá, mas não o cartão que andava "sempre junto". Nenhum dos quatro estava com o cartão do ônibus. Carteira, dinheiro e celular ficaram. O jornal nunca publicou isso, porque ninguém tinha notado.
- **Uma carona.** Hannah e Denise avisaram por mensagem.
- **A sola limpa.** "Reparem nos sapatos", pediu a legista. Quem anda até ali chega com barro, como a bota de Carol. Eles não andaram até ali.

A causa da morte **não** serve para separar: ela mistura os grupos, e a legista avisou.

### Carol Ann Whitfield: uma queda

Nada da série combina com ela. Foi num domingo à tarde, o cartão do ônibus estava na carteira, a bota tinha barro até o cano, e havia "só as pegadas dela".

O que aconteceu está no calendário. Carol fazia tudo pelo relógio: subia às quatro e meia, ficava na pedra até as seis e chegava ao carro às sete, "ainda com luz". No sábado, 2 de novembro de 2024, o sol se pôs às **18h45**. No domingo o horário de verão acabou, e o sol se pôs às **17h44** (17h45 em algumas fontes). O mesmo passeio, no mesmo horário, terminava no escuro.

A última foto dela é das **17h38**, com o sol encostando no horizonte. A pedra fica a 2,6 quilômetros do carro, por uma trilha estreita, quase uma hora a pé. O corpo estava no caminho de volta. Não tinha lanterna. Às 18h10, Leon Tate chegou ao estacionamento: "já estava escuro", e o Subaru era o único carro.

"As pessoas acertam o relógio de casa e não acertam a caminhada", disse Dana Pruitt. Ela tinha pedido uma placa.

Os registros sustentam uma queda. Não provam que foi só isso, e a palavra final é da legista.

### Dennis Rourke: outra mão

Também não combina: um sábado, às sete da noite, longe da linha 6, um homem que "nunca entrou" em um ônibus, numa noite em que o 6 chegou na hora e o caminhão não saiu do pátio entre as 23h e a meia-noite.

O que parece ligá-lo à série é o relógio que faltava. Só que **a série nunca teve relógio nenhum**. Hannah, Denise e Peter estavam com os deles no pulso. Marcus nunca usou. Quem disse que os relógios foram levados foi o jornal, em **8 de junho de 2025**, com uma fonte só. Quem matou Dennis quis que parecesse o mesmo homem, e aprendeu com a reportagem. A reportagem trazia também o mapa.

Grant Sewell, o sócio, repete a frase do jornal: "levou o relógio do Dennis, como levou o dos outros". Diz que foi direto para casa às sete e não saiu mais. Um recibo do **Posto Scenic**, aos pés da montanha, foi impresso às **21h52** daquela noite, com o cartão dele. E pelo contrato ele ficava com a loja inteira, se Dennis morresse antes de segunda-feira.

Isso é **suspeita**, e forte. Não é prova: um homem pode abastecer o carro e ter vergonha de contar, e metade da cidade leu o mesmo jornal. Ray Colley, que confessou tudo por telefone, também falou dos relógios. Estava internado em Knoxville quando Hannah morreu.

---

## Pergunta 3: o lugar

**Resposta:** a calçada da Broad St com a W 27th St, em frente ao portão do Halloran Yards, onde a linha 6 acaba e a 9 começa.

Três caminhos chegam ali sem depender um do outro.

**1. Os cartões.** É a última parada do 6 e a primeira do 9. Os quatro entraram num ônibus que acaba ali, e não entraram no que sai dali.

**2. O vazio.** Desenhe os 1.400 chamados e, por cima, os embarques, com o tamanho do ponto valendo a quantidade:

```python
cham = pd.read_sql("SELECT * FROM chamados", conexao)
emb = pd.read_sql("""SELECT p.nome, p.latitude, p.longitude, count(*) AS embarques
                     FROM validacoes v
                     JOIN paradas p ON p.parada = v.parada AND p.linha = v.linha
                     GROUP BY v.parada ORDER BY embarques DESC""", conexao)

ax = abre_mapa()
ax.scatter(cham["longitude"], cham["latitude"], s=9, alpha=0.5, color="#257de0", label="chamado ao 911")
ax.scatter(emb["longitude"], emb["latitude"], s=emb["embarques"] / 6, alpha=0.6, color="#f47230", label="embarques")
ax.legend(); plt.show()

emb["chamados_500m"] = [int((distancia_km(p.latitude, p.longitude, cham["latitude"], cham["longitude"]) <= 0.5).sum())
                        for p in emb.itertuples()]
print(emb.head(6))
```

| Ponto | Embarques | Chamados a até 500 m |
|---|---|---|
| **Broad St / W 27th St** | **4.617** | **0** |
| E 4th St / Cherry St | 4.191 | 90 |
| Hamilton Ave / Wert St | 778 | 2 |
| McCallie Ave / Magnolia St | 711 | 27 |
| E 4th St / Lindsay St | 650 | 70 |
| E 3rd St / Hampton St | 623 | 8 |

O mapa tem outros vazios: o rio, a serra, a curva sem casas ao norte. Todos se explicam, e por nenhum deles passa gente à noite. Este é o único lugar onde **milhares de pessoas** esperam ônibus no escuro e ninguém nunca ligou para a polícia. Victor Halloran diz por quê. A segurança dele cuida do pátio "e de tudo em volta, da rodovia até o riacho. O que acontece ali, meus homens resolvem."

É a resposta do enigma de Edna Marsh. **Todo lugar por onde passa gente reclama de alguma coisa. Ela nunca atendeu ninguém do paraíso** porque o lugar sem queixa nenhuma não é o paraíso: é o lugar onde alguém decide que a queixa não sai dali.

**3. Quem ficou a pé e voltou para contar.** Seis pessoas ligaram para falar de uma caminhonete branca de luz amarela, ou de quem a dirigia. Elas dizem o dia e o lugar do jeito delas:

| Quem | "Quando" | Data | "Onde" |
|---|---|---|---|
| Olivia Tran | noite de Halloween | 31/10/2024 | "no fim da linha" |
| Ben Castellano | véspera de Ação de Graças | 27/11/2024 | "o quiosque já estava fechado" |
| Ruth Ann Mabry | o domingo em que se adianta o relógio | 09/03/2025 | |
| Jerome Fields | domingo de Páscoa | 20/04/2025 | "contêiner empilhado atrás de mim" |
| Priya Raman | 12 de junho | 12/06/2025 | |
| Kayla Brooks | véspera do 4 de julho | 03/07/2025 | |

As **seis datas** estão entre as 43 noites em que o 6 perdeu o 9. E nas seis a folha do Halloran Yards mostra o caminhão saindo entre 23h46 e 23h51. O guincho de Cal Dugan, também branco e de luz amarela, estava na garagem em três delas.

**E as linhas no mapa.** Ligue o lugar onde cada um foi visto ao lugar onde foi achado. As linhas de Marcus, Hannah, Denise e Peter passam a cerca de 90, 140, 310 e 340 metros daquele ponto. As de Carol e Dennis passam a mais de 1,7 quilômetro. É o desenho que faz qualquer um levantar da cadeira, e **vale menos do que parece**: trocando os pares entre si, 2 das 24 combinações passam tão perto quanto. As linhas dizem **onde olhar**. Quem prova são os cartões, os horários e o vazio.

---

## Pergunta 4: os álibis

**Resposta:** o de Walter se sustenta. O de Neal, não. É o mesmo fato que faz as duas coisas.

**O fato que não está nos dados.** A divisa entre o fuso do Leste e o Central corre pelo limite oeste do condado de Hamilton ([49 CFR § 71.5](https://www.law.cornell.edu/cfr/text/49/71.5)). Chattanooga fica a leste. **Kimball, Jasper e Nashville ficam a oeste, e lá é sempre uma hora mais cedo.** A máquina da loja imprime a hora da loja.

**Quem avisou.** Os depoimentos têm três rachaduras, e qualquer uma basta:

- **Monica Okafor** leu a mensagem da irmã às **22h46**, em Nashville. Só que Denise embarcou às **22h55**, e a mensagem diz que ela **já tinha** ficado a pé. Uma mensagem não chega antes de acontecer. Com o fuso, são 23h46: quatro minutos depois de o ônibus chegar.
- **Patty Rowe** reclama que o investigador "marcou de me ligar às oito e ligou às sete".
- **Neal Hargrove** diz que às 23h58 pagava a conta em Kimball, a 27 milhas. A própria folha dele diz que saiu do pátio às **23h50**.

### Walter Boone, noite de 21 de fevereiro de 2025

O recibo do Nickajack Diner diz `02/21/2025 10:58 PM`. Paul Renner leu 22h58, somou trinta e cinco minutos de estrada e concluiu que "sobra tempo".

| Hora daqui | O que aconteceu | Fonte |
|---|---|---|
| 23h09 | Hannah embarca no 6 | `validacoes` |
| 23h39 | o 6 chega ao fim da linha; o 9 saiu às 23h37 | `ultimas_viagens` |
| **23h44** | "arrumei carona, me espera acordada" | Brianna Cole |
| 23h52 | o caminhão sai do pátio | `saidas_veiculos` |
| **23h58** | **Walter paga a conta em Kimball** | recibo, com o fuso |

Para estar com Hannah às 23h44 e pagar em Kimball às 23h58, ele precisaria fazer 27 milhas em 14 minutos: **mais de 110 milhas por hora**, do portão até a banqueta. E a Patty diz que ele estava lá desde as nove e meia, hora dela.

São duas evidências que não dependem uma da outra: uma máquina de cartão e uma pessoa.

### Neal Hargrove, noite de 15 de maio de 2025

O recibo do Interstate Travel Stop diz `05/15/2025 11:58 PM`. Lido do jeito errado, é um álibi perfeito: a essa hora Denise estava a pé havia dezesseis minutos, e ele, a 27 milhas dali.

| Hora daqui | O que aconteceu | Fonte |
|---|---|---|
| 22h55 | Denise embarca no 6 | `validacoes` |
| 23h42 | o 6 chega; o 9 saiu às 23h36 | `ultimas_viagens` |
| 23h46 | "Fiquei a pé de novo. Arrumei carona" | Monica, com o fuso |
| pouco depois | "ouvi um motor pegar" | Curtis Bell |
| **23h50** | **o caminhão sai do pátio, com Neal** | `saidas_veiculos` |
| **0h58** | **Neal paga a conta em Kimball** | recibo, com o fuso |
| 1h34 | o caminhão volta, com 56,3 milhas a mais | `saidas_veiculos` |

Ele saiu às 23h50 e pagou às 0h58: **68 minutos** para uma viagem de trinta e cinco. O recibo que ele guardou "para o imposto" não diz onde ele estava. Diz que falta meia hora.

### Quem mais tinha álibi

- **Otis Grady.** A folha de 19 de agosto tem o nome dele, e o caminhão saiu às 23h47. Mas ele estava no hospital: recibo da cafeteria às 23h51 e do estacionamento, com entrada às 19h36 e saída às 2h14. A folha já vem impressa, e ninguém trocou o nome.
- **Cal Dugan**, o do guincho branco. O caderno dele mostra um serviço em andamento nas quatro noites, entre as 23h40 e a meia-noite. É a palavra dele em papel, e sozinha não basta. O que o afasta é o resto: ele roda igual nas noites boas e nas ruins, não estava na rua em várias das noites dos relatos, e nada o liga à guarita de onde saiu o cartão.
- **A caminhonete do parque** nunca rodou depois das 22h30.
- **Grant Sewell.** O recibo das 21h52 desmente o "não saí mais", mas só para a noite de Dennis.

---

## Pergunta 5: o nome

**Resposta:** Neal Hargrove, para Marcus, Hannah, Denise e Peter.

### As provas

**1. O caminhão sai logo depois de cada conexão perdida.** Na folha do Halloran Yards, a ronda comum tem de 1,2 a 1,8 milha. Nas quatro noites houve uma saída a mais:

```sql
SELECT saida, volta, motorista, motivo,
       round(hodometro_volta - hodometro_saida, 1) AS milhas
FROM saidas_veiculos
WHERE empresa = 'Halloran Yards' AND time(saida) BETWEEN '23:40' AND '23:59'
ORDER BY saida;
```

| Noite | O 6 chegou | O caminhão saiu | Voltou | Milhas | Ida e volta por rua até onde o corpo foi achado |
|---|---|---|---|---|---|
| Marcus | 23h40 | 23h49 | 0h36 | 7,2 | 7,1 |
| Hannah | 23h39 | 23h52 | 0h28 | 3,6 | 3,5 |
| Denise | 23h42 | 23h50 | 1h34 | 56,3 | 56,1, passando por Kimball |
| Peter | 23h38 | 23h47 | 0h28 | 5,1 | 5,0 |

A última coluna foi medida nas ruas do OpenStreetMap. Qualquer serviço de mapas dá um valor parecido. Em linha reta dá menos, e é o piso: o hodômetro nunca pode ficar abaixo dela.

**Agora o normal.** Saídas entre 23h40 e meia-noite aconteceram em **16 das 43** noites de conexão perdida, e em **2 das outras 506**. O caminhão não sai nessa hora por rotina. Sai quando fica gente a pé. E só com um vigia: nas 13 noites em que era outro que estava de serviço, ele não saiu nenhuma vez.

A janela não foi escolhida a dedo. Conte só as saídas longas, de mais de duas milhas:

| Janela | Nas 43 noites de conexão perdida | Nas outras 506 |
|---|---|---|
| 23h40 a 23h59 | 11 | 2 |
| 23h35 a 23h59 | 11 | 3 |
| 22h30 a 1h | 11 | 4 |

**E o hodômetro não é "velho".** Neal alega isso na entrevista. No mesmo caminhão, com os mesmos números, **2.196 rondas** deram de 1,2 a 1,8 milha. Um hodômetro com defeito erraria em qualquer noite.

**2. O cartão de Hannah.** Oito dias depois da morte dela, o 3864-4993 volta a ser usado: **22 vezes**, de 1º a 28 de março, sempre no 9, sempre naquele ponto. Exatamente nesses dias, o cartão 3068-5634, um dos mais assíduos do ponto, para. É a June. Ela conta que ganhou um cartão da **caixa da guarita**, "no primeiro sábado de março". É o dia **1º**, o mesmo do primeiro embarque, e a folha diz quem estava de serviço: N. Hargrove. O corpo de Hannah só seria achado no dia 9.

**3. O álibi que se desfaz**, na pergunta 4.

**4. A noite que não tem o nome dele.** Em 19 de agosto a folha diz O. Grady. Só que dois recibos o põem no hospital nessa noite, e o depoimento diz por quê: em agosto ele virou avô. A folha já vem impressa com o nome da escala. Quem estava no caminhão? O combustível daquela noite, às 22h19, foi pago com a **senha de N. Hargrove**. Nas outras oito notas, a senha é sempre de quem está na folha.

**5. O que ele disse.** "Depois das onze não passa mais ninguém aqui, o ponto fica vazio." Em 43 noites, em dezoito meses, sobrou gente naquela calçada. Na entrevista, Otis fala disso como de uma coisa que todo mundo sabe. E duas pessoas que não se conhecem, Olivia e Ruth Ann, ouviram do homem da caminhonete quase a mesma frase: **a esta hora não passa mais ninguém**.

### O que enfraquece, e tem que estar escrito

- **Ninguém o viu com nenhum dos quatro.** Curtis Bell ouviu um motor.
- **As caronas existiram, e quase todas acabaram bem.** Das 16 saídas em noite de conexão perdida, 12 não têm morte nenhuma. Em cinco ele voltou em minutos, e são as noites de quem ligou para a linha de denúncias. Em sete ele foi longe. Uma dessas é a de Priya Raman, que chegou em casa e o defende. A saída do caminhão, sozinha, não acusa ninguém. É a soma que pesa.
- **O hodômetro mede o caminhão**, não o motorista. E mede milhas, não o caminho.
- **A carona que ele admite não explica dois deles.** Apertado na entrevista, Neal fala em "uma senhora ou uma moça sozinha". Marcus e Peter eram homens. Para eles, só há os registros.
- **A força não é a mesma nas quatro mortes.** Escreva isso, porque é o que o promotor vai perguntar:

| Morte | O que há daquela noite, além da conexão perdida | Força |
|---|---|---|
| Hannah | saída longa, e o cartão que saiu da guarita | a maior |
| Denise | saída longa, e o álibi que se desfaz | grande |
| Peter | saída longa, a senha e a folha com outro nome | grande |
| Marcus | só a saída longa | a menor: depende da semelhança com as outras |

- **A caixa de charutos** ficava ao alcance de mais gente. Um cartão perdido pode ter sido só achado na calçada.
- **Não há motivo** nos registros. Não invente um.
- **Não há prova física.** O caminhão existe, e precisa de perícia antes de alguém lavá-lo.

### O que pode ser dito na sexta-feira

| Pode | Não pode |
|---|---|
| Quatro mortes têm ligação entre si, e a polícia sabe onde as vítimas foram abordadas | "Seis vítimas de um assassino em série" |
| Quem ficou a pé à noite na Broad com a 27th, em qualquer data, deve ligar | O nome de Walter Boone, a não ser para dizer que os registros o excluem da noite de Hannah Boyd |
| A cidade vai segurar o último 9 até o 6 chegar | O nome de Neal Hargrove, antes de o promotor decidir |
| | O cartão do ônibus: só quem fez sabe que ele falta |

O que deve acontecer **antes** das câmeras: pedir a apreensão do caminhão, da caixa de charutos e das folhas originais, e pedir com urgência os registros de telefone. E adiar a coletiva, se for preciso.

Repare na última linha do quadro. O erro do jornal sobre os relógios mostrou o que acontece quando um detalhe vaza: alguém o copia. O detalhe verdadeiro, desta vez, ninguém publicou.

### O que dizer a cada família

- **A Keisha Tillery, a Brianna Cole, a Monica Okafor e a Ingrid Lindqvist:** que a polícia sabe onde ele, ou ela, desceu do ônibus, que horas eram, e que não foi descuido. Ficaram a pé porque um ônibus saiu na hora, e entraram no carro de alguém que parecia estar trabalhando.
- **A Robert Whitfield:** que ninguém fez mal à Carol. Ela viu o sol se pôr. O relógio tinha mudado naquela madrugada.
- **A Kelly Rourke:** que a morte do pai não é uma da lista. É um caso próprio, e merece a própria investigação. Ainda não o nome de ninguém.

---

## Onde cada ferramenta trabalha

**SQL** faz as duas perguntas que ninguém fez: quem entrou no 6 e **não** entrou no 9 (`NOT EXISTS`), e em que noites um chegou depois que o outro saiu (a tabela juntada com ela mesma).

**Python** desenha os três mapas (corpos e objetos, chamados e embarques, as seis linhas), mede distâncias e sorteia noites. As linhas:

```python
visto = pd.DataFrame({
    "caso": ["V1", "V2", "V3", "V4", "V5", "V6"],
    "lugar": ["Hospital St. Brendan", "Estacionamento de Cravens", "Ducky Wash & Dry", "Edifício Corwin",
              "Hotel Marlow", "Rourke & Sewell Ferramentas"],
}).merge(pd.read_sql("SELECT lugar, latitude AS lat1, longitude AS lon1 FROM lugares", conexao))
seis = visto.merge(vit)

ax = abre_mapa()
for s in seis.itertuples():
    serie = s.caso in ("V1", "V3", "V4", "V5")
    ax.plot([s.lon1, s.longitude], [s.lat1, s.latitude], color="#f47230" if serie else "#666666",
            linestyle="-" if serie else ":")
ax.scatter(emb.loc[0, "longitude"], emb.loc[0, "latitude"], s=160, color="#191919", zorder=4)
plt.show()
```

A hora dos recibos, com o fuso:

```python
rec = pd.read_sql("SELECT * FROM recibos", conexao)
rec["aqui"] = pd.to_datetime(rec["impresso"], format="%m/%d/%Y %I:%M %p")
central = rec["cidade"].isin(["Kimball, TN", "Jasper, TN"])
rec.loc[central, "aqui"] += pd.Timedelta(hours=1)
print(rec.loc[rec["recibo"].isin(["R04", "R11"]), ["pessoa", "cidade", "impresso", "aqui"]])
```

**Power BI ou Tableau** põe o vazio na mão de quem clica. Os dois arquivos que faltavam no `painel`:

```python
embarques = pd.read_sql("""SELECT v.*, p.nome, p.latitude, p.longitude
                           FROM validacoes v
                           JOIN paradas p ON p.parada = v.parada AND p.linha = v.linha""", conexao)
print(len(embarques))                       # 18.879, igual a validacoes
embarques.to_csv("painel/embarques.csv", index=False, encoding="utf-8-sig")

camadas = pd.concat([cham.assign(camada="chamado ao 911"), obj.assign(camada="objeto perdido"),
                     vit.assign(camada="corpo"), emb.assign(camada="ponto de ônibus")])
camadas[["camada", "nome", "latitude", "longitude", "data_hora", "embarques"]].to_csv(
    "painel/camadas.csv", index=False, encoding="utf-8-sig")
```

> Se `embarques` saiu com mais de 18.879 linhas, faltou o `AND p.linha = v.linha`. O ponto da E 4th com a Cherry serve a três linhas, e cada embarque dele entrou três vezes.

As medidas são três cópias da mesma, trocando a tabela. A explicação dela, com um exemplo, está em [socorro/painel.md](socorro/painel.md). **No Power BI:**

```dax
Chamados por perto =
VAR la = SELECTEDVALUE(lugares[latitude])
VAR lo = SELECTEDVALUE(lugares[longitude])
RETURN COUNTROWS(FILTER(chamados, SQRT(((chamados[latitude] - la) * 111) ^ 2 + ((chamados[longitude] - lo) * 111 * COS(RADIANS(la))) ^ 2) <= 0.5)) + 0
```

`Embarques por perto` usa `embarques`, e `Achados por perto` usa `achados_trilha`. O jeito de pôr o mapa na página, com cada tipo de conta, está em [mapa-no-painel.md](mapa-no-painel.md).

**No Tableau,** empilhe os três arquivos em um só:

```python
pontos = pd.concat([pd.read_csv("painel/chamados.csv").assign(camada="chamado"),
                    pd.read_csv("painel/embarques.csv").assign(camada="embarque"),
                    pd.read_csv("painel/achados_trilha.csv").assign(camada="objeto")])
print(len(pontos))                          # 20.519
pontos.to_csv("painel/pontos.csv", index=False, encoding="utf-8-sig")
```

Relacione `lugares` com `pontos` por `1 = 1` e faça três campos, trocando a camada:

```text
SUM(IF [Camada] = "chamado"
    AND DISTANCE(MAKEPOINT([Latitude], [Longitude]),
                 MAKEPOINT([Latitude (Pontos.Csv)], [Longitude (Pontos.Csv)]), 'km') <= 0.5
    THEN 1 ELSE 0 END)
```

**A prova do clique:**

| Pergunta | O que clicar | Resposta |
|---|---|---|
| O gerente do Hotel Marlow | lugar Hotel Marlow; depois, hora de 22 a 3 | **89** chamados, **18** entre 22h e 4h |
| O guarda do parque | lugar Estacionamento de Cravens; depois, `entregue_por` | **24** objetos, **2** do Walter |
| A coordenadora dos ônibus | linha 4, sexta-feira | **532** embarques |
| O xerife | tabela de lugares, pela medida | **Biblioteca do Centro: 97** |

A última pergunta é uma armadilha boa. Para responder, você ordena os lugares do maior para o menor. Se olhar **o outro lado da lista**, há quatro lugares com zero chamados. Dois ficam na serra, onde não há embarque nenhum: Cravens e Sunset Rock. Os outros dois são o Quiosque da June e o Halloran Yards, com **4.617 embarques**. O painel que esconde o zero esconde o caso.

---

## As hipóteses

| Hipótese | Por que é razoável | O que pesa contra |
|---|---|---|
| **Walter Boone matou os seis** | Mora no meio, achou dois, sai no escuro, recibo que "não cobre" | Objetos perdidos fazem a mesma mancha; ele acha 15% de tudo; o recibo, no fuso certo, o exclui da noite de Hannah |
| **Não existe série nenhuma**, só um lugar perigoso | Uma queda foi mesmo uma queda | Quatro noites raras em quatro, quatro cartões sumidos, um deles usado depois |
| **Cal Dugan, o do guincho** | Caminhonete branca, luz amarela, anda à noite | Estava em serviço nas quatro noites, com hora e milha |
| **Otis Grady** | O nome dele está na folha da noite de Peter | Dois recibos no hospital, e a senha do combustível é de Neal |
| **A mesma pessoa matou Dennis** | Mesma encosta, mesma causa, sem relógio | O relógio é um erro do jornal: a série nunca levou relógio nenhum |

---

## O que as entrevistas acrescentam

Nenhuma delas carrega prova. Todas apontam para onde olhar.

| Pessoa | O que ela entrega | Onde confirmar |
|---|---|---|
| **Walter Boone** | O enigma do restaurante: "é o único restaurante do mundo em que eu chego antes de sair de casa". Sai às 21h55 e chega às 21h30. É o fuso, dito como piada. Que os dois corpos que achou estavam perto da estrada. E que contou a Renner da caminhonete, e ele parou de escrever | `recibos`; `vitimas`, no mapa |
| **Monica Okafor** | Que em Nashville é mais cedo, se perguntarem as horas. Que Denise só entraria no carro de alguém que parecesse **trabalhar** | `validacoes`, `ultimas_viagens` |
| **June Albright** | Que quem escolheu o cartão foi Neal, com a frase "a dona não volta". Que quatro das vítimas eram fregueses do quiosque | `validacoes`, `saidas_veiculos` |
| **Otis Grady** | Que ronda dá uma milha e meia. Que **fica gente a pé** ali, e todo mundo sabe. Que a casa prefere resolver sem ligar para a polícia, e daí o vazio no mapa. Que o hodômetro está bom. Que Neal o cobriu nas terças de agosto | `saidas_veiculos`, `recibos` |
| **Neal Hargrove** | Nada que ele queira dar. Uma mudança de versão sobre as caronas, e "então fui jantar tarde" | `saidas_veiculos`, `recibos` |

A frase que June conta é a mais grave do caso, e é a **palavra de uma pessoa com medo**. Ela não entra na conta das duas evidências. O que entra é o cartão, que foi usado.

Se a sua IA fez Neal confessar, ela saiu do personagem. A folha dele não diz o que ele fez.

---

## O painel

O modelo está em [imagens/painel-modelo.png](imagens/painel-modelo.png). Ele não é o único jeito certo, e é só a imagem da página: no seu, os filtros e a lista de lugares ficam numa faixa no alto.

O que um bom painel desta investigação tem:

- **Um título que afirma.** "O ponto mais movimentado da noite é o único que nunca chamou a polícia" diz alguma coisa. "Mapa de ocorrências" não diz nada.
- **Um mapa com duas camadas que se contradizem**: os chamados e os embarques. O vazio só aparece quando as duas estão juntas.
- **O lugar escolhido, com os três números ao lado**, e o zero à vista.
- **As noites**: 43 de 549, com as quatro marcadas.
- **Nenhum nome acusado.** O modelo mostra lugar, hora e quantidade.

---

## Erros comuns

1. **Ler o mapa como endereço.** Onde um corpo é achado depende de quem procura, de quem passeia e de quem deixou. Não é onde alguém mora.
2. **Aceitar os seis como uma lista.** Quem começou por "o que as seis têm em comum?" não achou nada, porque a pergunta já trazia a resposta errada.
3. **Usar a data da polícia para Peter.** Três noites em seis não chamam a atenção de ninguém.
4. **Separar as mortes pela causa.** A legista avisou.
5. **Ler `10:58 PM` como a hora daqui.** É o erro da força-tarefa, e ele inocenta um e acusa o outro, ao contrário.
6. **Descobrir o fuso e só usá-lo em Walter.** O mesmo fato tem que valer para todo mundo.
7. **Usar as linhas do mapa como prova.** Elas são bonitas, e 2 das 24 combinações fazem igual.
8. **Contar as caronas como crimes.** Doze saídas do caminhão terminaram sem morte.
9. **Juntar `validacoes` com `paradas` só pelo código**, e triplicar os embarques do centro.
10. **Entregar Grant Sewell como assassino de Dennis.** O recibo e a frase bastam para abrir uma investigação. Não bastam para fechá-la.

---

## O que este caso ensina

1. **Todo mapa é um mapa de quem marcou os pontos.** O de corpos é o de quem caminha. O de chamados é o de quem telefona. O que falta em um deles também é informação.
2. **Uma testemunha certa pode levar a uma data errada.** O porteiro disse a verdade. Quem copiou é que não perguntou de que lado da meia-noite ele estava.
3. **O mesmo fato inocenta e acusa.** Um fuso horário tirou Walter da lista e tirou o chão de Neal. Quem procura fatos só para um lado acha metade.
4. **O detalhe falso também é pista.** O relógio que nunca foi levado separou a sexta morte das outras.
5. **O fim humano.** Por dezoito meses, uma pessoa escreveu memorandos pedindo cinco minutos de tolerância para o último ônibus. Se alguém os tivesse lido, não haveria caso.

Walter Boone continua andando às seis da manhã. Na semana seguinte, alguém deixou uma luva na porta dele, com um bilhete: *achei, e lembrei do senhor*.
