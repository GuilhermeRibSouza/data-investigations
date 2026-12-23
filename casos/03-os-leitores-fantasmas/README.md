# Caso 03: Os leitores fantasmas

**Nível:** intermediário · **Ferramenta:** SQL (SQLite)

**Você vai praticar:** subconsultas, `TRIM`, `LOWER`, `REPLACE`, `substr`, `UNION`, `UNION ALL` e `WITH`

**Antes deste caso:** você precisa conhecer `LEFT JOIN`, `HAVING` e `COUNT(DISTINCT ...)`. Se ainda não conhece, comece pelo [Caso 02](../02-o-caixa-que-nao-fecha/README.md).

## A história

Segunda-feira, 15 de junho de 2026. A biblioteca do bairro aposentou o velho caderno de empréstimos e agora usa um sistema. Lúcia, a coordenadora, imprimiu o primeiro relatório de atrasos e levou um susto: **14 livros não devolvidos, em nome de quatro leitores que não existem no cadastro.**

Quem digitou o caderno foi Otávio, voluntário e colecionador de livros antigos. A piada já corre entre as estantes: ele teria inventado os leitores para aumentar a própria coleção. Otávio não achou graça.

**Sua tarefa:** descobrir quem são os fantasmas e explicar cada uma das 14 pendências.

## Como começar

1. Baixe o arquivo [caso03.db](caso03.db).
2. Abra-o no [DB Browser for SQLite](https://sqlitebrowser.org/).
3. Rode uma consulta de teste:

```sql
SELECT * FROM pendencias;
```

Se apareceram 14 linhas, está tudo pronto.

Os comandos novos são explicados na [aula deste caso](aula.md). Se você já os conhece, siga só por este guia.

> Não abra o `gabarito.md` nem o `gerar_banco.py` antes de terminar: os dois contam o final.

## Os dados

A biblioteca tem um único exemplar de cada livro, e o prazo de devolução é de 14 dias.

| Tabela | O que contém | Colunas |
|---|---|---|
| `leitores` | O cadastro oficial | `id`, `nome`, `nascimento` (ano), `telefone`, `endereco` |
| `livros` | O acervo | `id`, `titulo` |
| `caderno` | Os registros antigos, como foram escritos | `id`, `data` (`DD/MM/AAAA`), `tipo` (`retirada` ou `devolução`), `livro_id`, `leitor`, `telefone` |
| `sistema` | Os registros novos | `id`, `data` (`AAAA-MM-DD`), `tipo`, `livro_id`, `leitor`, `telefone` |
| `pendencias` | O relatório de atrasos | `id`, `livro_id`, `leitor`, `retirada` (`AAAA-MM-DD`) |
| `depoimentos` | O que as pessoas contaram | `id`, `nome`, `papel`, `texto` |

Em `caderno` e `sistema`, a pessoa é identificada pelo nome escrito no balcão, e não por um `id`.

### Como o relatório decide

O programa lê o caderno e o sistema. Para ele, uma retirada está pendente quando não existe uma devolução com:

- o mesmo livro;
- o nome do leitor escrito **exatamente** igual;
- data igual ou posterior à da retirada.

## As missões

A partir deste caso, cada missão tem no máximo uma dica. As duas últimas não têm nenhuma.

### Missão 1: leia o relatório (revisão)

Mostre as pendências com o título de cada livro. São 14 linhas, mas quantos livros diferentes? Leia também os depoimentos.

<details>
<summary>Dica</summary>

Use `COUNT(*)` e `COUNT(DISTINCT ...)`, como no Caso 02. Aproveite para olhar com calma as datas de retirada.
</details>

### Missão 2: encontre os fantasmas

Liste os nomes que aparecem em `caderno` e não estão em `leitores`. Faça o mesmo com `sistema`.

<details>
<summary>Dica</summary>

`WHERE leitor NOT IN (SELECT ... FROM leitores)`. Para enxergar espaços, mostre o nome entre colchetes: `'[' || leitor || ']'`.
</details>

### Missão 3: tire os lençóis

Escreva uma expressão que transforme os quatro nomes em um só, sempre do mesmo jeito.

<details>
<summary>Dica</summary>

Coloque uma função dentro da outra: primeiro `TRIM`, depois `LOWER` e, por fim, um `REPLACE` para cada problema que restar.
</details>

### Missão 4: confira as datas

Converta as datas do caderno para `AAAA-MM-DD`. Depois, compare as retiradas do caderno com as datas que o relatório mostra. Quais são diferentes, e por quê?

<details>
<summary>Dica</summary>

Recorte ano, mês e dia com `substr` e junte com `||`. Para comparar, una `pendencias` e `caderno` por livro e leitor, só nas retiradas.
</details>

### Missão 5: junte os dois mundos

Monte uma única lista com todos os registros do caderno e do sistema, com nomes e datas já padronizados. Quantas linhas ela tem?

<details>
<summary>Dica</summary>

São duas consultas com as mesmas colunas, na mesma ordem, unidas por `UNION ALL`.
</details>

### Missão 6: procure os repetidos

Troque `UNION ALL` por `UNION`. O que acontece com o total? Descubra quais registros causam a diferença.

<details>
<summary>Dica</summary>

Use a lista com `UNION ALL` como se fosse uma tabela, dentro do `FROM`. Depois, agrupe por todas as colunas e filtre com `HAVING`.
</details>

### Missão 7: refaça o relatório

Aplique a regra do relatório à lista limpa e sem repetições. Organize a consulta em etapas com `WITH`. Quantas pendências restam?

<details>
<summary>Dica</summary>

Três etapas: `movimentos`, `retiradas` e `devolucoes`. No final, um `LEFT JOIN` com as três condições da regra no `ON`.
</details>

### Missão 8: faça a ligação

Lúcia está com o telefone na mão. Quem ela deve procurar, e qual é o endereço?

### Missão 9: explique tudo

Classifique as 14 pendências pela causa, de modo que cada uma apareça em um único grupo e a soma dê 14. Sustente cada grupo com uma consulta.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Quem são os leitores fantasmas:
As 14 pendências, separadas por causa:
Quem a biblioteca deve procurar, e por qual livro:
Como tenho certeza de que é essa pessoa:
O que os dados não mostram:
O que eu diria a Otávio:
O que a biblioteca deveria mudar:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Personagens, biblioteca, livros e dados são fictícios.
