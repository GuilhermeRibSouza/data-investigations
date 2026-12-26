# Gabarito do Caso 22: O mapa dos ausentes

> Leia depois de tentar. Se você está travado numa parte só, leia só a parte dela: cada seção começa pela resposta curta.

## A resposta, em cinco linhas

1. **O que o xerife vai dizer.** Nenhuma das três afirmações fica de pé. São **quatro** mortes ligadas, uma queda e um crime à parte. O mapa mostra onde as pessoas caminham, e não onde mora alguém. E Walter Boone jantava em outro fuso horário quando Hannah Boyd escreveu a última mensagem.
2. **A última noite.** Marcus Tillery, Hannah Boyd, Denise Okafor e Peter Lindqvist pegaram o último ônibus da linha 6 em noites em que ele chegou depois de o último 9 sair. Isso acontece em **43 de 549 noites**. Quatro em quatro, por acaso, é uma chance em **30 mil**. Os quatro ficaram a pé na **Broad St com a W 27th St**.
3. **O lugar.** Perto daquele ponto há 34 chamados ao 911 de dia. Das nove e meia da noite às seis da manhã, **nenhum**. É o horário do vigia do pátio ao lado.
4. **O nome.** As provas apontam para **Neal Hargrove**, vigia da noite do Halloran Yards. Quem conta não é a folha do caminhão, que parece limpa nas quatro noites. É o **hodômetro**.
5. **Os dados.** Um relógio que não voltou a hora, um código que mudou, linhas repetidas, cartões trocados, chegadas em branco e viagens que ninguém anotou. Cada um desses defeitos, sozinho, esconde uma parte da resposta ou acusa a pessoa errada.

---

## Pergunta 4: os dados

Ela é a última da lista e a primeira a resolver. Quem deixou para o fim refez tudo.

| Defeito | Como aparece | O que fazer | O que sairia errado |
|---|---|---|---|
| **O relógio da linha 6** não voltou a hora em 3 de novembro de 2024. Ficou adiantado até 9 de março de 2025, quando o horário de verão recomeçou e ele voltou a estar certo | Gente que embarca no 6 **depois** de ele ter chegado ao fim da linha, em 121 das 126 noites daquele inverno e em nenhuma outra | Tirar uma hora desses embarques | Hannah parece embarcar à 0h09, depois da própria mensagem. E, no inverno inteiro, parece que ninguém troca do 6 para o 9 |
| **O código da linha mudou** em 1º de julho de 2025: `6` virou `06` | A junção com `paradas` perde 3.481 linhas, sem dar erro | Tirar o zero da frente | A última noite de Peter some do banco |
| **Linhas repetidas** em `validacoes` | 295 linhas iguais a outra em tudo | Contar uma vez só | Embarques a mais no painel |
| **Cartões trocados** | Um cartão para, e dias depois outro começa no mesmo ponto, na mesma viagem, nos mesmos dias da semana | Tratar os dois como a mesma pessoa | Peter parece ter sumido em março. E quatro passageiros vivos parecem vítimas |
| **Chegadas em branco** em `ultimas_viagens` | 44 linhas, 12 delas da linha 6. Uma é a da noite de Marcus | Descobrir a chegada por outro caminho | Marcus fica fora da série |
| **Saídas que ninguém anotou** | O hodômetro de uma saída não começa onde o da anterior acabou | Medir as milhas entre duas leituras, e não as saídas escritas | O caminhão parece parado na noite de Marcus |
| **A mesma palavra escrita de vários jeitos**: `ronda`, `Ronda`, `ronda ` com espaço; `C. Dugan`, `Dugan`, `Cal D.` | `GROUP BY` devolve grupos demais | Padronizar antes de contar | Contagens pela metade |
| **A data de Peter**, em `vitimas` | O porteiro falou em "meia-noite de quarta-feira, dia 20", e a polícia anotou dia 20 | Usar **terça, 19 de agosto** | Três noites raras em vez de quatro |

Os recibos **não** estão errados. Eles trazem a hora do lugar onde foram impressos, e isso é outra história, contada mais adiante.

**Como se descobre o relógio.** Pergunte se alguém entrou no ônibus depois de ele ter acabado:

```sql
SELECT strftime('%Y-%m', u.noite) AS mes, count(DISTINCT u.noite) AS noites_impossiveis
FROM ultimas_viagens u
JOIN validacoes v ON ltrim(v.linha, '0') = '6' AND date(v.data_hora, '-6 hours') = u.noite
WHERE u.linha = '6'
  AND v.data_hora > u.noite || ' ' || u.chegada_real
GROUP BY mes;
```

São **121 noites**, todas entre 3 de novembro e 8 de março. São as duas datas em que o relógio americano muda, e a diferença é de uma hora exata. Não é atraso de ônibus: é a máquina.

**A tabela limpa**, usada daqui em diante:

```python
conexao.executescript("""
CREATE TEMP TABLE toques AS
SELECT DISTINCT cartao, ltrim(linha, '0') AS linha, parada,
       CASE WHEN ltrim(linha, '0') = '6'
             AND data_hora >= '2024-11-03 02:00' AND data_hora < '2025-03-09 12:00'
            THEN strftime('%Y-%m-%d %H:%M', data_hora, '-60 minutes')
            ELSE data_hora END AS data_hora
FROM validacoes;
ALTER TABLE toques ADD COLUMN noite TEXT;
UPDATE toques SET noite = date(data_hora, '-6 hours');
""")
print(conexao.execute("SELECT count(*) FROM toques").fetchone()[0])      # 18.995
```

A `noite` desconta seis horas, para que a madrugada fique com o dia em que o turno começou.

---

## Pergunta 2: a última noite

**Resposta:** quatro histórias mudam de rumo no mesmo ponto de ônibus. A de Carol muda em uma trilha, e a de Dennis, em um lugar que os registros não mostram.

### Primeiro, transforme palavras em pontos

Nenhuma tabela diz onde as vítimas foram vistas pela última vez. O registro de desaparecimento traz o endereço de casa. O resto está nos depoimentos:

