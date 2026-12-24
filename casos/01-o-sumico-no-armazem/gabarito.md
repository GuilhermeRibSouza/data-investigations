# Gabarito do Caso 01

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

As consultas abaixo são um caminho possível. Se a sua é diferente e chega ao mesmo resultado, ela também está certa.

## Missão 1: conheça a equipe

```sql
SELECT nome, cargo
FROM funcionarios
ORDER BY nome;
```

São 12 pessoas.

## Missão 2: encontre a cafeteira

```sql
SELECT *
FROM entregas
WHERE descricao LIKE '%cafeteira%';
```

Ela chegou em 12/03 às 15:40, pesa 9,4 kg e foi para a prateleira P-07. O campo `retirado_em` está `NULL`: **ninguém registrou a retirada**. Isso é diferente de "ninguém retirou".

## Missão 3: ouça os envolvidos

```sql
SELECT f.nome, f.cargo, d.texto
FROM depoimentos AS d
JOIN funcionarios AS f ON f.id = d.funcionario_id;
```

São sete depoimentos. Lívia viu a caixa até 18:08, e Marta notou a falta às 07:30. Osvaldo viu Caio sair com uma caixa, e Caio não quis dizer o que era.

## Missão 4: quem entrou no Depósito?

```sql
SELECT f.nome, a.horario
FROM acessos AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
WHERE a.local = 'Depósito'
  AND a.direcao = 'entrada'
  AND a.horario BETWEEN '2026-03-12 18:08' AND '2026-03-13 07:30'
ORDER BY a.horario;
```

| nome | horario |
|---|---|
| Rita Camargo | 2026-03-12 19:02 |
| Caio Menezes | 2026-03-12 20:10 |
| Rita Camargo | 2026-03-12 21:15 |
| Caio Menezes | 2026-03-12 23:05 |
| Marta Figueiredo | 2026-03-13 07:30 |

Caio foi o último a entrar antes de Marta, e saiu do prédio com uma caixa. Parece resolvido, mas ainda falta testar essa hipótese.

## Missão 5: o que havia na caixa de Caio?

```sql
SELECT e.descricao, e.peso_kg, e.prateleira, e.retirado_em
FROM entregas AS e
JOIN funcionarios AS f ON f.id = e.destinatario_id
WHERE f.nome = 'Caio Menezes';
```

Um kit de crochê para iniciantes, de 0,8 kg, retirado às 23:09, durante a visita dele ao Depósito (23:05 a 23:12). Existe uma explicação inocente para a caixa, e ela combina com alguém que a leva "debaixo do braço". Uma cafeteira de 9,4 kg combinaria bem menos.

## Missão 6: procure o silêncio

```sql
SELECT date(horario) AS dia, COUNT(*) AS registros
FROM acessos
WHERE local = 'Depósito'
  AND strftime('%H', horario) = '22'
GROUP BY dia
ORDER BY dia;
```

| dia | registros |
|---|---|
| 2026-03-09 | 4 |
| 2026-03-10 | 4 |
| 2026-03-11 | 4 |

O dia 12 nem aparece: `GROUP BY` só mostra grupos que têm linhas. Ausências precisam ser procuradas de propósito.

```sql
SELECT descricao, aberto_em, fechado_em
FROM chamados
WHERE local = 'Depósito'
ORDER BY aberto_em;
```

Das 22:10 às 22:50 o leitor ficou fora do ar, com a porta abrindo sem registro. **A lista da Missão 4 estava incompleta.** No mesmo período, Neide relatou uma goteira sobre as prateleiras P-06 a P-08.

## Missão 7: onde estava cada um?

Quem tinha turno cobrindo toda a falha:

```sql
SELECT f.nome, f.cargo, t.inicio, t.fim
FROM turnos AS t
JOIN funcionarios AS f ON f.id = t.funcionario_id
WHERE t.inicio <= '2026-03-12 22:10'
  AND t.fim >= '2026-03-12 22:50'
ORDER BY f.nome;
```

São Caio, Neide, Osvaldo e Tiago. Agora, os registros da faixa das 22h:

```sql
SELECT f.nome, a.local, a.direcao, a.horario
FROM acessos AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
WHERE a.horario BETWEEN '2026-03-12 22:00' AND '2026-03-12 22:59'
ORDER BY a.horario;
```

