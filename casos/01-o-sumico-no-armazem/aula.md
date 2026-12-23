# Aula do Caso 01: aprenda SQL investigando

Esta aula é para quem nunca usou SQL. Você aprende um comando, treina com dados que não entregam pistas e depois o usa em uma missão do caso.

Se você já conhece SQL e quer só o desafio, vá direto ao [guia do caso](README.md).

**Como estudar:**
- Deixe esta aula e o [guia do caso](README.md) abertos lado a lado. As missões completas e as dicas estão no guia.
- Digite as consultas em vez de copiar. Errar e corrigir faz parte.
- Anote suas suspeitas. Mudar de ideia é um bom sinal.
- Não abra o `gabarito.md` nem o `gerar_banco.py` antes do fim: os dois contam o final.

## Etapa 0: preparação

Leia a história e siga a parte "Como começar" do [guia do caso](README.md). Volte para cá com o `caso01.db` aberto.

Um banco de dados guarda informações em **tabelas**. Cada **linha** é um registro, e cada **coluna** é um tipo de informação. Em `funcionarios`, cada linha é uma pessoa, e as colunas são `id`, `nome` e `cargo`.

O `id` é um número que identifica cada linha. Ele será importante na Etapa 2.

SQL é a linguagem que usamos para fazer perguntas ao banco. Cada pergunta se chama **consulta**.

> **Pergunta de investigador:** leia a lista de tabelas no guia. Que perguntas elas podem responder? E quais ficariam sem resposta?

## Etapa 1: a cena

### Escolher colunas e ordenar

```sql
SELECT cargo, nome
FROM funcionarios
ORDER BY cargo
LIMIT 3;
```

| cargo | nome |
|---|---|
| Analista de RH | Sônia Leal |
| Auxiliar de limpeza | Neide Barbosa |
| Compradora | Helena Prado |

- `SELECT` diz quais colunas você quer. Um `*` traz todas.
- `FROM` diz de qual tabela.
- `ORDER BY` ordena o resultado. Para a ordem inversa, acrescente `DESC`.
- `LIMIT` mostra só as primeiras linhas.
- O ponto e vírgula encerra a consulta.

**Treino 1.** Em `turnos`, mostre `funcionario_id`, `inicio` e `fim` dos três turnos que começaram primeiro.

<details>
<summary>Ver resposta</summary>

```sql
SELECT funcionario_id, inicio, fim
FROM turnos
ORDER BY inicio
LIMIT 3;
```

O primeiro turno começa em 09/03, às 06:00.
</details>

**Agora no caso:** faça a **Missão 1**.

### Filtrar linhas

`WHERE` mantém só as linhas que atendem a uma condição:

```sql
SELECT nome, cargo
FROM funcionarios
WHERE cargo = 'Conferente';
```

| nome | cargo |
|---|---|
| Caio Menezes | Conferente |
| Lívia Sampaio | Conferente |

Textos ficam entre aspas simples, e o `=` exige o texto exato. Para procurar só um trecho, use `LIKE`. O `%` significa "qualquer coisa aqui":

```sql
SELECT nome, cargo
FROM funcionarios
WHERE cargo LIKE '%técnico%';
```

| nome | cargo |
|---|---|
| Tiago Nunes | Técnico de TI |