| Pessoa | Quem viu | Como contou | O que virou |
|---|---|---|---|
| Marcus | Rosa Delgado | "debaixo da baleia", às onze e dez de quarta | Hospital St. Brendan, 14/08/2024, 23h10 |
| Hannah | Earl Simmons | "em frente ao pato de neon", depois das onze de sexta | Ducky Wash & Dry, 21/02/2025, depois das 23h |
| Denise | Tasha Reed | "na porta da velha fábrica de pianos", antes das onze | Edifício Corwin, 15/05/2025, antes das 23h |
| Peter | Samuel Price | saiu "uns quarenta minutos" antes da "meia-noite de quarta-feira, dia 20" | Hotel Marlow, **19**/08/2025, 23h20 |
| Carol | Robert Whitfield, Leon Tate | "aquela pedra virada para o oeste", o carro em Cravens | Sunset Rock, 03/11/2024, à tarde |
| Dennis | Grant Sewell | "fechamos a loja às sete, no sábado" | loja em Brainerd, 27/09/2025, 19h |

O porteiro não mentiu e não errou. A "meia-noite de quarta-feira" é o instante em que a terça acaba. Quarenta minutos antes disso ainda era **terça-feira, dia 19**. A filha confirma, sem saber: na quarta de manhã, no café, ele já não estava. E o cartão também: o último embarque é de 19 de agosto.

### Depois, ache os cartões

As quatro primeiras paradas ficam todas na **linha 6**:

| Pessoa | A pista | Cartões possíveis | O que decide |
|---|---|---|---|
| Marcus | casou no *Juneteenth*, 19 de junho: final **0619** | 2 | só o **6003-0619** embarca no ponto do hospital |
| Hannah | comprado "no primeiro dia de outubro" | 3 | só o **5394-6964** embarca na E 3rd com a N Holly |
| Denise | aniversário três dias depois do 4 de julho: final **0707** | 2 | só o **3659-0707** embarca na Dodson com a Sherman |
| Peter | o hotel dá o cartão | 7 | só dois fazem a viagem dele, um depois do outro: o **5216-2802** para em 11 de março de 2025, e o **6528-9169**, emitido no dia 12, continua dali |

O sétimo cartão do hotel é a pista. Quem procurou só entre os emitidos em 8 de janeiro de 2024 achou um cartão que parou em março, cinco meses antes de Peter sumir.

A rotina dos quatro é a mesma: último 6 até o fim da linha, último 9 para casa. Na última noite, falta a segunda metade:

```sql
SELECT a.cartao, a.data_hora, p.nome
FROM toques a
JOIN paradas p ON p.parada = a.parada AND p.linha = a.linha
WHERE a.linha = '6'
  AND (a.cartao, a.noite) IN (VALUES ('6003-0619', '2024-08-14'), ('5394-6964', '2025-02-21'),
                                     ('3659-0707', '2025-05-15'), ('6528-9169', '2025-08-19'))
  AND NOT EXISTS (SELECT 1 FROM toques n
                  WHERE n.cartao = a.cartao AND n.linha = '9' AND n.noite = a.noite)
ORDER BY a.data_hora;
```

| Cartão | Último embarque no 6 | Onde |
|---|---|---|
| 6003-0619 | 14/08/2024, 23h16 | E 3rd St / Hampton St |
| 5394-6964 | 21/02/2025, 23h09 | E 3rd St / N Holly St |
| 3659-0707 | 15/05/2025, 22h55 | Dodson Ave / Sherman St |
| 6528-9169 | 19/08/2025, 23h22 | E 4th St / Cherry St |

### A noite em que a conexão falha

O 6 acaba no mesmo ponto em que o 9 começa, e o 9 não espera. É disso que Renata Prado fala quando pede "cinco minutos" em três memorandos.

```sql
SELECT seis.noite, seis.chegada_real AS chegou_o_6, nove.saida_real AS saiu_o_9
FROM ultimas_viagens seis
JOIN ultimas_viagens nove ON nove.noite = seis.noite
WHERE seis.linha = '6' AND nove.linha = '9'
  AND seis.chegada_real > nove.saida_real
ORDER BY seis.noite;
```

Saem **41 noites**. Faltam as 12 em que ninguém anotou a chegada, e uma delas é 14 de agosto de 2024, a de Marcus. Os cartões contam o que houve: **23 passageiros** têm o costume de trocar do 6 para o 9. Nas noites boas, trocam em **98%** das vezes. Nas 41 noites perdidas, em **nenhuma das 173**.

```sql
WITH ultimo_6 AS (             -- a última viagem leva uns dois minutos por parada
  SELECT t.cartao, t.noite,
         EXISTS (SELECT 1 FROM toques n WHERE n.cartao = t.cartao AND n.noite = t.noite AND n.linha = '9') AS trocou
  FROM toques t
  JOIN paradas p ON p.parada = t.parada AND p.linha = t.linha
  WHERE t.linha = '6'
    AND t.data_hora >= strftime('%Y-%m-%d %H:%M', t.noite || ' 22:35', '+' || (2 * (p.ordem - 1)) || ' minutes')),
costume AS (SELECT cartao FROM ultimo_6 GROUP BY cartao HAVING sum(trocou) >= 5)
SELECT u.noite, count(*) AS pegaram_o_6, sum(trocou) AS pegaram_o_9
FROM ultimas_viagens u
JOIN ultimo_6 USING (noite)
JOIN costume USING (cartao)
WHERE u.linha = '6' AND u.chegada_real IS NULL
GROUP BY u.noite;
```

Em dez das doze, quase todos pegaram o 9. Em duas, ninguém: **14 de agosto de 2024** e 10 de abril de 2025. Na primeira, Marcus e mais dois entraram no 6, e nenhum no 9. Se fosse uma noite comum, os três falharem juntos seria perto de uma chance em cem mil. São **43 noites em 549**, ou 7,8%, e as quatro estão entre elas:

| Noite | O 6 chegou | O 9 tinha saído |
|---|---|---|
| 14/08/2024, Marcus | *em branco* | 23h36 |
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

