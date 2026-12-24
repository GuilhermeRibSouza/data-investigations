# Aula do Caso 03: quem é quem?

Esta aula ensina os comandos novos do caso. Você já precisa conhecer `LEFT JOIN`, `HAVING` e `COUNT(DISTINCT ...)`. Se precisar relembrar, volte à [aula do Caso 02](../02-o-caixa-que-nao-fecha/aula.md).

**Como estudar:**
- Deixe esta aula e o [guia do caso](README.md) abertos lado a lado. As missões completas estão no guia.
- As consultas ficam maiores a partir daqui. Construa por partes: rode um pedaço, confira o resultado e só então acrescente o próximo.
- Não abra o `gabarito.md` nem o `gerar_banco.py` antes do fim: os dois contam o final.

## Etapa 1: o relatório

Leia a história, siga a parte "Como começar" do [guia do caso](README.md) e estude a regra que o relatório usa.

**Agora no caso:** faça a **Missão 1**.

> **Pergunta de investigador:** existe alguma linha no relatório que não faz sentido?

## Etapa 2: uma consulta dentro da outra

Uma **subconsulta** é uma consulta entre parênteses, usada por outra. Ela pode devolver um único valor:

```sql
SELECT COUNT(*) AS leitores
FROM leitores
WHERE nascimento > (SELECT AVG(nascimento) FROM leitores);
```

| leitores |
|---|
| 10 |

O banco calcula primeiro a média e depois a compara com cada linha.

A subconsulta também pode devolver uma lista, para usar com `IN` ou `NOT IN`. Aqui, os livros que nunca apareceram no caderno:

```sql
SELECT titulo
FROM livros
WHERE id NOT IN (SELECT livro_id FROM caderno)
ORDER BY titulo
LIMIT 3;
```

| titulo |
|---|
| A Janela do Quarto Andar |
| A Menina e o Farol |
| A Última Página |

Um cuidado: se a lista tiver algum `NULL`, `NOT IN` não devolve nenhuma linha. Neste banco isso não acontece, mas vale lembrar.

**Treino 1.** Quantos livros nunca apareceram em `sistema`?

<details>
<summary>Ver resposta</summary>

```sql
SELECT COUNT(*) AS livros
FROM livros
WHERE id NOT IN (SELECT livro_id FROM sistema);
```

| livros |
|---|
| 6 |
</details>

**Agora no caso:** faça a **Missão 2**. Cada tabela deve mostrar quatro nomes.

> **Pergunta de investigador:** "não está no cadastro" quer dizer o mesmo que "não existe"?

## Etapa 3: limpar textos

Para o banco, `'Bia'`, `'BIA'` e `' Bia'` são três textos diferentes. Estas funções ajudam a padronizar:

| Função | O que faz | Exemplo | Resultado |
|---|---|---|---|
| `TRIM(texto)` | Tira espaços do começo e do fim | `TRIM('  Bia ')` | `Bia` |
| `LOWER(texto)` | Converte para minúsculas | `LOWER('BIA')` | `bia` |
| `REPLACE(texto, a, b)` | Troca `a` por `b` | `REPLACE('Bia-Sá', '-', ' ')` | `Bia Sá` |
| `LENGTH(texto)` | Conta os caracteres | `LENGTH('Bia ')` | `4` |

O operador `||` junta textos: `'[' || ' Bia' || ']'` resulta em `[ Bia]`. É um bom truque para enxergar espaços.

Dá para testar funções sem usar nenhuma tabela, e colocar uma dentro da outra. O banco resolve de dentro para fora:

```sql
SELECT REPLACE(LOWER(TRIM('  BIA_SOUZA ')), '_', ' ') AS limpo;
```

| limpo |
|---|
| bia souza |

> **Atenção:** o `LOWER` padrão do SQLite não converte letras com acento. `LOWER('ÁGUA')` devolve `Água`. Neste caso isso não atrapalha, mas em dados reais do Brasil costuma atrapalhar.

**Treino 2.** Transforme `' Souza,  BIA'` em `bia souza`. Repare no espaço no começo e nos dois espaços depois da vírgula.

<details>
<summary>Ver resposta</summary>

```sql
SELECT REPLACE(REPLACE(LOWER(TRIM(' Souza,  BIA')), '  ', ' '), 'souza, bia', 'bia souza') AS limpo;
```

| limpo |
|---|
| bia souza |

O primeiro `REPLACE` reduz o espaço duplo. O segundo resolve a ordem invertida.
</details>

**Agora no caso:** faça a **Missão 3**.

> **Pergunta de investigador:** sua regra de limpeza pode juntar coisas que deveriam continuar separadas?

## Etapa 4: consertar datas

Textos são comparados letra por letra, da esquerda para a direita. No formato `DD/MM/AAAA`, isso dá errado. Vamos perguntar se 5 de março vem antes de 19 de fevereiro (`1` significa verdadeiro):

