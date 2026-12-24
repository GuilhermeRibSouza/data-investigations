# Caso 01: O sumiço no armazém

**Nível:** iniciante · **Ferramenta:** SQL (SQLite)

**Você vai praticar:** `SELECT`, `WHERE`, `LIKE`, `ORDER BY`, `JOIN`, `BETWEEN`, `GROUP BY` e `NULL`

## A história

Sexta-feira, 13 de março de 2026, 7h30 da manhã. No Armazém Boa Vista, Marta vai buscar a grande surpresa do dia: a cafeteira nova, comprada com a vaquinha da equipe.

A prateleira P-07 está vazia.

Às 8h, o corredor já tem um suspeito: Caio foi visto saindo tarde da noite com uma caixa debaixo do braço, e não quer dizer o que havia nela. Antes que a fofoca vire acusação, Marta pede a sua ajuda.

**Sua tarefa:** descobrir o que provavelmente aconteceu com a cafeteira e dizer quanta certeza os dados permitem ter.

## Como começar

1. Baixe o arquivo [caso01.db](caso01.db).
2. Instale o [DB Browser for SQLite](https://sqlitebrowser.org/), que é gratuito.
3. No programa, abra o `caso01.db` e vá até a aba de execução de SQL.
4. Rode a sua primeira consulta:

```sql
SELECT * FROM funcionarios;
```

Se apareceram 12 pessoas, está tudo pronto.

> Não abra o `gabarito.md` nem o `gerar_banco.py` antes de terminar: os dois contam o final.

## Os dados

Os dados foram extraídos em 13/03/2026, às 9h. Datas e horas são textos no formato `AAAA-MM-DD HH:MM`, como `'2026-03-12 18:08'`.

| Tabela | O que contém | Colunas |
|---|---|---|
| `funcionarios` | Quem trabalha no armazém | `id`, `nome`, `cargo` |
| `turnos` | Horário previsto de trabalho | `id`, `funcionario_id`, `inicio`, `fim` |
| `acessos` | Registros dos leitores de crachá | `id`, `funcionario_id`, `local`, `direcao` (`entrada` ou `saida`), `horario` |
| `entregas` | Itens recebidos e guardados no Depósito | `id`, `descricao`, `destinatario_id`, `peso_kg`, `prateleira`, `recebido_em`, `retirado_em` |
| `chamados` | Pedidos de reparo e suporte | `id`, `aberto_por`, `local`, `descricao`, `aberto_em`, `fechado_em` |
| `depoimentos` | O que as pessoas contaram | `id`, `funcionario_id`, `texto` |

As colunas `funcionario_id`, `destinatario_id` e `aberto_por` apontam para `funcionarios.id`. Um campo `NULL` está sem informação.

## As missões

Tente resolver cada uma antes de abrir a dica.

### Missão 1: conheça a equipe

Liste o nome e o cargo de todos, em ordem alfabética.

<details>
<summary>Dica</summary>

`SELECT` escolhe as colunas, `FROM` indica a tabela e `ORDER BY` define a ordem.
</details>

### Missão 2: encontre a cafeteira

Localize a cafeteira em `entregas`. Quando ela chegou? Quanto pesa? O que o campo `retirado_em` diz, e o que ele não diz?

<details>
<summary>Dica</summary>

Use `WHERE descricao LIKE '%palavra%'` para procurar um trecho do texto.
</details>

### Missão 3: ouça os envolvidos

Mostre cada depoimento ao lado do nome e do cargo de quem falou. Em que intervalo a caixa desapareceu?

<details>
<summary>Dica</summary>

O nome está em uma tabela e o texto em outra. Una as duas assim: `JOIN funcionarios AS f ON f.id = d.funcionario_id`.
</details>

### Missão 4: quem entrou no Depósito?

Liste as entradas no Depósito entre a última vez em que a caixa foi vista e a hora em que Marta notou a falta. Quem parece suspeito?

<details>
<summary>Dica</summary>

Combine três condições com `AND`: o `local`, a `direcao` e o `horario BETWEEN '...' AND '...'`.
</details>

### Missão 5: o que havia na caixa de Caio?

Caio disse que foi buscar "uma coisa minha". Os dados confirmam?

<details>
<summary>Dica</summary>

Procure em `entregas` os itens destinados a ele. Compare o horário da retirada e o peso com o que você já sabe.
</details>

### Missão 6: procure o silêncio

Conte quantos registros o Depósito teve **na faixa das 22h** em cada dia. Alguma coisa chama a sua atenção? Depois, procure uma explicação em `chamados`.

<details>
<summary>Dica 1</summary>

`date(horario)` devolve o dia e `strftime('%H', horario) = '22'` filtra a hora. Agrupe com `GROUP BY`.
</details>

<details>
<summary>Dica 2</summary>

Repare no dia que **não** aparece no resultado.
</details>

### Missão 7: onde estava cada um?

Com o que você descobriu na Missão 6, veja quem estava trabalhando naquele período e por onde essas pessoas passaram.

<details>
<summary>Dica</summary>

Um turno cobre um período quando começa antes dele e termina depois. Para os deslocamentos, consulte todos os locais em `acessos`, e não só o Depósito.
</details>

### Missão 8: isso é normal?

Um dos deslocamentos da Missão 7 merece atenção. Conte quantas vezes por dia essa pessoa costuma ir àquele lugar.

<details>
<summary>Dica</summary>

Qual visita aconteceu pouco depois de um chamado aberto pela mesma pessoa? Conte só as linhas de `entrada`, agrupadas por dia.
</details>

### Missão 9: a última peça

Um dos chamados cita algumas prateleiras. Quais itens ainda não retirados estavam nelas?

<details>
<summary>Dica</summary>

Use `prateleira IN ('...', '...')`. Para achar campos vazios, escreva `IS NULL`; `= NULL` não funciona.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que provavelmente aconteceu:
Evidências que apoiam isso:
Minha confiança (baixa, média ou alta) e por quê:
O que os dados não mostram:
O que eu faria antes de acusar alguém:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Personagens, empresa e dados são fictícios.