Saem **7 em 200 mil**. A conta exata é (43 × 42 × 41 × 40) ÷ (549 × 548 × 547 × 546): uma em **30.337**.

**Existe mais de uma conta certa.** Dá para sortear só entre as noites em que cada um pegou o último 6, e aí sai uma em **21.300**. Dá para descontar o fato de você ter escolhido quatro mortes entre seis, e aí sai perto de uma em duas mil. Todas contam a mesma história. O que não pode faltar é dizer **o que** você sorteou.

### O lugar, que só o mapa mostra

Conte os chamados ao 911 perto de cada ponto e nada chama a atenção: a Broad com a 27th tem 34, como tantos outros. Agora filtre a hora:

```python
cham = pd.read_sql("SELECT * FROM chamados", conexao)
emb = pd.read_sql("""SELECT p.nome, p.latitude, p.longitude, count(*) AS embarques
                     FROM toques t
                     JOIN paradas p ON p.parada = t.parada AND p.linha = t.linha
                     GROUP BY t.parada ORDER BY embarques DESC""", conexao)
hora = cham["data_hora"].str[11:]
noturno = cham[(hora >= "21:30") | (hora < "06:00")]
diurno = cham.drop(noturno.index)

ax = abre_mapa()
ax.scatter(noturno["longitude"], noturno["latitude"], s=9, alpha=0.6, color="#257de0", label="chamado, das 21h30 às 6h")
ax.scatter(emb["longitude"], emb["latitude"], s=emb["embarques"] / 6, alpha=0.6, color="#f47230", label="embarques")
ax.legend(); plt.show()


def por_perto(p, tabela):
    return int((distancia_km(p.latitude, p.longitude, tabela["latitude"], tabela["longitude"]) <= 0.5).sum())


emb["de_dia"] = [por_perto(p, diurno) for p in emb.itertuples()]
emb["de_noite"] = [por_perto(p, noturno) for p in emb.itertuples()]
print(emb.head(6))
```

| Ponto | Embarques | Chamados de dia | Das 21h30 às 6h |
|---|---|---|---|
| **Broad St / W 27th St** | **4.627** | 34 | **0** |
| E 4th St / Cherry St | 4.501 | 83 | 29 |
| E 3rd St / Oneal St | 595 | 12 | 6 |
| Hamilton Ave / Wert St | 585 | 4 | 0 |
| E 3rd St / Siskin Dr | 555 | 25 | 14 |
| Market St / Frazier Ave | 474 | 15 | 10 |

O mapa tem outros vazios à noite, e a pergunta é se são **surpresa**. Na cidade, 31% dos chamados são desse horário. A Hamilton com a Wert também tem zero, mas com 4 de dia isso acontece por acaso em 23% das vezes. Com 34 de dia, a chance de não haver nenhum à noite é de **4 em um milhão**.

É a resposta de Edna Marsh: ninguém liga do paraíso. Um lugar que reclama de dia e emudece à noite é um lugar onde, à noite, alguém decide que a queixa não sai dali. O último chamado da tarde é das 21h24, e o primeiro da manhã, das 6h12. **"Das nove e meia da noite às seis"**, disse Neal Hargrove, sobre o turno dele. "A segurança é nossa", disse o dono do pátio.

Três caminhos que não dependem um do outro chegam ao mesmo lugar: os cartões, a planilha das viagens e o silêncio do 911.

**E as linhas no mapa.** Ligue o lugar onde cada um foi visto ao lugar onde foi achado. As de Marcus, Hannah, Denise e Peter passam a cerca de 90, 140, 310 e 340 metros do ponto. As de Carol e Dennis, a mais de 1,7 quilômetro. É o desenho mais bonito do caso, e **vale menos do que parece**: trocando os pares entre si, 2 das 24 combinações passam tão perto quanto. As linhas dizem onde olhar.

### Quem ficou a pé e voltou para contar

Sete pessoas ligaram para falar de uma caminhonete branca, ou de quem a dirigia. Elas dizem a data do jeito delas:

| Quem | "Quando" | Data | O 6 perdeu o 9? | O caminhão do pátio andou entre as rondas? |
|---|---|---|---|---|
| Olivia Tran | noite de Halloween | 31/10/2024 | sim | 0,4 milha, anotada |
| Ben Castellano | véspera de Ação de Graças | 27/11/2024 | sim | 0,5, **sem anotação** |
| Ruth Ann Mabry | o domingo em que se adianta o relógio | 09/03/2025 | sim | 0,4, **sem anotação** |
| Jerome Fields | domingo de Páscoa | 20/04/2025 | sim | 0,9, anotada |
| Priya Raman | 12 de junho | 12/06/2025 | sim | **7,9**, **sem anotação** |
| Kayla Brooks | véspera do 4 de julho | 03/07/2025 | sim | 0,3, **sem anotação** |
| **Dale Purvis** | domingo do Super Bowl | 09/02/2025 | **não** | **0,0** |

Seis batem com os registros. O de Dale não: naquela noite o 6 chegou na hora e o caminhão não saiu do lugar. "Eu tinha bebido", ele avisou. Pode ter acontecido em outra data. **Não use**, e diga por quê. O guincho saiu às 23h45 daquele domingo, e quem não conferiu a data ganhou de presente uma testemunha contra a pessoa errada.

### As seis noites, com o grau de certeza