```sql
SELECT '05/03/2026' < '19/02/2026' AS formato_antigo,
       '2026-03-05' < '2026-02-19' AS formato_iso;
```

| formato_antigo | formato_iso |
|---|---|
| 1 | 0 |

O formato antigo respondeu que sim, o que é falso. Com o ano primeiro, a comparação funciona.

`substr(texto, início, tamanho)` recorta um pedaço. A contagem começa em 1:

```sql
SELECT substr('25/12/2025', 1, 2) AS dia,
       substr('25/12/2025', 4, 2) AS mes,
       substr('25/12/2025', 7, 4) AS ano;
```

| dia | mes | ano |
|---|---|---|
| 25 | 12 | 2025 |

**Treino 3.** Use `substr` e `||` para transformar `'25/12/2025'` em `2025-12-25`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT substr('25/12/2025', 7, 4) || '-' ||
       substr('25/12/2025', 4, 2) || '-' ||
       substr('25/12/2025', 1, 2) AS data;
```

| data |
|---|
| 2025-12-25 |
</details>

**Agora no caso:** faça a **Missão 4**. A comparação deve encontrar três datas diferentes.

> **Pergunta de investigador:** por que só algumas datas estão erradas, e não todas?

## Etapa 5: empilhar tabelas

`JOIN` coloca tabelas lado a lado. `UNION ALL` coloca uma embaixo da outra. As duas consultas precisam ter o mesmo número de colunas, na mesma ordem:

```sql
SELECT 'caderno' AS origem, COUNT(*) AS registros FROM caderno
UNION ALL
SELECT 'sistema', COUNT(*) FROM sistema;
```

| origem | registros |
|---|---|
| caderno | 112 |
| sistema | 103 |

O resultado também pode virar uma tabela temporária, dentro do `FROM`. Ela precisa de um apelido:

```sql
SELECT tipo, COUNT(*) AS registros
FROM (
    SELECT tipo FROM caderno
    UNION ALL
    SELECT tipo FROM sistema
) AS todos
GROUP BY tipo;
```

| tipo | registros |
|---|---|
| devolução | 106 |
| retirada | 109 |

**Agora no caso:** faça a **Missão 5**. O total deve ser a soma dos registros das duas tabelas.

### `UNION` ou `UNION ALL`?

`UNION ALL` mantém tudo. `UNION` elimina as linhas **totalmente iguais**:

```sql
SELECT 'maçã' AS fruta
UNION ALL
SELECT 'maçã';
```

| fruta |
|---|
| maçã |
| maçã |

```sql
SELECT 'maçã' AS fruta
UNION
SELECT 'maçã';
```

| fruta |
|---|
| maçã |

Se uma única coluna for diferente, `UNION` mantém as duas linhas. Por isso a limpeza vem antes.

**Treino 4.** Quantos livros diferentes foram movimentados, somando caderno e sistema? Use `UNION`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT COUNT(*) AS livros
FROM (
    SELECT livro_id FROM caderno
    UNION
    SELECT livro_id FROM sistema
) AS movimentados;
```

| livros |
|---|
| 39 |
</details>

**Agora no caso:** faça a **Missão 6**.

> **Pergunta de investigador:** uma linha repetida é sempre um erro? O que mostra que estas são?

## Etapa 6: dividir em etapas

Consultas com muitos parênteses ficam difíceis de ler. `WITH` dá nome a cada etapa, e a seguinte pode usar a anterior:

```sql
WITH retiradas AS (
    SELECT livro_id FROM sistema WHERE tipo = 'retirada'
),
por_livro AS (
    SELECT livro_id, COUNT(*) AS vezes FROM retiradas GROUP BY livro_id
)
SELECT l.titulo, p.vezes
FROM por_livro AS p
JOIN livros AS l ON l.id = p.livro_id
ORDER BY p.vezes DESC, l.titulo
LIMIT 3;
```

| titulo | vezes |
|---|---|
| A Ilha dos Guarda-Chuvas | 3 |
| Cartas a um Pinguim | 3 |
| Quase Todas as Manhãs | 3 |

A vírgula separa as etapas, e só a consulta final termina com ponto e vírgula.

Para conferir uma etapa, troque a consulta final por `SELECT * FROM nome_da_etapa;`.

### `LEFT JOIN` com mais de uma condição

O `ON` aceita várias condições com `AND`. Em um `LEFT JOIN`, a posição delas importa. No `ON`, elas definem o que conta como par, e quem não tem par continua no resultado. No `WHERE`, elas eliminam linhas depois da união, incluindo as que ficaram sem par.

**Treino 5.** Com `WITH` e `LEFT JOIN`, quantos livros do acervo não tiveram nenhuma **retirada** em `sistema`?

<details>
<summary>Ver resposta</summary>

```sql
WITH parados AS (
    SELECT l.id
    FROM livros AS l
    LEFT JOIN sistema AS s ON s.livro_id = l.id
                          AND s.tipo = 'retirada'
    WHERE s.id IS NULL
)
SELECT COUNT(*) AS livros
FROM parados;
```