| nome | local | direcao | horario |
|---|---|---|---|
| Rita Camargo | Portaria | saida | 2026-03-12 22:02 |
| Caio Menezes | Refeitório | entrada | 2026-03-12 22:05 |
| Tiago Nunes | Escritório | entrada | 2026-03-12 22:12 |
| Neide Barbosa | Sala de Manutenção | entrada | 2026-03-12 22:33 |
| Neide Barbosa | Sala de Manutenção | saida | 2026-03-12 22:41 |
| Tiago Nunes | Escritório | saida | 2026-03-12 22:48 |
| Caio Menezes | Refeitório | saida | 2026-03-12 22:52 |

Segundo os registros, Caio estava no Refeitório durante toda a falha, e Tiago, no Escritório em quase toda ela. Osvaldo não tem registros internos, então os dados não dizem se ele deixou a portaria. Neide esteve na Sala de Manutenção logo depois de relatar a goteira.

## Missão 8: isso é normal?

```sql
SELECT date(horario) AS dia, COUNT(*) AS visitas
FROM acessos
WHERE funcionario_id = 8
  AND local = 'Sala de Manutenção'
  AND direcao = 'entrada'
GROUP BY dia
ORDER BY dia;
```

| dia | visitas |
|---|---|
| 2026-03-09 | 2 |
| 2026-03-10 | 2 |
| 2026-03-11 | 2 |
| 2026-03-12 | 3 |

Neide costuma ir à sala no começo e no fim do turno. Na noite do caso houve uma visita extra, às 22:33.

**Pista extra:** a rotina dela no Depósito também ajuda.

```sql
SELECT date(horario) AS dia, time(horario) AS entrada
FROM acessos
WHERE funcionario_id = 8
  AND local = 'Depósito'
  AND direcao = 'entrada'
ORDER BY horario;
```

| dia | entrada |
|---|---|
| 2026-03-09 | 22:14:00 |
| 2026-03-10 | 22:12:00 |
| 2026-03-11 | 22:13:00 |

Nas três noites anteriores, Neide entrou no Depósito por volta das 22:15. No dia 12 não há registro, mas a falha do leitor cobre justamente esse horário, e foi ela quem abriu o chamado da goteira às 22:18. É provável que estivesse lá, como de costume.

## Missão 9: o que estava embaixo da goteira?

```sql
SELECT descricao, prateleira, recebido_em
FROM entregas
WHERE prateleira IN ('P-06', 'P-07', 'P-08')
  AND retirado_em IS NULL;
```

Só a cafeteira. Lembre que `NULL` se compara com `IS NULL`, e não com `= NULL`.

## Conclusão modelo

> **O que provavelmente aconteceu:** não houve furto. Neide encontrou uma goteira sobre a P-07 e levou a caixa para a Sala de Manutenção, para que não molhasse. Como a caixa não tinha identificação, ela não sabia que era a cafeteira.
>
> **Evidências:** o chamado da goteira às 22:18; o costume dela de entrar no Depósito por volta das 22:15; a visita fora da rotina à Sala de Manutenção às 22:33; a cafeteira como único item pendente nas prateleiras atingidas; o depoimento de Neide, que viu "caixa de papelão".
>
> **Confiança:** média para alta. As pistas se encaixam, mas são indiretas.
>
> **O que os dados não mostram:** nenhum registro diz que Neide carregou a caixa. O leitor estava desligado, e Osvaldo não pode ser descartado só pelos acessos. O kit de crochê explica a caixa de Caio, mas não prova o que havia dentro dela.
>
> **Próximo passo:** perguntar a Neide sobre a caixa e olhar a Sala de Manutenção, antes de acusar alguém.

## Epílogo

A cafeteira estava na Sala de Manutenção, sequinha, atrás dos baldes. Neide tinha deixado um bilhete na prateleira, mas a umidade soltou a fita e ele caiu atrás da P-07.

Marta serviu o primeiro café para Neide. Caio, aliviado, contou que estava aprendendo crochê para fazer um presente e tinha vergonha de falar. Na semana seguinte, a cafeteira ganhou uma capinha.

## O que levar deste caso

- **O último registro não aponta o culpado.** Ele só mostra o último evento que o sistema conseguiu ver.
- **Falta de registro não é falta de acontecimento.** Antes de confiar em uma lista, pergunte se ela está completa.
- **Compare com o normal.** A visita das 22:33 só chama atenção porque conhecemos a rotina.
- **Separe fato de interpretação.** "Neide entrou na sala às 22:33" é fato. "Neide levou a caixa" é hipótese.
