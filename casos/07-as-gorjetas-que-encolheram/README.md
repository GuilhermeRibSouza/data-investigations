# Caso 07: As gorjetas que encolheram

**Nível:** iniciante em Python · **Ferramenta:** Python (pandas)

**Você vai praticar:** `read_csv`, colunas novas, filtros, `groupby`, `agg`, `isna` e `merge`

**Antes deste caso:** você precisa conhecer variáveis, listas, dicionários e funções. Se ainda não conhece, comece pelo [Caso 06](../06-o-amigo-secreto/README.md).

## A história

Segunda-feira, 28 de setembro de 2026. O Blue Heron Diner, em Maple Falls, nos Estados Unidos, está fechado, mas a luz do escritório está acesa.

Lívia Duarte atende ali há 20 anos. Metade da equipe aprendeu o trabalho com ela, e foi ela quem pôs o pão de queijo no cardápio das sextas. Só que chegou o relatório parcial de setembro, com as contas até o dia 27. Nele, as gorjetas dela **caíram pela metade**, de 19,5% para 9,5% do consumo. As dos colegas caíram bem menos.

Lívia acha que os clientes cansaram dela e fala em se aposentar. Mas não vai decidir no escuro: antes, quer ver as contas, uma por uma. Walt Brennan, o gerente, também quer. Todas as noites, ele vê os clientes rindo com ela, e pede a sua ajuda antes que ela entregue o avental.

**Sua tarefa:** descobrir o que mudou em setembro e dizer se os clientes deixaram mesmo de gostar do atendimento de Lívia.