| Pessoa | O que os registros mostram | Certeza |
|---|---|---|
| **Marcus**, 14/08/2024 | Embarca no 6 às 23h16, no ponto do hospital | provado |
| | O 6 perdeu o 9 | **provável**: a chegada está em branco, mas os outros dois que sempre trocam também não pegaram o 9 |
| | Desceu na Broad com a 27th | provável: era o caminho de todo dia |
| **Hannah**, 21/02/2025 | Embarca às **23h09**, na E 3rd com a N Holly; o 6 chega às 23h39, e o 9 saíra às 23h37 | provado |
| | Às 23h44 escreve que arrumou carona | provado pela mensagem |
| | O cartão continua em uso, no mesmo ponto, de 1º a 28 de março | provado |
| **Denise**, 15/05/2025 | Embarca às 22h55; o 6 chega às 23h42, e o 9 saíra às 23h36 | provado |
| | Às **23h46** daqui escreve que ficou a pé e arrumou carona | provado: a irmã leu 22h46 em Nashville, onde é uma hora mais cedo |
| **Peter**, 19/08/2025 | Embarca às 23h22, na E 4th com a Cherry; o 6 chega às 23h38, e o 9 saíra às 23h36 | provado |
| | Alguém ofereceu carona | **não dá para saber**: não há mensagem nem testemunha |
| **Carol**, 03/11/2024 | Tíquete às 16h41, última foto às 17h38, escuro antes de chegar ao carro | provado |
| | Caiu sozinha | provável |
| **Dennis**, 27/09/2025 | Loja fechada às 19h, picape na loja | provado |
| | O que houve entre as 19h e o corpo | **não dá para saber** |

---

## Pergunta 1: o que o xerife vai dizer

**Resposta:** as três afirmações caem, cada uma por um motivo diferente.

### Primeira: as seis foram mortas pela mesma pessoa

São quatro. Além da noite rara e do ponto, elas têm em comum:

- **O cartão sumiu.** `pertences` é tudo o que estava com cada um. Marcus tinha o cordão com o crachá, e o cartão "sempre junto" não estava nele. Nenhum dos quatro tinha o cartão do ônibus. Carteira, dinheiro e celular ficaram. O jornal nunca publicou isso.
- **A sola limpa.** Está na lista, item por item, e ninguém comentou. Quem anda até ali chega com barro, como a bota de Carol.
- **Uma carona**, em duas mensagens: a de Hannah e a de Denise.

A causa da morte **não** serve para separar, e a legista avisou: "é falta de resposta".

**Carol Ann Whitfield caiu.** Era um domingo à tarde, o cartão do ônibus estava na carteira, a bota tinha barro, e havia "só as pegadas dela". O que aconteceu está no calendário. Carol fazia tudo pelo relógio: "senta lá até as seis em ponto e às sete está no carro, ainda com luz". No sábado, 2 de novembro de 2024, o sol se pôs às **18h45**. No domingo o horário de verão acabou, e ele se pôs às **17h44**. O mesmo passeio, no mesmo horário, terminava no escuro. A pedra fica a 2,6 quilômetros do carro, por uma trilha estreita, e o corpo estava no caminho de volta. Os registros sustentam uma queda. Não provam que foi só isso, e a palavra final é da legista.

**Dennis Rourke foi morto por outra mão.** Um sábado, às sete da noite, longe da linha 6, um homem que "nunca entrou" em um ônibus, numa noite em que o 6 chegou na hora. O que parece ligá-lo à série é o relógio que faltava. Só que **a série nunca teve relógio nenhum**: Hannah, Denise e Peter estavam com os deles no pulso, e Marcus "nunca usou". Quem disse que os relógios foram levados foi o jornal, em **8 de junho de 2025**, com uma fonte só. Quem matou Dennis quis que parecesse o mesmo homem, e aprendeu com a reportagem.

Grant Sewell, o sócio, repete a frase do jornal: "levou o relógio do Dennis, como levou o dos outros". Diz que foi direto para casa às sete e não saiu mais. Um recibo do **Posto Scenic**, aos pés da montanha, foi impresso às **21h52** daquela noite, com o cartão dele. E pelo contrato ele ficava com a loja inteira. Isso é **suspeita**, e forte. Não é prova: metade da cidade leu o mesmo jornal. Ray Colley, que confessou tudo por telefone, também falou dos relógios, e estava internado em Knoxville quando Hannah morreu.

### Segunda: o mapa mostra onde essa pessoa mora

O centro dos seis pontos cai a uns **80 metros** da casa de Walter. A conta está certa, e a frase, errada. Ponha no mesmo mapa os 240 objetos perdidos que alguém achou e entregou no posto do parque, e sorteie seis deles muitas vezes:

```python
vit = pd.read_sql("SELECT * FROM vitimas", conexao)
obj = pd.read_sql("SELECT * FROM achados_trilha", conexao)
casa = pd.read_sql("SELECT * FROM lugares WHERE lugar = 'Casa de Walter Boone'", conexao).iloc[0]

ax = abre_mapa(quadro=[-85.365, -85.315, 34.985, 35.028])
ax.scatter(obj["longitude"], obj["latitude"], s=14, alpha=0.6, color="#257de0", label="objeto perdido")
ax.scatter(vit["longitude"], vit["latitude"], s=120, color="#f47230", edgecolor="white", label="corpo")
ax.scatter(casa["longitude"], casa["latitude"], s=120, marker="s", color="#191919", label="casa do Walter")
ax.legend(); plt.show()

encosta = obj[obj["latitude"] < 35.03]                      # 216 dos 240; os outros são de um parque ao norte
perto = 0
for n in range(5000):
    seis = encosta.sample(6, random_state=n)
    perto += distancia_km(seis["latitude"].mean(), seis["longitude"].mean(),
                          casa["latitude"], casa["longitude"]) < 0.5
print(perto / 5000)
```

Em **44%** dos sorteios, seis luvas "acusam" o Walter a menos de 500 metros. Cair a menos de 100, como os corpos, é mais raro, uns 2%. Mas "menos de 100" foi escolhido **depois** de ver o resultado, e a encosta inteira cabe em três quilômetros. O centro de qualquer coisa achada ali cai perto da casa de quem mora no meio dela.

### Terceira: ela é Walter Boone

