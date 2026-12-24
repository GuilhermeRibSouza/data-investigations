# Gabarito do Caso 03

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

As consultas abaixo são um caminho possível. Se a sua é diferente e chega ao mesmo resultado, ela também está certa.

## Missão 1: leia o relatório

```sql
SELECT p.id, l.titulo, p.leitor, p.retirada
FROM pendencias AS p
JOIN livros AS l ON l.id = p.livro_id
ORDER BY p.id;
```

```sql
SELECT COUNT(*) AS linhas, COUNT(DISTINCT livro_id) AS livros
FROM pendencias;
```

| linhas | livros |
|---|---|
| 14 | 12 |

São 14 pendências, mas só 12 livros. Além disso, uma retirada tem data de setembro de 2026, e a história se passa em junho. O relatório já dá sinais de que há algo errado com ele mesmo.

## Missão 2: encontre os fantasmas

```sql
SELECT DISTINCT '[' || leitor || ']' AS fantasma
FROM caderno
WHERE leitor NOT IN (SELECT nome FROM leitores);
```

| fantasma |
|---|
| `[AURORA LINS]` |
| `[Lins, Aurora]` |
| `[ Aurora Lins]` |
| `[Aurora  Lins]` |

Em `sistema`, a mesma consulta encontra os mesmos quatro nomes. Os colchetes revelam um espaço no começo de um nome e um espaço duplo no meio de outro.

## Missão 3: tire os lençóis

```sql
SELECT DISTINCT
       '[' || leitor || ']' AS original,
       REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins') AS limpo
FROM caderno
WHERE leitor NOT IN (SELECT nome FROM leitores);
```

| original | limpo |
|---|---|
| `[AURORA LINS]` | aurora lins |
| `[Lins, Aurora]` | aurora lins |
| `[ Aurora Lins]` | aurora lins |
| `[Aurora  Lins]` | aurora lins |

Os quatro fantasmas viram um nome só, e ele está no cadastro. Otávio não inventou ninguém: copiou o que estava escrito.

## Missão 4: confira as datas

```sql
SELECT l.titulo, c.data AS no_caderno, p.retirada AS no_relatorio
FROM pendencias AS p
JOIN caderno AS c ON c.livro_id = p.livro_id
                 AND c.leitor = p.leitor
                 AND c.tipo = 'retirada'
JOIN livros AS l ON l.id = p.livro_id
WHERE substr(c.data, 7, 4) || '-' || substr(c.data, 4, 2) || '-' || substr(c.data, 1, 2)
      <> p.retirada
ORDER BY p.id;
```

| titulo | no_caderno | no_relatorio |
|---|---|---|
| Receitas para Dias de Chuva | 04/03/2026 | 2026-04-03 |
| Tardes de Goiabada | 05/03/2026 | 2026-05-03 |
| O Caso do Bolo Desaparecido | 09/03/2026 | 2026-09-03 |

O programa leu `04/03` como 3 de abril, e não como 4 de março. Quando o dia passa de 12, essa troca é impossível, e ele lê a data certa. Por isso, o erro só atinge parte das datas e não gera nenhum aviso.

Com a retirada empurrada para a frente, a devolução parece ter acontecido **antes** dela, e o relatório a ignora.

## Missão 5: junte os dois mundos

```sql
SELECT COUNT(*) AS linhas
FROM (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins') AS leitor,
           telefone
    FROM caderno
    UNION ALL
    SELECT data, tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           telefone
    FROM sistema
) AS movimentos;
```

| linhas |
|---|
| 215 |

## Missão 6: procure os repetidos

Com `UNION`, são 213 linhas: duas a menos. Para ver quais:

```sql
SELECT data, tipo, livro_id, leitor, COUNT(*) AS vezes
FROM (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins') AS leitor,
           telefone
    FROM caderno
    UNION ALL
    SELECT data, tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           telefone
    FROM sistema
) AS movimentos
GROUP BY data, tipo, livro_id, leitor, telefone
HAVING COUNT(*) > 1;
```

| data | tipo | livro_id | leitor | vezes |
|---|---|---|---|---|
| 2026-04-14 | retirada | 31 | aurora lins | 2 |
| 2026-04-16 | retirada | 6 | aurora lins | 2 |

São duas retiradas da semana da troca, anotadas no caderno e no sistema. Isso combina com o que Lúcia contou. Antes da limpeza, a repetição ficava escondida, porque os nomes eram diferentes.

## Missão 7: refaça o relatório

```sql
WITH movimentos AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins') AS leitor,
           telefone
    FROM caderno
    UNION
    SELECT data, tipo, livro_id,
           REPLACE(REPLACE(LOWER(TRIM(leitor)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           telefone
    FROM sistema
),
retiradas AS (
    SELECT * FROM movimentos WHERE tipo = 'retirada'
),
devolucoes AS (
    SELECT * FROM movimentos WHERE tipo = 'devolução'
)
SELECT r.data, l.titulo, r.leitor, r.telefone
FROM retiradas AS r
JOIN livros AS l ON l.id = r.livro_id
LEFT JOIN devolucoes AS d ON d.livro_id = r.livro_id
                         AND d.leitor = r.leitor
                         AND d.data >= r.data
WHERE d.data IS NULL;
```