> **Como funciona a conta nos Estados Unidos:** o preço do cardápio costuma vir **sem o imposto**, que é somado no fim. A gorjeta também fica de fora. Quem decide o valor é o cliente, em geral entre 15% e 20% do consumo, antes do imposto. Para quem atende às mesas, ela é uma parte importante da renda.

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/07-as-gorjetas-que-encolheram/aula.ipynb). O pandas já vem instalado. Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale o pandas com `pip install pandas` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula da aula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md` nem o `gerar_dados.py` antes de terminar: os dois contam o final.

## Os dados

As contas vão de 4 de agosto a 27 de setembro de 2026. O restaurante não abre às segundas. Os valores estão em dólares, e as datas, no formato `AAAA-MM-DD`.

| Arquivo | O que contém | Colunas |
|---|---|---|
| [contas.csv](contas.csv) | Uma linha por conta fechada | `conta`, `data`, `garcom`, `mesa`, `pessoas`, `consumo`, `imposto`, `servico`, `gorjeta`, `pagamento` (`cartão` ou `dinheiro`) |
| [mesas.csv](mesas.csv) | As mesas do restaurante | `mesa`, `salao` (`frente` ou `fundos`), `lugares` |
| [relatorio.csv](relatorio.csv) | O relatório que assustou Lívia, em porcentagem | `garcom`, `agosto`, `setembro` |
| [depoimentos.csv](depoimentos.csv) | O que as pessoas contaram | `nome`, `papel`, `texto` |

Como funciona:

- **`consumo`** é a soma do que o grupo comeu e bebeu, sem imposto.
- **`servico`** é a cobrança de serviço lançada pelo sistema do caixa.
- **`gorjeta`** é o valor registrado no caixa. O campo fica em branco quando nenhum valor passou pelo caixa. Zero quer dizer que o cliente pagou no cartão e não deixou gorjeta.
- **O relatório** usa só as contas pagas no cartão. Para cada garçom, ele soma as gorjetas do mês e divide pela soma do consumo.
- **Garçom** é o nome da coluna para toda a equipe, homens e mulheres.

## As missões

Resolva cada uma no notebook, na célula reservada para ela. Tente antes de abrir a dica.

### Missão 1: conheça os arquivos

Carregue os quatro arquivos. Quantas contas há? Leia o relatório e os depoimentos. Cada pessoa tem uma explicação para a queda: anote todas, para testar depois.

<details>
<summary>Dica</summary>

`pd.read_csv("arquivo.csv")` carrega uma tabela, e `shape` diz quantas linhas e colunas ela tem.
</details>

### Missão 2: refaça uma conta

Crie duas colunas em `contas`: `total`, com tudo o que o cliente pagou, e `porcentagem`, com a gorjeta em relação ao consumo. Confira a primeira conta à mão. Por que o total de algumas contas fica em branco?

<details>
<summary>Dica</summary>

O total soma quatro colunas. Para a porcentagem, divida uma coluna pela outra e multiplique por 100.
</details>

### Missão 3: reproduza o relatório

Chegue aos mesmos números de `relatorio.csv` para setembro. Se eles não baterem, releia como o relatório é calculado.

<details>
<summary>Dica 1</summary>

Filtre as contas do cartão e, depois, as de setembro. Como a data está no formato `AAAA-MM-DD`, dá para comparar com `>= "2026-09-01"`.
</details>

<details>
<summary>Dica 2</summary>

Agrupe por `garcom`, some `consumo` e `gorjeta` e só então divida. A média da coluna `porcentagem` dá outro resultado.
</details>

### Missão 4: as gorjetas em branco

Quantas contas estão sem gorjeta registrada? O que elas têm em comum? Carol acha que os clientes de Lívia passaram a pagar em dinheiro. Os dados confirmam?

<details>
<summary>Dica</summary>

`isna()` marca com `True` o que está em branco. A média de uma coluna de `True` e `False` é a proporção de `True`.

Para comparar os meses, crie uma coluna `mes` com os sete primeiros caracteres da data.
</details>

### Missão 5: o que mudou para Lívia?

Compare agosto e setembro só nas contas dela: quantas contas fechou, quantas pessoas por conta e quanto cada conta consumiu, em média. Os clientes passaram a ir menos ou a gastar menos?

<details>
<summary>Dica</summary>

Use a coluna `mes`, criada na Missão 4, com `groupby("mes")` e `agg`.
</details>

### Missão 6: grupos grandes e pequenos

Olhe para a coluna `servico`: quando ela é maior que zero? Descubra a partir de que data e de quantas pessoas, e confira se a regra tem exceções.

Use esse número de pessoas para separar os grupos grandes dos pequenos. **Só com as contas do cartão**, calcule a porcentagem de gorjeta de cada tamanho de grupo, em cada mês.

Por fim, Dana diz que os grupos grandes pedem por Lívia. Quantos grupos grandes cada garçom atendeu em cada mês?

<details>
<summary>Dica 1</summary>

Filtre as contas com `servico` maior que zero e veja a menor data e o menor número de pessoas. Para procurar exceções, agrupe as contas de setembro por `pessoas` e veja o menor e o maior `servico` de cada grupo.
</details>

<details>
<summary>Dica 2</summary>

Uma comparação como `contas["pessoas"] >= limite` já é uma coluna de `True` e `False`. Guarde-a em `contas` com um nome, refaça a tabela do cartão e agrupe por essa coluna e por `mes`.
</details>

<details>
<summary>Dica 3</summary>

A soma de uma coluna de `True` e `False` conta os `True`. Agrupe por `mes` e `garcom`.
</details>

### Missão 7: o salão ou o tamanho?

Marcus culpa a pintura do salão dos fundos. Junte as contas do cartão com `mesas` e calcule a porcentagem por mês e salão. Ele parece ter razão? Agora separe também por tamanho do grupo. E agora?

<details>
<summary>Dica</summary>

`merge(mesas, on="mesa")` acrescenta o salão a cada conta. No `groupby`, você pode usar três colunas.
</details>

### Missão 8: refaça as contas de setembro

Walt conferiu o banco: o dinheiro da coluna `servico` está parado na conta do restaurante, e ninguém o repassou à equipe. Para ele, a regra da casa é clara: o que o cliente paga pelo atendimento é de quem atendeu. Refaça o relatório dos dois meses com gorjeta **e** serviço. Depois, calcule quanto ficou de fora para cada garçom em setembro, em dólares.

Esta missão não tem dica: você já usou tudo de que precisa.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que mudou em setembro:
Evidências:
Por que a queda foi maior para Lívia:
Outras explicações que eu testei, e o que as descarta:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que eu diria a Lívia:
O que o restaurante deve fazer agora, com valores:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, a cidade, o restaurante e os dados são fictícios.
