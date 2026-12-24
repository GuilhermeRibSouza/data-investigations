# Gabarito do Caso 04

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

As consultas abaixo são um caminho possível. Se a sua é diferente e chega ao mesmo resultado, ela também está certa.

## Missão 1: a cena

```sql
SELECT a.horario, f.nome, a.quantidade
FROM alteracoes AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
WHERE a.ingrediente = 'sal'
ORDER BY a.horario;
```

| horario | nome | quantidade |
|---|---|---|
| 2026-08-03 09:14 | Mirtes Azevedo | 25 |
| 2026-08-05 11:20 | Lia Monteiro | 22 |
| 2026-08-07 16:05 | Mirtes Azevedo | 20 |
| 2026-08-08 06:18 | Mirtes Azevedo | 80 |
| 2026-08-08 06:45 | Jonas Prado | 40 |
| 2026-08-08 07:48 | Lia Monteiro | 40 |

```sql
SELECT horario, quantidade, uso
FROM estoque
WHERE ingrediente = 'sal'
  AND horario = '2026-08-08 07:05';
```

| horario | quantidade | uso |
|---|---|---|
| 2026-08-08 07:05 | -80 | pão de queijo |

A massa levou 80 g de sal.

## Missão 2: a receita das 7h05

```sql
WITH numeradas AS (
    SELECT ingrediente, quantidade, funcionario_id, horario,
           ROW_NUMBER() OVER (PARTITION BY ingrediente ORDER BY horario DESC) AS ordem
    FROM alteracoes
    WHERE horario <= '2026-08-08 07:05'
)
SELECT n.ingrediente, n.quantidade, f.nome, n.horario
FROM numeradas AS n
JOIN funcionarios AS f ON f.id = n.funcionario_id
WHERE n.ordem = 1
ORDER BY n.ingrediente;
```

| ingrediente | quantidade | nome | horario |
|---|---|---|---|
| leite | 1000 | Jonas Prado | 2026-08-08 06:40 |
| polvilho | 2000 | Jonas Prado | 2026-08-08 06:39 |
| queijo | 800 | Jonas Prado | 2026-08-08 06:41 |
| sal | 40 | Jonas Prado | 2026-08-08 06:45 |
| óleo | 240 | Jonas Prado | 2026-08-08 06:43 |

Pelo histórico, a receita pedia 40 g de sal, e a balança mediu 80 g. **As duas fontes não podem estar certas ao mesmo tempo.**

Repare também que essa contradição não combina com a acusação: o valor que Jonas deixou é o correto para uma receita dobrada.

## Missão 3: antes e depois

```sql
WITH comparadas AS (
    SELECT horario, ingrediente, funcionario_id, quantidade,
           LAG(quantidade) OVER (PARTITION BY ingrediente ORDER BY horario) AS anterior
    FROM alteracoes
)
SELECT c.horario, f.nome, c.ingrediente, c.anterior, c.quantidade
FROM comparadas AS c
JOIN funcionarios AS f ON f.id = c.funcionario_id
WHERE c.horario >= '2026-08-08 00:00'
ORDER BY c.horario;
```

| horario | nome | ingrediente | anterior | quantidade |
|---|---|---|---|---|
| 2026-08-08 06:18 | Mirtes Azevedo | sal | 20 | 80 |
| 2026-08-08 06:39 | Jonas Prado | polvilho | 1000 | 2000 |
| 2026-08-08 06:40 | Jonas Prado | leite | 500 | 1000 |
| 2026-08-08 06:41 | Jonas Prado | queijo | 400 | 800 |
| 2026-08-08 06:43 | Jonas Prado | óleo | 120 | 240 |
| 2026-08-08 06:45 | Jonas Prado | sal | 80 | 40 |
| 2026-08-08 07:48 | Lia Monteiro | sal | 40 | 40 |

Todos os outros ingredientes foram dobrados uma vez. O sal, segundo o histórico, foi multiplicado por quatro e depois reduzido à metade. Jonas e Mirtes dizem que **dobraram**, e nenhuma das duas linhas mostra isso.

A última linha é a correção de Lia: ela registrou 40 onde o histórico já mostrava 40.

## Missão 4: a balança é confiável?

```sql
SELECT horario, uso, quantidade,
       SUM(quantidade) OVER (ORDER BY horario) AS saldo
FROM estoque
WHERE ingrediente = 'sal'
ORDER BY horario;
```

