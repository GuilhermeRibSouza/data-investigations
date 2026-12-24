# Caso 02: O caixa que não fecha

**Nível:** iniciante · **Ferramenta:** SQL (SQLite)

**Você vai praticar:** `SUM`, `COUNT(DISTINCT ...)`, `HAVING`, `LEFT JOIN` e `CASE`

**Antes deste caso:** você precisa conhecer `WHERE`, `JOIN` e `GROUP BY`. Se ainda não conhece, comece pelo [Caso 01](../01-o-sumico-no-armazem/README.md).

## A história

Segunda-feira, 22 de junho de 2026. A festa junina da Rua das Acácias foi um sucesso, até Célia, da tesouraria, abrir o relatório de vendas:

| | Valor |
|---|---|
| Vendido, segundo o relatório | R$ 5.464 |
| Recebido, em dinheiro e Pix | R$ 4.978 |
| **Diferença** | **R$ 486** |

A maior diferença está na barraca de pastel, de Duda, que saiu mais cedo da festa e apareceu no domingo de bicicleta nova. O grupo da rua já está comentando.

**Sua tarefa:** explicar de onde vêm os R$ 486 antes que alguém seja acusado.

## Como começar

1. Baixe o arquivo [caso02.db](caso02.db).
2. Abra-o no [DB Browser for SQLite](https://sqlitebrowser.org/), o mesmo programa do Caso 01.
3. Rode uma consulta de teste:

```sql
SELECT * FROM barracas;
```

Se apareceram cinco barracas, está tudo pronto.

Os comandos novos são explicados na [aula deste caso](aula.md). Se você já os conhece, siga só por este guia.

> Não abra o `gabarito.md` nem o `gerar_banco.py` antes de terminar: os dois contam o final.

## Os dados

A festa foi no sábado, 20/06/2026, das 16h às 22h. Os valores estão em reais, sem centavos.

| Tabela | O que contém | Colunas |
|---|---|---|
| `voluntarios` | Quem ajudou na festa | `id`, `nome`, `funcao` |
| `barracas` | As barracas e seus responsáveis | `id`, `nome`, `responsavel_id` |
| `vendas` | Cada venda registrada | `id`, `barraca_id`, `horario`, `valor`, `situacao` (`concluída` ou `cancelada`) |
| `pagamentos` | Os pagamentos de cada venda | `id`, `venda_id`, `forma` (`dinheiro` ou `pix`), `valor` |
| `fechamentos` | O que cada barraca recebeu de fato | `id`, `barraca_id`, `dinheiro_contado`, `pix_recebido` |
| `depoimentos` | O que as pessoas contaram | `id`, `voluntario_id`, `texto` |

### A consulta do relatório

Foi com ela que Rafa calculou o total vendido:

```sql
SELECT SUM(v.valor) AS vendido
FROM vendas AS v
LEFT JOIN pagamentos AS p ON p.venda_id = v.id;
```

## As missões

Tente resolver cada uma antes de abrir a dica.

### Missão 1: ouça a vizinhança (revisão)

Mostre cada barraca com o nome da pessoa responsável. Depois, mostre cada depoimento com o nome de quem falou.

<details>
<summary>Dica</summary>

São duas consultas, cada uma com um `JOIN` para `voluntarios`. Confira qual coluna aponta para a pessoa em cada tabela.
</details>

### Missão 2: quanto entrou?

Mostre o total recebido por barraca, somando dinheiro e Pix. Depois, calcule o total da festa e compare com o valor da história.

<details>
<summary>Dica</summary>

Dá para somar duas colunas da mesma linha com `+`. Para somar várias linhas, use `SUM(...)`.
</details>

### Missão 3: refaça o relatório

Rode a consulta do relatório e confirme o total. Depois, adapte-a para mostrar o valor por barraca. Em qual delas a diferença para o recebido é maior? Anote a sua suspeita.

<details>
<summary>Dica</summary>

Mantenha o `LEFT JOIN` como está. Acrescente um `JOIN` com `barracas` e agrupe pelo nome.
</details>

### Missão 4: conte as linhas

Na consulta do relatório, quantas linhas foram somadas? E quantas vendas diferentes existem nela?

<details>
<summary>Dica</summary>

Troque o `SUM` por `COUNT(*)` e por `COUNT(DISTINCT v.id)`. Os dois números deveriam ser iguais?
</details>

### Missão 5: o que se repete?

Encontre as vendas com mais de um pagamento e mostre a barraca e o valor de cada uma. Depois, descubra quanto a repetição acrescentou ao relatório.

<details>
<summary>Dica 1</summary>

Una `vendas` e `pagamentos`, agrupe por venda e use `HAVING COUNT(*) > 1`.
</details>

<details>
<summary>Dica 2</summary>

Some `valor` direto da tabela `vendas`, sem `JOIN` nenhum, e compare com o total do relatório.
</details>

### Missão 6: vendas sem pagamento

Existe alguma venda sem nenhum pagamento? O que essas vendas têm em comum?

<details>
<summary>Dica</summary>

`LEFT JOIN` mantém as vendas mesmo sem par em `pagamentos`. Nesses casos, as colunas de `pagamentos` ficam `NULL`.
</details>

### Missão 7: separe as situações

Em uma única consulta, mostre para cada barraca o valor das vendas concluídas em uma coluna e o das canceladas em outra.

<details>
<summary>Dica</summary>

Use `SUM(CASE WHEN situacao = '...' THEN valor ELSE 0 END)`, uma vez para cada coluna.
</details>

### Missão 8: o relatório correto

Calcule o valor vendido por barraca sem as repetições e sem as canceladas. Coloque ao lado o valor recebido e a diferença.

<details>
<summary>Dica 1</summary>

Você não precisa da tabela `pagamentos`. Filtre as vendas concluídas e some.
</details>

<details>
<summary>Dica 2</summary>

Cada barraca tem só um fechamento, então unir `fechamentos` não repete as vendas. Inclua no `GROUP BY` as colunas que não estão dentro do `SUM`.
</details>

### Missão 9: o que sobrou

Ainda resta uma pequena diferença. Compare os pagamentos registrados com o fechamento de cada barraca. Ela está no dinheiro ou no Pix?

<details>
<summary>Dica</summary>

Some os pagamentos por barraca, com uma coluna para cada `forma`, usando `CASE`. Depois, compare com `fechamentos`.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
De onde vêm os R$ 486 (cada parte e seu valor):
Evidências que apoiam isso:
Por que a barraca de pastel parecia a mais suspeita:
Minha confiança em cada parte (baixa, média ou alta) e por quê:
O que os dados não mostram:
O que eu diria no grupo da rua:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Personagens, festa e dados são fictícios.