| livros |
|---|
| 7 |

O número pode ser maior que o do Treino 1, porque um livro retirado na época do caderno pode ter sido devolvido no sistema.
</details>

**Agora no caso:** faça a **Missão 7**. Confira cada etapa antes de escrever a próxima.

> **Pergunta de investigador:** o que a sua lista final permite afirmar? E o que ela ainda não diz?

## Etapa 7: a ligação

**Agora no caso:** faça a **Missão 8**. Ela não tem dica, e você já conhece todos os comandos de que precisa.

<details>
<summary>Só abra depois da Missão 8: o que identifica alguém?</summary>

Um nome descreve uma pessoa, mas não a identifica. Para isso, bancos de dados usam uma **chave**: um valor que nunca se repete, como o `id`.

Antes de tratar uma coluna como chave, confirme que ela não se repete:

```sql
SELECT COUNT(*) AS linhas,
       COUNT(DISTINCT nome) AS nomes,
       COUNT(DISTINCT telefone) AS telefones
FROM leitores;
```

| linhas | nomes | telefones |
|---|---|---|
| 20 | 19 | 20 |

São 20 leitores e 20 telefones, mas só 19 nomes. Unir tabelas pelo nome, neste banco, misturaria duas pessoas e ainda repetiria linhas, como no Caso 02.

Volte à sua resposta da Missão 3. A limpeza estava certa, mas ela respondia "é o mesmo nome?", e não "é a mesma pessoa?".
</details>

## Etapa 8: o veredito

**Agora no caso:** faça a **Missão 9** e escreva a sua conclusão com o modelo do [guia do caso](README.md). Antes de terminar, confira se:

- [ ] os grupos somam 14, e nenhuma pendência aparece em dois deles;
- [ ] cada grupo tem uma consulta que o sustenta;
- [ ] você sabe dizer, com um dado que não se repete, com quem está o livro;
- [ ] você anotou as regras de limpeza que aplicou;
- [ ] você citou pelo menos uma coisa que os dados não mostram;
- [ ] você disse o que as evidências mostram sobre Otávio.

Tudo marcado? Abra o [gabarito comentado](gabarito.md) e descubra o final da história.

## Treinos extras (opcionais)

**Extra 1 (revisão do Caso 02).** Em uma linha só, conte quantos leitores nasceram antes de 1980 e quantos nasceram de 1980 em diante.

<details>
<summary>Ver resposta</summary>

```sql
SELECT SUM(CASE WHEN nascimento < 1980 THEN 1 ELSE 0 END) AS antes_de_1980,
       SUM(CASE WHEN nascimento >= 1980 THEN 1 ELSE 0 END) AS de_1980_em_diante
FROM leitores;
```

| antes_de_1980 | de_1980_em_diante |
|---|---|
| 10 | 10 |
</details>

**Extra 2.** Quais títulos do acervo têm mais caracteres do que a média? Mostre os três mais longos.

<details>
<summary>Ver resposta</summary>

```sql
SELECT titulo, LENGTH(titulo) AS tamanho
FROM livros
WHERE LENGTH(titulo) > (SELECT AVG(LENGTH(titulo)) FROM livros)
ORDER BY tamanho DESC, titulo
LIMIT 3;
```

| titulo | tamanho |
|---|---|
| O Dicionário de Palavras Perdidas | 33 |
| Doze Maneiras de Perder um Trem | 31 |
| O Relógio que Andava para Trás | 30 |
</details>

**Extra 3.** Quantas retiradas houve em cada mês, somando caderno e sistema? Use `WITH` e recorte ano e mês das datas.

<details>
<summary>Ver resposta</summary>

```sql
WITH retiradas AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) AS mes
    FROM caderno
    WHERE tipo = 'retirada'
    UNION ALL
    SELECT substr(data, 1, 7)
    FROM sistema
    WHERE tipo = 'retirada'
)
SELECT mes, COUNT(*) AS retiradas
FROM retiradas
GROUP BY mes
ORDER BY mes;
```

| mes | retiradas |
|---|---|
| 2026-02 | 28 |
| 2026-03 | 24 |
| 2026-04 | 20 |
| 2026-05 | 30 |
| 2026-06 | 7 |

O total de abril inclui retiradas que você já sabe questionar.
</details>

## Resumo dos comandos

| Para | Use |
|---|---|
| Comparar com o resultado de outra consulta | `(SELECT ...)` |
| Achar o que não está em uma lista | `NOT IN (SELECT ...)` |
| Tirar espaços das pontas | `TRIM` |
| Converter para minúsculas | `LOWER` |
| Trocar um trecho | `REPLACE` |
| Recortar um trecho | `substr(texto, início, tamanho)` |
| Juntar textos | `\|\|` |
| Empilhar resultados | `UNION ALL` |
| Empilhar sem repetir | `UNION` |
| Dar nome às etapas | `WITH ... AS (...)` |