| horario | uso | quantidade | saldo |
|---|---|---|---|
| 2026-08-03 08:02 | reposição | 1000 | 1000 |
| 2026-08-03 08:30 | pão francês | -60 | 940 |
| 2026-08-03 13:00 | pão de queijo | -25 | 915 |
| 2026-08-04 05:40 | pão francês | -60 | 855 |
| 2026-08-04 13:00 | pão de queijo | -25 | 830 |
| 2026-08-05 05:40 | pão francês | -60 | 770 |
| 2026-08-05 13:00 | pão de queijo | -22 | 748 |
| 2026-08-06 05:40 | pão francês | -60 | 688 |
| 2026-08-06 13:00 | pão de queijo | -22 | 666 |
| 2026-08-07 05:40 | pão francês | -60 | 606 |
| 2026-08-07 13:00 | pão de queijo | -22 | 584 |
| 2026-08-07 17:00 | pão de queijo | -20 | 564 |
| 2026-08-08 05:40 | pão francês | -60 | 504 |
| 2026-08-08 07:05 | pão de queijo | -80 | 424 |
| 2026-08-08 08:02 | pão de queijo | -40 | 384 |

O saldo final é de 384 g, exatamente o que Lia pesou. Se a massa tivesse levado 40 g, sobrariam 424 g. A balança merece confiança, então o problema deve estar no histórico.

## Missão 5: o tempo não volta

```sql
WITH eventos AS (
    SELECT aparelho_id, sequencia, horario, 'alteração' AS evento FROM alteracoes
    UNION ALL
    SELECT aparelho_id, sequencia, horario, 'alarme' FROM alarmes
),
comparados AS (
    SELECT aparelho_id, sequencia, evento, horario,
           LAG(horario) OVER (PARTITION BY aparelho_id ORDER BY sequencia) AS anterior
    FROM eventos
)
SELECT p.nome, c.sequencia, c.evento, c.anterior, c.horario
FROM comparados AS c
JOIN aparelhos AS p ON p.id = c.aparelho_id
WHERE c.horario < c.anterior;
```

| nome | sequencia | evento | anterior | horario |
|---|---|---|---|---|
| Tablet da cozinha | 13 | alarme | 2026-08-08 07:37 | 2026-08-08 07:30 |

No tablet, o evento 13 veio depois do 12, mas marcou uma hora **menor**. O relógio dele mudou entre os dois. Falta saber qual das horas está errada, a de antes ou a de depois.

## Missão 6: acerte os relógios

```sql
SELECT t.toque, t.sequencia, f.horario AS forno, t.horario AS tablet,
       (strftime('%s', t.horario) - strftime('%s', f.horario)) / 60 AS diferenca_min
FROM alarmes AS t
JOIN alarmes AS f ON f.toque = t.toque AND f.aparelho_id = 3
WHERE t.aparelho_id = 2
ORDER BY t.toque;
```

| toque | sequencia | forno | tablet | diferenca_min |
|---|---|---|---|---|
| 1 | 2 | 2026-08-07 13:30 | 2026-08-07 13:30 | 0 |
| 2 | 4 | 2026-08-07 16:30 | 2026-08-07 16:30 | 0 |
| 3 | 5 | 2026-08-08 05:30 | 2026-08-08 06:17 | 47 |
| 4 | 11 | 2026-08-08 06:10 | 2026-08-08 06:57 | 47 |
| 5 | 12 | 2026-08-08 06:50 | 2026-08-08 07:37 | 47 |
| 6 | 13 | 2026-08-08 07:30 | 2026-08-08 07:30 | 0 |
| 7 | 15 | 2026-08-08 08:10 | 2026-08-08 08:10 | 0 |

O tablet estava certo na sexta, 47 minutos adiantado no começo do sábado e certo de novo às 7h30.

E se o errado fosse o forno? Trocando o tablet pelos outros aparelhos, o computador e a balança concordam com o forno em todos os toques. São três relógios contra um.

## Missão 7: a ordem verdadeira

O erro aparece no tablet do evento 5 ao 12. Só esses registros devem ser corrigidos:

```sql
WITH corrigidas AS (
    SELECT ingrediente, quantidade, funcionario_id,
           CASE WHEN aparelho_id = 2 AND sequencia BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', horario, '-47 minutes')
                ELSE horario
           END AS horario
    FROM alteracoes
),
comparadas AS (
    SELECT horario, funcionario_id, quantidade,
           LAG(quantidade) OVER (ORDER BY horario) AS anterior
    FROM corrigidas
    WHERE ingrediente = 'sal'
)
SELECT c.horario, f.nome, c.anterior, c.quantidade
FROM comparadas AS c
JOIN funcionarios AS f ON f.id = c.funcionario_id
WHERE c.horario >= '2026-08-08 00:00'
ORDER BY c.horario;
```

| horario | nome | anterior | quantidade |
|---|---|---|---|
| 2026-08-08 05:58 | Jonas Prado | 20 | 40 |
| 2026-08-08 06:18 | Mirtes Azevedo | 40 | 80 |
| 2026-08-08 07:48 | Lia Monteiro | 80 | 40 |