| data | titulo | leitor | telefone |
|---|---|---|---|
| 2026-05-22 | Fantasmas para Principiantes | aurora lins | 99871-5566 |

De 14 pendências, resta uma. O nome é Aurora Lins, e parece que o caso acabou.

## Missão 8: faça a ligação

```sql
SELECT id, nome, nascimento, telefone, endereco
FROM leitores
WHERE nome = 'Aurora Lins';
```

| id | nome | nascimento | telefone | endereco |
|---|---|---|---|---|
| 3 | Aurora Lins | 1948 | 3344-1020 | Rua das Palmeiras, 12 |
| 13 | Aurora Lins | 2009 | 99871-5566 | Rua do Sol, 48 |

**Existem duas Auroras Lins.** Uma nasceu em 1948, e a outra, em 2009. O nome limpo não diz qual delas está com o livro, mas o telefone anotado na retirada diz:

```sql
SELECT nome, nascimento, telefone, endereco
FROM leitores
WHERE telefone = '99871-5566';
```

| nome | nascimento | telefone | endereco |
|---|---|---|---|
| Aurora Lins | 2009 | 99871-5566 | Rua do Sol, 48 |

É a Aurora mais nova, da Rua do Sol, 48. Quem parou na Missão 7 e ligou para a primeira Aurora da lista cobrou a pessoa errada: pelos registros, ela devolveu tudo.

Cuidado com o depoimento de "Aurora Lins", que diz ter devolvido todos os livros. Ele só traz o nome, então **não dá para saber qual das duas falou**. É a mesma armadilha, agora em outra tabela.

Isso também muda a resposta da Missão 2: os quatro fantasmas não são uma leitora, mas **duas**, com os registros misturados.

```sql
SELECT telefone, COUNT(*) AS registros, COUNT(DISTINCT leitor) AS grafias
FROM (
    SELECT leitor, telefone FROM caderno
    UNION ALL
    SELECT leitor, telefone FROM sistema
) AS todos
WHERE telefone IN ('3344-1020', '99871-5566')
GROUP BY telefone;
```

| telefone | registros | grafias |
|---|---|---|
| 3344-1020 | 28 | 5 |
| 99871-5566 | 11 | 3 |

## Missão 9: explique tudo

| Causa | Pendências | De onde vem |
|---|---|---|
| Retirada anotada duas vezes | 2 | Missão 6 |
| Dia e mês trocados na leitura | 3 | Missão 4 |
| Não devolvido de verdade | 1 | Missões 7 e 8 |
| Devolvido com outra grafia do nome | 8 | Consulta abaixo |
| **Total** | **14** | |

O último grupo poderia ser calculado por subtração, mas é melhor confirmá-lo:

```sql
WITH devolucoes AS (
    SELECT livro_id, leitor FROM caderno WHERE tipo = 'devolução'
    UNION ALL
    SELECT livro_id, leitor FROM sistema WHERE tipo = 'devolução'
)
SELECT l.titulo, COUNT(*) AS pendencias
FROM pendencias AS p
JOIN devolucoes AS d
  ON d.livro_id = p.livro_id
 AND d.leitor <> p.leitor
 AND REPLACE(REPLACE(LOWER(TRIM(d.leitor)), '  ', ' '), 'lins, aurora', 'aurora lins')
   = REPLACE(REPLACE(LOWER(TRIM(p.leitor)), '  ', ' '), 'lins, aurora', 'aurora lins')
JOIN livros AS l ON l.id = p.livro_id
GROUP BY l.titulo
ORDER BY l.titulo;
```

| titulo | pendencias |
|---|---|
| A Casa das Sete Goteiras | 2 |
| A Coruja que Usava Óculos | 1 |
| Como Conversar com Gatos | 1 |
| Memórias de uma Chaleira | 1 |
| O Clube das Terças-Feiras | 1 |
| O Inverno de Dona Clara | 1 |
| O Mistério da Luva Esquerda | 1 |
| O Último Bonde da Noite | 2 |

São oito livros. Dois deles aparecem com duas pendências: são as retiradas anotadas duas vezes, que já contamos no primeiro grupo.

Outra divisão também está certa, desde que some 14 e não repita nenhuma pendência. Por exemplo: seis só por grafia, quatro por grafia e anotação em dobro, três por data trocada e uma real.

## Outro caminho: comparar pelo telefone

Se você notou que o telefone não se repete no cadastro, pode compará-lo no lugar do nome. Assim, a limpeza da Missão 3 nem é necessária:

```sql
WITH movimentos AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           tipo, livro_id, leitor, telefone
    FROM caderno
    UNION ALL
    SELECT data, tipo, livro_id, leitor, telefone
    FROM sistema
)
SELECT r.data, r.livro_id, r.leitor, r.telefone
FROM movimentos AS r
LEFT JOIN movimentos AS d ON d.tipo = 'devolução'
                         AND d.livro_id = r.livro_id
                         AND d.telefone = r.telefone
                         AND d.data >= r.data
WHERE r.tipo = 'retirada'
  AND d.data IS NULL;
```

| data | livro_id | leitor | telefone |
|---|---|---|---|
| 2026-05-22 | 39 | AURORA LINS | 99871-5566 |

É a mesma pendência da Missão 7, e a consulta já mostra de qual Aurora se trata. Esse caminho é mais seguro, porque não junta duas pessoas com o mesmo nome. Ele depende de o telefone ter sido anotado corretamente, e Tereza conta que ele era sempre conferido.

## Como ter certeza da causa?

Uma boa explicação consegue **reproduzir o erro**. Esta consulta lê o mês antes do dia sempre que possível, como o programa fez, e compara os nomes exatamente como foram escritos:

```sql
WITH movimentos AS (
    SELECT CASE WHEN substr(data, 1, 2) <= '12'
                THEN substr(data, 7, 4) || '-' || substr(data, 1, 2) || '-' || substr(data, 4, 2)
                ELSE substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2)
           END AS data,
           tipo, livro_id, leitor, telefone
    FROM caderno
    UNION ALL
    SELECT data, tipo, livro_id, leitor, telefone
    FROM sistema
)
SELECT r.data, r.livro_id, r.leitor, r.telefone
FROM movimentos AS r
LEFT JOIN movimentos AS d ON d.tipo = 'devolução'
                         AND d.livro_id = r.livro_id
                         AND d.leitor = r.leitor
                         AND d.data >= r.data
WHERE r.tipo = 'retirada'
  AND d.data IS NULL;
```

O resultado são as mesmas 14 linhas de `pendencias`. Agora, corrija um problema de cada vez. Para corrigir a data, troque o `CASE` pela conversão da Missão 4. Para corrigir a identidade, troque `leitor` por `telefone` no `ON`.

| Correção | Pendências restantes |
|---|---|
| Nenhuma | 14 |
| Só as datas | 11 |
| Só a identidade | 4 |
| As duas | 1 |

Nenhuma das correções basta sozinha.

## Conclusão modelo

> **Quem são os fantasmas:** duas leitoras reais, ambas chamadas Aurora Lins. O nome foi escrito de quatro formas diferentes no balcão.
>
> **As 14 pendências:** oito livros devolvidos com outra grafia, três com dia e mês trocados na leitura, duas retiradas anotadas em dobro e um livro não devolvido de fato.
>
> **Quem procurar:** a Aurora Lins nascida em 2009, da Rua do Sol, 48, por *Fantasmas para Principiantes*, retirado em 22/05/2026.
>
> **Confiança:** alta em que as outras 13 pendências são erros de registro. Alta em que a retirada foi feita com o telefone da Aurora mais nova.
>
> **O que os dados não mostram:** quem estava no balcão, qual das Auroras deu o depoimento, se o livro foi devolvido sem registro e se os outros livros estão mesmo na estante. Vale conferir as prateleiras antes de ligar.
>
> **O que eu diria a Otávio:** nenhum dado aponta para ele. Os nomes estranhos já estavam no caderno, e apareceram também no sistema.
>
> **O que mudar:** registrar o `id` do leitor em vez do nome, e informar ao programa o formato das datas antes de importar.

## Epílogo

Lúcia ligou para a Rua do Sol. Do outro lado, uma voz de 17 anos pediu mil desculpas: estava relendo *Fantasmas para Principiantes* pela terceira vez. A outra Aurora, a de 1948, é avó dela. As duas nunca souberam que a biblioteca as confundia.

O livro voltou no mesmo dia, junto com um lençol com dois furos, de presente para Otávio. Ele usou a fantasia na contação de histórias de sábado.

## O que levar deste caso

- **O mesmo nome escrito de outro jeito pode ser a mesma pessoa.** Padronize antes de comparar.
- **O mesmo nome escrito igual pode ser outra pessoa.** Confirme com algo que não se repete, como um `id` ou um telefone.
- **Data sem formato declarado é uma armadilha.** `04/03` tem duas leituras, e nenhuma delas dá erro.
- **Limpar os dados é parte da investigação.** Anote cada regra que você aplicou, porque ela pode criar erros novos.
- **Reproduza o erro para confirmar a causa.** Se a sua explicação gera o mesmo relatório errado, ela é muito mais forte.
- **Desconfie da resposta que chega cedo.** Ter uma única pendência parecia o fim, mas ainda faltava saber de quem.
