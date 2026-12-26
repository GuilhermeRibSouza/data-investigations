# Caixa de ferramentas: SQL

Cada item ensina um comando, com uma história pequena que não tem nada a ver com o caso. Nem todos servem aqui.

Os exemplos rodam no seu caderno. Cole esta célula uma vez, antes de qualquer um deles:

```python
ensaio = sqlite3.connect(":memory:")
ensaio.executescript("""
CREATE TABLE pedidos   (cliente TEXT, hora TEXT, paes INTEGER);
CREATE TABLE retiradas (cliente TEXT, hora TEXT);
INSERT INTO pedidos   VALUES ('Ana',  '2025-05-03 08:00', 6), ('Bia',  '2025-05-03 08:05', 4),
                             ('Caio', '2025-05-03 08:10', 10), ('Ana',  '2025-05-04 08:00', 8);
INSERT INTO retiradas VALUES ('Ana',  '2025-05-03 08:20'), ('Bia',  '2025-05-03 09:40'),
                             ('Caio', '2025-05-02 08:15');
""")
```

São os pedidos por telefone e as retiradas no balcão de uma padaria.

<details>
<summary><b>Conferir se uma junção perdeu ou inventou linhas</b>: contar antes e depois</summary>

Cada balconista digita o bairro do seu jeito:

```python
ensaio.executescript("""
CREATE TABLE bairros (bairro TEXT, entregador TEXT);
CREATE TABLE entregas (bairro TEXT, dia TEXT, paes INTEGER);
INSERT INTO bairros  VALUES ('Centro', 'Davi'), ('Norte', 'Elis');
INSERT INTO entregas VALUES ('Centro', '2025-05-03', 20), ('Norte', '2025-05-03', 12), ('Norte', '2025-05-03', 12),
                            ('CENTRO', '2025-05-04', 25), ('Norte ', '2025-05-04', 9);
""")
pd.read_sql("""
SELECT (SELECT count(*) FROM entregas)                                       AS entregas,
       (SELECT count(*) FROM entregas e JOIN bairros b ON b.bairro = e.bairro) AS juntaram,
       (SELECT count(*) FROM entregas e JOIN bairros b
        ON lower(b.bairro) = lower(trim(e.bairro)))                          AS agora_sim,
       (SELECT count(*) FROM (SELECT DISTINCT * FROM entregas))              AS sem_repetir
""", ensaio)
```

São 5 entregas, e só 3 se juntam. Nenhum erro aparece: o `JOIN` joga fora em silêncio o que não encontra par. O `trim` tira os espaços das pontas, o `lower` põe tudo em minúsculas, e as 5 voltam. O `DISTINCT` mostra que uma entrega entrou duas vezes. Antes de apagar uma repetida, pergunte se duas entregas iguais podem ter mesmo acontecido.
</details>

<details>
<summary><b>Achar o que está em branco</b>: <code>IS NULL</code></summary>

Um campo vazio não é zero, e não é igual a nada, nem a outro vazio. `WHERE hora = NULL` nunca devolve linha nenhuma: o certo é `WHERE hora IS NULL`. E cuidado com as comparações: `hora > '08:00'` também deixa de fora quem está em branco, sem avisar. Conte os vazios antes de comparar qualquer coisa.
</details>

<details>
<summary><b>Comparar uma linha com a anterior</b>: <code>LAG</code></summary>

Quanto o pedido da Ana mudou de um dia para o outro? O `LAG` traz o valor da linha de antes, dentro do grupo que você escolher:

```python
pd.read_sql("""
SELECT cliente, hora, paes,
       paes - LAG(paes) OVER (PARTITION BY cliente ORDER BY hora) AS mudou
FROM pedidos
""", ensaio)
```

A primeira linha de cada cliente fica vazia, porque não há anterior. O mesmo comando acha o que falta em uma sequência: se as notas são numeradas, a diferença entre uma e a anterior tem que ser 1. A explicação completa está no [Caso 04](../../04-o-pao-de-queijo-salgado/README.md).
</details>

<details>
<summary><b>Pegar só a primeira, ou a última, linha de cada grupo</b>: <code>ROW_NUMBER</code></summary>

Qual foi o último pedido de cada cliente? Numere as linhas dentro do grupo e fique com a número 1:

```python
pd.read_sql("""
SELECT cliente, hora, paes
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY cliente ORDER BY hora DESC) AS n FROM pedidos)
WHERE n = 1
""", ensaio)
```

Trocando `DESC` por `ASC`, vem o primeiro. Quando você só precisa da data, `max(hora)` com `GROUP BY` resolve.
</details>

<details>
<summary><b>Somar aos poucos, linha a linha</b>: <code>SUM</code> com <code>OVER</code></summary>

Quantos pães a padaria já tinha vendido depois de cada pedido?

```python
pd.read_sql("SELECT hora, paes, SUM(paes) OVER (ORDER BY hora) AS ate_aqui FROM pedidos", ensaio)
```

É assim que se faz um saldo de estoque ou de conta.
</details>

<details>
<summary><b>Juntar uma tabela com ela mesma</b>: dois apelidos</summary>

Quais pares de clientes pediram no mesmo dia? A tabela entra duas vezes, com um nome diferente em cada uma:

```python
pd.read_sql("""
SELECT a.cliente AS um, b.cliente AS outro, date(a.hora) AS dia
FROM pedidos a
JOIN pedidos b ON date(b.hora) = date(a.hora) AND a.cliente < b.cliente
""", ensaio)
```

O `<` evita que o par apareça duas vezes, e que alguém forme par consigo.
</details>

<details>
<summary><b>Perguntar se existe, em outra tabela, uma linha com certa condição</b>: <code>EXISTS</code></summary>

Quem buscou o pão em até meia hora? A consulta de dentro é refeita **para cada linha** de fora, e pode usar as colunas dela:

```python
pd.read_sql("""
SELECT p.cliente, p.hora
FROM pedidos p
WHERE EXISTS (SELECT 1 FROM retiradas r
              WHERE r.cliente = p.cliente
                AND r.hora > p.hora
                AND r.hora <= datetime(p.hora, '+30 minutes'))
""", ensaio)
```

Só a Ana, no dia 3. O `SELECT 1` não importa: `EXISTS` só quer saber se veio alguma linha. Com `NOT` na frente, a resposta é a contrária.

**Treino.** Tire as duas condições de hora e ponha o `NOT`. Por que não sobra ninguém?

<details>
<summary>Ver resposta</summary>

Porque todo mundo buscou pão **alguma vez**, em algum dia. Sem dizer quando, a pergunta fica larga demais.
</details>
</details>

<details>
<summary><b>Fazer conta com hora</b>: <code>datetime</code> e <code>julianday</code></summary>

```python
pd.read_sql("""
SELECT datetime('2025-05-03 23:50', '+45 minutes')                                    AS depois,
       round((julianday('2025-05-04 00:35') - julianday('2025-05-03 23:50')) * 1440)  AS minutos,
       strftime('%w', '2025-05-03')                                                   AS dia_da_semana
""", ensaio)
```

`julianday` conta em dias, e por isso o `* 1440`. Em `%w`, domingo é 0 e sábado é 6. Uma madrugada pertence ao dia novo no calendário, e à noite anterior para quem trabalha nela: se isso importar, desconte doze horas antes de tirar a data.
</details>