Agora a história faz sentido: Jonas dobrou de 20 para 40, e Mirtes dobrou de 40 para 80. Às 7h05, a receita pedia 80 g.

**A armadilha:** quem desconta 47 minutos de todos os registros do tablet move a correção de Lia, das 7h48, para as 7h01. Nesse caso, a massa das 7h05 voltaria a ter 40 g na receita, e a contradição continuaria.

## Missão 8: a prova

```sql
WITH corrigidas AS (
    SELECT ingrediente, quantidade, funcionario_id,
           CASE WHEN aparelho_id = 2 AND sequencia BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', horario, '-47 minutes')
                ELSE horario
           END AS horario
    FROM alteracoes
),
massas AS (
    SELECT e.horario, -e.quantidade AS usado, c.quantidade AS receita,
           ROW_NUMBER() OVER (PARTITION BY e.id ORDER BY c.horario DESC) AS ordem
    FROM estoque AS e
    JOIN corrigidas AS c ON c.ingrediente = 'sal'
                        AND c.horario <= e.horario
    WHERE e.ingrediente = 'sal'
      AND e.uso = 'pão de queijo'
)
SELECT horario, receita, usado, receita - usado AS diferenca
FROM massas
WHERE ordem = 1
ORDER BY horario;
```

| horario | receita | usado | diferenca |
|---|---|---|---|
| 2026-08-03 13:00 | 25 | 25 | 0 |
| 2026-08-04 13:00 | 25 | 25 | 0 |
| 2026-08-05 13:00 | 22 | 22 | 0 |
| 2026-08-06 13:00 | 22 | 22 | 0 |
| 2026-08-07 13:00 | 22 | 22 | 0 |
| 2026-08-07 17:00 | 20 | 20 | 0 |
| 2026-08-08 07:05 | 80 | 80 | 0 |
| 2026-08-08 08:02 | 40 | 40 | 0 |

As oito massas batem. Repetindo a consulta com as outras versões dos horários:

| Horários usados | Massas que não batem |
|---|---|
| Como registrados | 1 (sábado, 7h05) |
| Tablet inteiro com 47 minutos a menos | 1 (sábado, 7h05) |
| Só os eventos 5 a 12 corrigidos | 0 |

## Outro caminho: a prova sem relógio

Dá para provar quem mexeu primeiro sem usar **nenhum** horário corrigido. O mesmo toque do alarme chega a todos os aparelhos no mesmo instante, e o contador mostra se cada alteração veio antes ou depois dele:

```sql
SELECT f.nome, a.quantidade AS sal,
       MAX(CASE WHEN l.sequencia < a.sequencia THEN l.toque END) AS depois_do_toque,
       MIN(CASE WHEN l.sequencia > a.sequencia THEN l.toque END) AS antes_do_toque
FROM alteracoes AS a
JOIN funcionarios AS f ON f.id = a.funcionario_id
JOIN alarmes AS l ON l.aparelho_id = a.aparelho_id
WHERE a.ingrediente = 'sal'
  AND a.horario >= '2026-08-08 00:00'
GROUP BY a.id, f.nome, a.quantidade
ORDER BY depois_do_toque;
```

| nome | sal | depois_do_toque | antes_do_toque |
|---|---|---|---|
| Jonas Prado | 40 | 3 | 4 |
| Mirtes Azevedo | 80 | 4 | 5 |
| Lia Monteiro | 40 | 6 | 7 |

Um `CASE` sem `ELSE` devolve `NULL`, que `MAX` e `MIN` ignoram.

Jonas mexeu no sal **antes** do toque 4, e Mirtes, **depois** dele. A ordem está decidida, mesmo para quem nunca descobriu os 47 minutos. O que esse caminho não dá é a hora exata, só o intervalo.

Ele depende de os contadores estarem completos. Vale conferir que nenhum número falta ou se repete, e é o que acontece nos quatro aparelhos.

## Missão 9: a linha do tempo

```sql
WITH corrigidas AS (
    SELECT ingrediente, quantidade, funcionario_id,
           CASE WHEN aparelho_id = 2 AND sequencia BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', horario, '-47 minutes')
                ELSE horario
           END AS horario
    FROM alteracoes
),
linha AS (
    SELECT horario, 'Alarme do forno, toque ' || toque AS fato
    FROM alarmes
    WHERE aparelho_id = 3
    UNION ALL
    SELECT c.horario, f.nome || ' muda o sal para ' || c.quantidade || ' g'
    FROM corrigidas AS c
    JOIN funcionarios AS f ON f.id = c.funcionario_id
    WHERE c.ingrediente = 'sal'
    UNION ALL
    SELECT horario, 'Massa pesada com ' || (-quantidade) || ' g de sal'
    FROM estoque
    WHERE ingrediente = 'sal'
      AND uso = 'pão de queijo'
)
SELECT horario, fato
FROM linha
WHERE horario >= '2026-08-08 00:00'
ORDER BY horario;
```