**Treino 2.** Encontre os porteiros usando `LIKE` e apenas o trecho `port`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT nome, cargo
FROM funcionarios
WHERE cargo LIKE '%port%';
```

São duas pessoas: Jorge e Osvaldo.
</details>

### Quando o campo está vazio

`NULL` significa que **não há informação** naquele campo. Não é zero nem um texto em branco. Você vai encontrar um `NULL` na próxima missão.

**Agora no caso:** faça a **Missão 2**. O resultado deve ter uma linha.

> **Pergunta de investigador:** "não há registro" quer dizer o mesmo que "não aconteceu"?

## Etapa 2: as versões

Muitas tabelas guardam só o número da pessoa, em `funcionario_id`. O nome está em `funcionarios`. `JOIN` une as duas:

```sql
SELECT f.nome, t.inicio, t.fim
FROM turnos AS t
JOIN funcionarios AS f ON f.id = t.funcionario_id
ORDER BY t.inicio
LIMIT 3;
```

| nome | inicio | fim |
|---|---|---|
| Jorge Antunes | 2026-03-09 06:00 | 2026-03-09 18:00 |
| Marta Figueiredo | 2026-03-09 07:00 | 2026-03-09 16:00 |
| Bruno Tavares | 2026-03-09 07:00 | 2026-03-09 16:00 |

- `AS t` e `AS f` criam apelidos, para não repetir o nome da tabela.
- `ON` diz como as linhas se encontram: o `id` da pessoa é igual ao `funcionario_id` do turno.
- `f.nome` significa "a coluna `nome` da tabela com apelido `f`".

**Treino 3.** Mostre o início e o fim de todos os turnos de Helena Prado, com o nome dela em cada linha.

<details>
<summary>Ver resposta</summary>

```sql
SELECT f.nome, t.inicio, t.fim
FROM turnos AS t
JOIN funcionarios AS f ON f.id = t.funcionario_id
WHERE f.nome = 'Helena Prado'
ORDER BY t.inicio;
```

São cinco turnos, um por dia.
</details>

**Agora no caso:** faça a **Missão 3**. São sete depoimentos. Anote o último momento em que a caixa foi vista e a hora em que a falta foi notada.

> **Pergunta de investigador:** em cada depoimento, o que a pessoa viu e o que é impressão dela?

## Etapa 3: o suspeito

`AND` exige que todas as condições sejam verdadeiras. `BETWEEN` filtra um intervalo, incluindo o começo e o fim:

```sql
SELECT funcionario_id, direcao, horario
FROM acessos
WHERE local = 'Portaria'
  AND horario BETWEEN '2026-03-10 06:00' AND '2026-03-10 07:30'
ORDER BY horario;
```

| funcionario_id | direcao | horario |
|---|---|---|
| 9 | saida | 2026-03-10 06:04 |
| 4 | entrada | 2026-03-10 06:55 |
| 1 | entrada | 2026-03-10 06:57 |
| 2 | entrada | 2026-03-10 07:00 |

Comparar datas assim funciona porque elas estão no formato ano, mês, dia e hora.

**Treino 4.** Quem **entrou** na Doca no dia 10 de março? Mostre o nome e o horário.

<details>
<summary>Ver resposta</summary>

```sql
SELECT f.nome, a.horario
FROM acessos AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
WHERE a.local = 'Doca'
  AND a.direcao = 'entrada'
  AND a.horario BETWEEN '2026-03-10 00:00' AND '2026-03-10 23:59'
ORDER BY a.horario;
```

A consulta deve trazer cinco linhas.
</details>

**Agora no caso:** faça a **Missão 4**, com os dois horários que você anotou. O resultado deve ter cinco linhas.

Pare e escreva: quem é o seu principal suspeito, e por quê?

Depois, faça a **Missão 5**.

> **Pergunta de investigador:** que outra explicação caberia para o que você acabou de ver? Sua suspeita ficou mais forte ou mais fraca?

## Etapa 4: o silêncio

Às vezes, uma contagem mostra mais do que uma lista. `COUNT(*)` conta linhas, e `GROUP BY` faz uma contagem para cada grupo:

```sql
SELECT local, COUNT(*) AS registros
FROM acessos
WHERE horario BETWEEN '2026-03-10 00:00' AND '2026-03-10 23:59'
GROUP BY local
ORDER BY local;
```

| local | registros |
|---|---|
| Depósito | 18 |
| Doca | 10 |
| Escritório | 30 |
| Portaria | 24 |
| Refeitório | 28 |
| Sala de Manutenção | 4 |

Para agrupar por dia ou filtrar por hora, extraia essa parte do horário:

| Função | Resultado para `'2026-03-10 14:35'` |
|---|---|
| `date(horario)` | `2026-03-10` |
| `strftime('%H', horario)` | `14` |

O resultado de `strftime` é um texto, então compare com aspas: `= '14'`.

**Treino 5.** Conte os registros da Portaria em cada dia.

<details>
<summary>Ver resposta</summary>

```sql
SELECT date(horario) AS dia, COUNT(*) AS registros
FROM acessos
WHERE local = 'Portaria'
GROUP BY dia
ORDER BY dia;
```

O dia 13 tem bem menos registros. O motivo é simples: os dados foram extraídos às 9h da manhã. Antes de interpretar um número, veja que período ele cobre.
</details>

**Agora no caso:** faça a **Missão 6**. Compare os dias que aparecem com os dias que você esperava ver.

> **Pergunta de investigador:** volte à lista da Missão 4. Ela está completa?

## Etapa 5: a reconstrução

### Quem estava lá em determinado momento?

Um turno inclui um momento quando começa antes dele e termina depois. `<=` significa "menor ou igual", e `>=`, "maior ou igual":

```sql
SELECT f.nome, t.inicio, t.fim
FROM turnos AS t
JOIN funcionarios AS f ON f.id = t.funcionario_id
WHERE t.inicio <= '2026-03-10 06:30'
  AND t.fim >= '2026-03-10 06:30';