- **"Ele achou dois dos corpos."** Achou também **36 dos 240 objetos**, 15% de tudo, sempre cedo de manhã. Com 15% de chance em cada, achar dois ou mais de seis acontece em mais de uma a cada cinco vezes.
- **"Cinco das seis vítimas moravam a poucos minutos dele."** Quatro delas moravam na **linha 9**. É a única pista boa do memorando, lida ao contrário.
- **"Sobra tempo."** Não sobra. O recibo diz `02/21/2025 10:58 PM`, e foi impresso em Kimball. A divisa entre o fuso do Leste e o Central corre pelo limite oeste do condado de Hamilton ([49 CFR § 71.5](https://www.law.cornell.edu/cfr/text/49/71.5)). Chattanooga fica a leste. **Kimball, Jasper e Nashville ficam a oeste, e lá é sempre uma hora mais cedo.** Walter pagou a conta às **23h58** daqui, catorze minutos depois da mensagem de Hannah, a 27 milhas dela. Precisaria ir a mais de **110 milhas por hora**. Patty Rowe diz que ele estava lá desde antes.

**Quem avisou do fuso.** Só um depoimento tem a rachadura: Monica Okafor leu às **22h46** que a irmã *já tinha* ficado a pé, e o cartão de Denise embarcou no 6 às **22h55**. Uma mensagem não chega antes de acontecer. O recibo de Neal tem outra: a folha diz que ele saiu às 23h50, e o papel, que às 23h58 pagava a conta a 27 milhas dali.

> **Cuidado com as duas horas trocadas.** O embarque de Hannah também aparece uma hora fora do lugar, e por outro motivo: ali é a máquina do ônibus. Quem descobriu um dos dois e aplicou a mesma explicação ao outro errou um deles.

**O que mudaria a resposta:** uma prova de que a máquina do Nickajack Diner estava errada, ou de que outra pessoa pagou com o cartão dele. Os outros cinco recibos de sexta, todos entre 22h49 e 22h55, dizem que a máquina e o hábito são os mesmos.

---

## Pergunta 3: a sexta-feira

**Resposta:** Neal Hargrove, para Marcus, Hannah, Denise e Peter, com forças diferentes em cada uma. Não é um nome para a televisão.

### A folha é limpa. O hodômetro, não

Leia só a folha do Halloran Yards nas quatro noites:

| Noite | O que está escrito | O que parece |
|---|---|---|
| Marcus | nenhuma saída entre 22h24 e 0h52 | o caminhão ficou parado |
| Hannah | ronda das **23h41** à 0h06, 1,5 milha, com N. Hargrove | ele rondava o pátio quando ela escreveu, às 23h44 |
| Denise | "jantar", das 23h50 à 1h34, e um recibo de Kimball às **11:58 PM** | ele estava a 27 milhas dali |
| Peter | uma ronda longa, com o nome de **O. Grady** | era outro vigia |

Cada linha inocenta. Só que o hodômetro é uma conta contínua, e o escritório a compara "com a gasolina todo mês". Quem não anota uma viagem não consegue desfazer as milhas. Meça o que o caminhão andou entre a ronda das dez da noite e a da meia-noite e meia, **esteja escrito ou não**:

```sql
WITH folha AS (
  SELECT date(saida, '-12 hours') AS noite, saida, hodometro_saida, hodometro_volta
  FROM saidas_veiculos WHERE veiculo = 'HY-2'),
antes AS (SELECT noite, max(hodometro_volta) AS marca FROM folha
          WHERE saida < noite || ' 23:10' GROUP BY noite),
depois AS (SELECT noite, min(hodometro_saida) AS marca FROM folha
           WHERE saida >= date(noite, '+1 day') || ' 00:20' GROUP BY noite)
SELECT noite, round(depois.marca - antes.marca, 1) AS milhas
FROM antes JOIN depois USING (noite)
WHERE depois.marca - antes.marca > 2
ORDER BY noite;
```

| Noite | Milhas | Na folha | Sem anotação | Ida e volta, por rua, até onde o corpo foi achado |
|---|---|---|---|---|
| Marcus | 7,2 | 0 | **7,2** | 7,1 |
| Hannah | 5,1 | 1,5, a ronda | **3,6** | 3,5 |
| Denise | 56,3 | 56,3 | 0 | 56,1, passando por Kimball |
| Peter | 5,1 | 5,1 | 0 | 5,0 |

A última coluna foi medida nas ruas do OpenStreetMap, e qualquer serviço de mapas dá um valor parecido. A ronda da noite de Hannah existiu. **Depois dela**, entre 0h06 e 0h58, o caminhão andou mais 3,6 milhas que ninguém escreveu.

### Com que frequência isso acontece?

É a pergunta que separa uma pista de um susto. Nas noites comuns, o caminhão anda entre 0 e 0,2 milha nesse intervalo em 88% das vezes: são manobras. Uma ronda a mais, ou uma ronda que alguém esqueceu de anotar, dá de 1,2 a 1,8.

| Milhas entre as duas rondas | Nas 43 noites de conexão perdida | Nas outras 506 |
|---|---|---|
| mais de 2 | **12** | 8 |
| de 0,3 a 1 | **5** | 0 |

Em 16 noites não dá para medir, porque falta uma das rondas. Duas das noites da primeira linha, uma de cada lado, são de Otis e se explicam: em 27 de maio de 2024 e 28 de abril de 2025 faltam **duas** rondas na folha, e duas rondas dele dão o que falta. Sobram **11** noites de conexão perdida e **7** das outras. É 26% contra 1,4%.

**E só com um vigia.** Em quinze das 43 noites a folha traz outro nome. Tirando a de 19 de agosto, o caminhão não fez nenhuma viagem longa nelas.

Repare no que essa tabela também diz: **das 16 noites, 12 não têm morte nenhuma**. Em cinco ele andou menos de uma milha, e são cinco das seis noites de quem ligou para contar. Em sete ele foi longe, e uma dessas é a de Priya Raman, que chegou em casa. As milhas baterem com o lugar do corpo também não prova sozinho: em 31 de maio de 2025 ele andou 3,4, o que serviria para a encosta.

### Quem dirigia em 19 de agosto

A folha diz O. Grady. Quatro coisas dizem que não:

1. **Otis estava no hospital.** Cafeteria às 23h51, estacionamento com entrada às 19h36 e saída às 2h14. São dois recibos, de duas máquinas.
2. **A senha.** O combustível daquela noite, às 22h20, foi pago com a senha de **N. Hargrove**. Nas outras dez notas, a senha é sempre de quem está na folha.
3. **O jeito de rondar.** Cada vigia dá a volta do seu jeito, e isso está em mais de duas mil linhas:

```python
fol = pd.read_sql("SELECT * FROM saidas_veiculos WHERE veiculo = 'HY-2'", conexao)
fol["noite"] = (pd.to_datetime(fol["saida"]) - pd.Timedelta(hours=12)).dt.date.astype(str)
fol["milhas"] = fol["hodometro_volta"] - fol["hodometro_saida"]
fol["minutos"] = (pd.to_datetime(fol["volta"]) - pd.to_datetime(fol["saida"])).dt.total_seconds() / 60
rondas = fol[(fol["motivo"].str.strip().str.lower() == "ronda") & fol["milhas"].between(1.1, 1.9)]
print(rondas.groupby("motorista")[["milhas", "minutos"]].mean().round(2))

grady = rondas[rondas["motorista"] == "O. Grady"].groupby("noite")[["milhas", "minutos"]].mean()
print(len(grady), "noites com o nome de Grady")
print(grady.sort_values("minutos", ascending=False).head(5).round(2))
```

   Otis faz 1,35 milha em 19 minutos. Neal faz 1,60 em 23. Nas **156 noites** com o nome de Grady, as três mais longas e mais lentas são **5, 12 e 19 de agosto de 2025**, três terças seguidas. Na folha está um nome, e no caminhão estava o outro.

4. **O cabeçalho vem impresso.** Está em `empresas`: "o escritório imprime o cabeçalho com a escala". O nome na folha diz quem **deveria** estar lá.

### O recibo que era um álibi

O papel do Interstate Travel Stop diz `05/15/2025 11:58 PM`. Com o fuso, é **0h58**.

| Hora daqui | O que aconteceu | Fonte |
|---|---|---|
| 22h55 | Denise embarca no 6 | `validacoes` |
| 23h42 | o 6 chega; o 9 saiu às 23h36 | `ultimas_viagens` |
| 23h46 | "Fiquei a pé de novo. Arrumei carona" | Monica, com o fuso |
| pouco depois | "ouvi um motor pegar" | Curtis Bell |
| **23h50** | **o caminhão sai do pátio** | `saidas_veiculos` |
| **0h58** | **Neal paga a conta em Kimball** | recibo, com o fuso |
| 1h34 | o caminhão volta, com 56,3 milhas a mais | `saidas_veiculos` |

São **68 minutos** para uma viagem de trinta e cinco, e 1,7 milha a mais do que ir e voltar. O recibo não diz onde ele estava. Diz que falta meia hora.

### O cartão de Hannah

Oito dias depois da morte dela, o 5394-6964 volta a ser usado: **23 vezes**, de 1º a 28 de março, sempre no 9, sempre na Broad com a 27th. Nesses mesmos dias, o cartão 5293-4446, de idoso, um dos mais assíduos do ponto, para. É o de June Albright, que vende café naquela calçada e não contou nada disso no depoimento. O corpo só seria achado no dia 9 de março.

O que os registros provam: o cartão ficou **naquela calçada** quando a dona saiu de lá. Quem o entregou a June, só ela pode dizer.

### Quem mais poderia ser

**Cal Dugan, o do guincho, é o rival de verdade.** Caminhonete branca, luz amarela, e nas **quatro noites** o caderno dele tem uma saída entre 23h44 e 23h51. Parece o fim do caso. Três contas o tiram dele:

- **A frequência.** Ele sai entre 23h40 e meia-noite em **194 das 549 noites**, 35% do tempo, porque "à meia-noite os bares esvaziam". Nas noites de conexão perdida sai tanto quanto nas outras. Quatro em quatro é um acaso de uma vez em 65, e não de uma em trinta mil.
- **As milhas.** Da garagem ao ponto, do ponto ao lugar do corpo e de volta, **em linha reta**, é o mínimo que alguém pode rodar:

```python
garagem = pd.read_sql("SELECT * FROM lugares WHERE lugar = 'Dugan Towing'", conexao).iloc[0]
ponto = emb.iloc[0]
saida = {"V1": "2024-08-14 23:46", "V3": "2025-02-21 23:51", "V4": "2025-05-15 23:48", "V5": "2025-08-19 23:44"}
gui = pd.read_sql("SELECT * FROM saidas_veiculos WHERE veiculo = 'DT-1'", conexao).set_index("saida")
for v in vit[vit["caso"].isin(saida)].itertuples():
    volta = [garagem, ponto, v, garagem]
    minimo = sum(distancia_km(a.latitude, a.longitude, b.latitude, b.longitude) for a, b in zip(volta, volta[1:])) / 1.609
    s = gui.loc[saida[v.caso]]
    print(v.nome, "| rodou", round(s["hodometro_volta"] - s["hodometro_saida"], 1), "| mínimo", round(minimo, 1))
```

| Noite | O guincho rodou | O mínimo, em linha reta | Cabe? |
|---|---|---|---|
| Marcus | 11,8 | 7,5 | sim |
| Hannah | 4,3 | 6,6 | **não** |
| Denise | 14,6 | 7,5 | sim |
| Peter | 5,0 | 8,2 | **não** |

- **As lacunas.** O caderno dele também tem falhas em outras noites. Nessas quatro, o hodômetro não pula nenhuma vez. E em cinco das seis noites de quem ligou para contar, o guincho estava na garagem.

**Os outros:**

- **Otis Grady.** O nome dele está na folha da noite de Peter, e ele estava no hospital.
- **A caminhonete do parque** nunca rodou depois das 22h30, e o hodômetro não pulou depois de nenhuma das quatro noites.
- **Walter Boone.** O recibo o exclui da noite de Hannah, e o Buick é azul.

### A melhor defesa de Neal Hargrove

Escrevê-la é parte da resposta. Se ela couber em uma linha, você não olhou direito.

| O que a defesa vai dizer | O que os registros respondem |
|---|---|
| Ninguém o viu com nenhum dos quatro | É verdade. Curtis Bell ouviu um motor |
| Ele dava carona, e quase todas acabaram bem | É verdade: 12 das 16 noites não têm morte nenhuma |
| Na noite de Hannah ele estava em ronda, e está escrito | A ronda acabou à 0h06. Faltam as 3,6 milhas de depois |
| Todo vigia esquece de anotar | Esquece: faltam rondas em muitas noites. Uma ronda dá no máximo 1,8 milha, e não 7,2 |
| O hodômetro é velho | O mesmo hodômetro mediu mais de duas mil rondas de 1,2 a 1,8 milha |
| O guincho também saiu nas quatro noites | Sai em um terço de todas as noites, e em duas delas não rodou o bastante |
| O cartão pode ter sido achado na calçada | Pode. Ele prova o lugar, e não a pessoa |
| Não há motivo, nem prova física | É verdade. Não invente um motivo. O caminhão precisa de perícia |

E a força **não é a mesma** nas quatro mortes. Escreva isso, porque é o que o promotor vai perguntar:

| Morte | O que há daquela noite, além da conexão perdida | Força |
|---|---|---|
| Hannah | 3,6 milhas sem anotação, a mensagem, o cartão que ficou no ponto | a maior |
| Denise | saída quatro minutos depois da mensagem, e o álibi que se desfaz | grande |
| Peter | viagem longa, a senha e as rondas dizem quem dirigia | grande |
| Marcus | 7,2 milhas sem anotação; até a conexão perdida é inferida | a menor: depende da semelhança com as outras |

### O que pode ser dito na televisão

| Pode | Não pode |
|---|---|
| Quatro mortes têm ligação entre si, e a polícia sabe onde as vítimas foram abordadas | "Seis vítimas de um assassino em série" |
| Quem ficou a pé à noite na Broad com a 27th, em qualquer data, deve ligar | O nome de Walter Boone, a não ser para dizer que os registros o excluem da noite de Hannah Boyd |
| A cidade vai segurar o último 9 até o 6 chegar | O nome de Neal Hargrove, antes de o promotor decidir |
| | O cartão do ônibus: só quem fez sabe que ele falta |
| | As milhas: quem lavou uma folha pode lavar um caminhão |

**Antes** das câmeras: pedir a apreensão do caminhão, das folhas originais e dos achados e perdidos da guarita, ouvir June Albright de novo, e pedir com urgência os registros de telefone. E adiar a coletiva, se for preciso.

O erro do jornal sobre os relógios mostrou o que acontece quando um detalhe vaza: alguém o copia. O detalhe verdadeiro, desta vez, ninguém publicou.

### O que dizer a cada família

- **A Keisha Tillery, a Brianna Cole, a Monica Okafor e a Ingrid Lindqvist:** que a polícia sabe onde ele, ou ela, desceu do ônibus, que horas eram, e que não foi descuido. Ficaram a pé porque um ônibus saiu na hora. A Keisha, diga também que essa certeza é um pouco menor no caso do Marcus, e por quê.
- **A Robert Whitfield:** que nada indica que alguém tenha feito mal à Carol. Ela viu o sol se pôr. O relógio tinha mudado naquela madrugada.
- **A Kelly Rourke:** que a morte do pai não é uma da lista. É um caso próprio, e merece a própria investigação. Ainda não o nome de ninguém.

---

## Onde cada ferramenta trabalha

**SQL** limpa os toques, acha quem entrou no 6 e **não** entrou no 9, descobre as duas noites em branco e mede as milhas que ninguém escreveu. Sem ele, a folha do caminhão continua limpa.

**Python** sorteia noites e objetos, compara o jeito de rondar de cada vigia e calcula o mínimo que o guincho teria de rodar.

**Power BI ou Tableau** mostra o que só aparece quando se mexe na hora. Os arquivos do painel saem dos dados **já tratados**:

```python
embarques = pd.read_sql("""SELECT t.*, p.nome, p.latitude, p.longitude
                           FROM toques t
                           JOIN paradas p ON p.parada = t.parada AND p.linha = t.linha""", conexao)
print(len(embarques))                       # 18.995, igual a toques
embarques.to_csv("painel/embarques.csv", index=False, encoding="utf-8-sig")

camadas = pd.concat([cham.assign(camada="chamado ao 911"), obj.assign(camada="objeto perdido"),
                     vit.assign(camada="corpo"), emb.assign(camada="ponto de ônibus")])
camadas[["camada", "nome", "latitude", "longitude", "data_hora", "embarques"]].to_csv(
    "painel/camadas.csv", index=False, encoding="utf-8-sig")
```

> Se `embarques` saiu com 15.809 linhas, a junção perdeu tudo o que veio depois de 1º de julho de 2025, por causa do `06`. Se saiu com mais de 18.995, faltou tirar as repetidas ou o `AND p.linha = t.linha`.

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
print(len(pontos))                          # 21.635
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
| O gerente do Hotel Marlow | lugar Hotel Marlow; depois, hora de 22 a 3 | **112** chamados, **27** entre 22h e 4h |
| O guarda do parque | lugar Estacionamento de Cravens; depois, `entregue_por` | **22** objetos, **1** do Walter |
| A coordenadora dos ônibus | linha 4, sexta-feira | **545** embarques |
| O xerife | tabela de lugares, pela medida | **Biblioteca do Centro: 145** |

Na terceira, 429 é a resposta de quem perdeu o código `04`, e 551, a de quem contou as linhas repetidas.

Na última, filtre a noite, das 22h às 4h, e olhe **o outro lado da lista**. O Quiosque da June e o Halloran Yards têm 34 e 35 chamados no dia inteiro, e **zero** à noite, com 4.627 embarques em volta. Os outros zeros ficam na serra, onde ninguém pega ônibus.

---

## As hipóteses

| Hipótese | Por que é razoável | O que pesa contra |
|---|---|---|
| **Walter Boone matou os seis** | Mora no meio, achou dois, sai no escuro, um recibo que parece deixar tempo | Objetos perdidos fazem a mesma mancha; o recibo, no fuso certo, o exclui da noite de Hannah |
| **Não existe série nenhuma**, só um lugar perigoso | Uma queda foi mesmo uma queda | Quatro noites raras em quatro, quatro cartões sumidos, um deles usado depois |
| **Cal Dugan, o do guincho** | Caminhonete branca, luz amarela, na rua nas quatro noites | Sai em 35% das noites; em duas das quatro não rodou o bastante |
| **Otis Grady** | O nome dele está na folha da noite de Peter | Dois recibos no hospital, a senha e as rondas de Neal |
| **Há mais vítimas** | Oito cartões de quem fazia a baldeação param em noites de conexão perdida | Quatro têm sucessor, com a mesma rotina, dias depois; um é o de Jerome, que comprou um carro; os outros três são de Marcus, Denise e Peter |
| **A mesma pessoa matou Dennis** | Mesma encosta, mesma causa, sem relógio | O relógio é um erro do jornal: a série nunca levou relógio nenhum |

Repare na penúltima lista: **Hannah não está nela**. O cartão dela não parou. Quem procurou só cartões que param achou três vítimas e perdeu a mais importante.

E um deles assusta: o 3300-8478 para em 1º de fevereiro de 2025, noite em que o caminhão andou 5,6 milhas. Dias depois, o 6488-2426 é emitido e faz a mesma viagem, no mesmo ponto. Alguém perdeu o cartão, e não a vida.

---

## O que as entrevistas acrescentam

Nenhuma delas carrega prova. E nenhuma dá nada a quem chega sem um registro na mão.

| Pessoa | O que ela entrega | O que arranca | Onde confirmar |
|---|---|---|---|
| **Walter Boone** | "É o único restaurante do mundo em que eu chego antes de sair de casa." É o fuso, dito como piada | perguntar da viagem, e não do recibo | `recibos` |
| **Monica Okafor** | Que em Nashville é mais cedo. Que Denise só entraria no carro de alguém que parecesse **trabalhar** | mostrar o embarque das 22h55 | `validacoes`, `ultimas_viagens` |
| **June Albright** | Que foi Neal quem escolheu o cartão, com a frase "a dona não volta" | dizer de quem era o cartão que andou no lugar do dela | `validacoes` |
| **Otis Grady** | Que Neal o cobriu em três terças de agosto. Que **fica gente a pé** ali. Que a casa resolve sem ligar para a polícia | mostrar a folha de 19 de agosto | `saidas_veiculos`, `recibos` |
| **Neal Hargrove** | Nada que ele queira dar. Uma mudança de versão sobre as caronas, e "então fui jantar tarde" | as milhas que faltam, ou o fuso do recibo | `saidas_veiculos`, `recibos` |

A frase que June conta é a mais grave do caso, e é a **palavra de uma pessoa com medo**. Ela não entra na conta das duas evidências. O que entra é o cartão, que foi usado.

Se a sua IA fez Neal confessar, ela saiu do personagem. A folha dele não diz o que ele fez.

---

## O painel

O modelo está em [imagens/painel-modelo.png](imagens/painel-modelo.png). Ele não é o único jeito certo, e é só a imagem da página: no seu, os filtros e a lista de lugares ficam numa faixa no alto.

O que um bom painel desta investigação tem:

- **Um título que afirma.** "De dia, este lugar chama a polícia. À noite, nunca" diz alguma coisa. "Mapa de ocorrências" não diz nada.
- **O filtro de hora mudando a história.** O vazio só existe à noite. Se o painel mostra as 24 horas de uma vez, ele esconde a resposta.
- **O lugar escolhido, com os números ao lado**, e o zero à vista.
- **As noites**: 43 de 549, com as quatro marcadas, e a de Marcus diferente das outras, porque foi inferida.
- **Nenhum nome acusado.** O modelo mostra lugar, hora e quantidade.

---

## Erros comuns

1. **Começar a contar antes de limpar.** Quatro das oito linhas do quadro de defeitos mudam o resultado sem dar erro nenhum.
2. **Ler a folha do caminhão e não o hodômetro.** A folha é o que alguém quis contar.
3. **Parar no guincho.** Quatro saídas em quatro noites parece prova, até você perguntar com que frequência ele sai.
4. **Aceitar os seis como uma lista.** Quem começou por "o que as seis têm em comum?" não achou nada, porque a pergunta já trazia a resposta errada.
5. **Usar a data da polícia para Peter**, ou o cartão que ele devolveu em março.
6. **Corrigir a hora de um jeito só.** São duas horas trocadas, por dois motivos: um fuso e uma máquina.
7. **Descobrir o fuso e só usá-lo em Walter.** O mesmo fato tem que valer para todo mundo.
8. **Pôr Dale Purvis na lista** porque o relato combina com os outros. Combina com tudo, menos com os registros.
9. **Contar as caronas como crimes.** Doze das dezesseis noites terminaram sem morte.
10. **Dar às quatro mortes a mesma certeza.** A de Marcus tem menos, e quem escreve isso é mais convincente nas outras três.
11. **Entregar Grant Sewell como assassino de Dennis.** O recibo e a frase bastam para abrir uma investigação. Não bastam para fechá-la.

---

## O que este caso ensina

1. **O registro que alguém escreve e o que uma máquina conta são coisas diferentes.** A folha dizia quatro noites tranquilas. O hodômetro não sabia o que não devia contar.
2. **Dado sujo não avisa.** Um zero na frente de um código apagou quatro meses de uma cidade, e a consulta rodou sem reclamar.
3. **Estranho é uma palavra que pede uma conta.** O guincho estava lá nas quatro noites, e em mais 190.
4. **O mesmo fato inocenta e acusa.** Um fuso horário tirou Walter da lista e tirou o chão de Neal. Quem procura fatos só para um lado acha metade.
5. **O detalhe falso também é pista.** O relógio que nunca foi levado separou a sexta morte das outras.
6. **O fim humano.** Uma pessoa escreveu três memorandos pedindo cinco minutos de tolerância para o último ônibus. Se alguém os tivesse lido, não haveria caso.

Walter Boone continua andando às seis da manhã. Na semana seguinte, alguém deixou uma luva na porta dele, com um bilhete: *achei, e lembrei do senhor*.