| horario | fato |
|---|---|
| 2026-08-08 05:30 | Alarme do forno, toque 3 |
| 2026-08-08 05:58 | Jonas Prado muda o sal para 40 g |
| 2026-08-08 06:10 | Alarme do forno, toque 4 |
| 2026-08-08 06:18 | Mirtes Azevedo muda o sal para 80 g |
| 2026-08-08 06:50 | Alarme do forno, toque 5 |
| 2026-08-08 07:05 | Massa pesada com 80 g de sal |
| 2026-08-08 07:30 | Alarme do forno, toque 6 |
| 2026-08-08 07:48 | Lia Monteiro muda o sal para 40 g |
| 2026-08-08 08:02 | Massa pesada com 40 g de sal |
| 2026-08-08 08:10 | Alarme do forno, toque 7 |

## O que dizem os depoimentos

| Quem | O que os dados mostram |
|---|---|
| Jonas: dobrou a receita "pouco antes das 6h" | **Confirmado** depois da correção: das 5h52 às 5h58. Pelo histórico original, pareceria mentira |
| Mirtes: dobrou o sal "pouco depois do segundo alarme do dia" | **Confirmado:** alarme às 6h10 e alteração às 6h18 |
| Jonas avisou Mirtes? | **Em aberto:** ele diz que sim, ela diz que não, e nenhuma tabela registra conversas |
| Nilo: pesou o que a tela mandava | **Compatível:** nas oito massas, o sal usado é igual ao da receita |
| Nilo: faltou luz na sexta à noite | **Sem registro:** pode explicar o relógio do tablet, mas é só uma hipótese |
| Cida: Jonas recebeu proposta da rival | **Não é evidência.** Ele não nega, e isso não diz nada sobre o sal |

### Cuidado ao contar a história

O ponto em aberto costuma escapar na hora de escrever. Compare:

- ❌ "Mirtes dobrou o sal **sem saber** que ele já estava dobrado."
- ✅ "Mirtes dobrou o sal de novo. **Não sabemos** se o aviso de Jonas chegou até ela."

A primeira frase parece neutra, mas adota a versão de Mirtes e sugere que Jonas mentiu. Releia a sua conclusão e procure palavras como "sem saber", "esqueceu", "fingiu" ou "de propósito". Todas falam do que alguém pensou, e nenhuma tabela registra isso.

## Conclusão modelo

> **O que aconteceu:** a receita foi dobrada para o concurso. Jonas mudou o sal de 20 para 40 g às 5h58. Às 6h18, Mirtes mudou de 40 para 80 g. A massa das 7h05 seguiu a receita e levou o dobro do sal necessário.
>
> **Por que o histórico enganava:** o tablet estava 47 minutos adiantado, então a alteração de Jonas aparecia às 6h45, depois da de Mirtes.
>
> **O que corrigi:** só os eventos 5 a 12 do tablet. Os toques mostram o erro nesse trecho, e o relógio volta no evento 13.
>
> **Como sei que está certo:** com a correção, a receita e o estoque concordam nas oito massas da semana. Com as outras duas versões, não. O saldo do pote confirma a balança.
>
> **Confiança:** alta na ordem dos fatos e nas quantidades. Baixa quanto ao motivo do relógio errado.
>
> **O que os dados não mostram:** se Jonas avisou Mirtes, por que o tablet adiantou, e a intenção de cada um. O que existe é compatível com uma falha de comunicação, e nenhum dado aponta para sabotagem.
>
> **O que mudar:** usar um único relógio para todos os registros, mostrar o valor anterior ao lado do novo e avisar quando alguém alterar algo que acabou de ser alterado.

## Epílogo

A segunda massa saiu a tempo, com 40 g de sal, e a Sete Grãos ficou em segundo lugar. O júri elogiou o "sal na medida", e ninguém na equipe conseguiu segurar o riso.

Jonas recusou a proposta da rival. Quanto ao aviso, ele jura que deu, Mirtes jura que não ouviu, e o forno estava ligado. Desde então, há um quadro na cozinha com uma única pergunta: "Já dobrou?"

## O que levar deste caso

- **O registro mais recente pode não ser o último fato.** O horário depende do relógio que o marcou.
- **Contradição é pista.** Quando duas fontes confiáveis discordam, procure o que está entre elas.
- **Meça o erro antes de corrigir.** Descubra o tamanho dele, onde começa e onde termina.
- **Um evento em comum vale mais que um relógio.** O alarme ordenou os fatos sem depender da hora de ninguém.
- **Corrigir demais também é errar.** Descontar 47 minutos de tudo criaria uma nova história falsa.
- **Teste a correção em dados que você não usou para criá-la.** As oito massas da semana valem mais do que uma só.