```

| nome | inicio | fim |
|---|---|---|
| Jorge Antunes | 2026-03-10 06:00 | 2026-03-10 18:00 |

Para um período inteiro, compare `inicio` com o começo do período e `fim` com o final.

**Treino 6.** Quem estava em turno no dia 10 de março, às 15h?

<details>
<summary>Ver resposta</summary>

```sql
SELECT f.nome, t.inicio, t.fim
FROM turnos AS t
JOIN funcionarios AS f ON f.id = t.funcionario_id
WHERE t.inicio <= '2026-03-10 15:00'
  AND t.fim >= '2026-03-10 15:00'
ORDER BY f.nome;
```

São dez pessoas.
</details>

**Agora no caso:** faça a **Missão 7** com o período que você descobriu na Missão 6. Para os deslocamentos, olhe toda a faixa das 22h e todos os locais.

Monte uma linha do tempo com o que encontrou, incluindo os chamados.

### Isso é incomum?

Só dá para chamar algo de estranho quando se conhece o normal. Compare a mesma pessoa e o mesmo lugar em vários dias.

**Treino 7.** Quantas vezes por dia Rita Camargo entrou no Depósito nos dias 9, 10 e 11?

<details>
<summary>Ver resposta</summary>

```sql
SELECT date(a.horario) AS dia, COUNT(*) AS visitas
FROM acessos AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
WHERE f.nome = 'Rita Camargo'
  AND a.local = 'Depósito'
  AND a.direcao = 'entrada'
  AND a.horario BETWEEN '2026-03-09 00:00' AND '2026-03-11 23:59'
GROUP BY dia
ORDER BY dia;
```

| dia | visitas |
|---|---|
| 2026-03-09 | 3 |
| 2026-03-10 | 3 |
| 2026-03-11 | 3 |
</details>

**Agora no caso:** faça a **Missão 8**.

> **Pergunta de investigador:** o que você encontrou foge da rotina? Existe um motivo inocente para isso?

## Etapa 6: a última peça

`IN` aceita vários valores de uma vez:

```sql
SELECT nome, cargo
FROM funcionarios
WHERE cargo IN ('Compradora', 'Coordenadora')
ORDER BY nome;
```

| nome | cargo |
|---|---|
| Helena Prado | Compradora |
| Marta Figueiredo | Coordenadora |

Para encontrar campos vazios, use `IS NULL`. Para os preenchidos, `IS NOT NULL`. Escrever `= NULL` não dá erro, mas também não encontra nada.

**Treino 8.** Quantos chamados ainda não foram fechados? Use `COUNT(*)`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT COUNT(*) AS abertos
FROM chamados
WHERE fechado_em IS NULL;
```

São dois.
</details>

**Agora no caso:** faça a **Missão 9**. O resultado deve ter uma linha.

> **Pergunta de investigador:** suas pistas provam o que aconteceu ou apenas sugerem?

## Etapa 7: o veredito

Copie o modelo de conclusão do [guia do caso](README.md) e responda com as suas palavras. Antes de terminar, confira se você:

- [ ] disse quem provavelmente moveu a caixa e por quê;
- [ ] apresentou pelo menos três evidências, cada uma com a sua consulta;
- [ ] explicou por que o primeiro suspeito parecia culpado;
- [ ] separou o que os dados mostram do que você deduziu;
- [ ] citou pelo menos uma coisa que os dados não provam;
- [ ] propôs um próximo passo antes de acusar alguém.

Tudo marcado? Abra o [gabarito comentado](gabarito.md) e descubra o final da história.

## Resumo dos comandos

| Para | Use |
|---|---|
| Escolher colunas de uma tabela | `SELECT ... FROM ...` |
| Filtrar linhas | `WHERE` |
| Procurar um trecho de texto | `LIKE '%trecho%'` |
| Combinar condições | `AND` |
| Filtrar um intervalo | `BETWEEN ... AND ...` |
| Aceitar vários valores | `IN (..., ...)` |
| Achar campos vazios | `IS NULL` |
| Unir tabelas | `JOIN ... ON ...` |
| Contar por grupo | `COUNT(*)` com `GROUP BY` |
| Ordenar e limitar | `ORDER BY` e `LIMIT` |
