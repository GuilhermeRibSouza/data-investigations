# Caso 18: Os lençóis que cheiravam a fumaça

**Nível:** intermediário, na fase das três ferramentas · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** trazer uma medição oficial de fora, juntá-la aos seus dados e perguntar o que ela mede de verdade

**Antes deste caso:** resolva os Casos [16](../16-o-galo-que-cantou-as-tres/README.md) e [17](../17-as-coxinhas-que-ninguem-pediu/README.md). Eles ensinam a pesquisar fora dos dados e a escolher em qual fonte confiar.

> **O que é real e o que não é:** este caso é fictício. A lavanderia, as pessoas e as reclamações foram inventadas. Mas o **lugar existe**, e as datas são de verdade. A medição que você vai baixar também é real.

## A história

Agosto de 2023, no Queens, em Nova York. A lavanderia de **Marge Doyle** tem um terraço cheio de varais, e um cartaz na porta: "Seco ao sol desde 2001". Naquele verão, o orgulho virou dor de cabeça. Os clientes abriam o pacote em casa e ligavam: *"Os lençóis estão cheirando a fumaça."*

Marge devolveu o dinheiro de todo mundo: **3.195 dólares**. E sabe a quem mandar a conta. No terraço ao lado mora **Otis Bell**, que adora um churrasco.

Otis admite que acendeu o carvão uma vez, no aniversário da neta. Mas o verão inteiro? Os dois eram amigos. Agora, só se falam por bilhete.

**Sua tarefa:** como mediador, descobrir de onde veio o cheiro e dizer quanto Otis deve.

## O que há de novo

Até aqui, você **lia** o que as fontes diziam. Desta vez, vai **baixar os números** de uma delas e juntá-los aos seus, dia por dia.

E prepare-se: achar uma boa explicação é só o começo.

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/18-os-lencois-que-cheiravam-a-fumaca/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. O `resposta-da-dona.md` e o `medicao-oficial.csv` são para a **Missão 6**. Antes dela, eles estragam a surpresa.

## Os dados

O banco [caso18.db](caso18.db) traz a roupa que secou no terraço de 1º de junho a 8 de julho de 2023.

| Tabela | O que contém |
|---|---|
| `pedidos` | 2.342 linhas: `pedido` (o número), `dia` em que a roupa **secou**, `varal` (`norte` ou `sul`), `pecas` e `valor`, em dólares |
| `reclamacoes` | 253 linhas: `reclamacao` (o número), `dia` em que o cliente **reclamou**, `pedido`, `motivo` e `reembolso`, em dólares |
| `registros` | 8 linhas: `dia` e `registro`. O que Marge anotou no caderno |
| `depoimentos` | 3 linhas: `pessoa`, `papel` e `depoimento` |

Como a lavanderia funciona:

- **O varal** é ao ar livre. A roupa sobe de manhã e é recolhida perto da meia-noite, no fim do último turno.
- **O varal norte** fica encostado no terraço de Otis. **O sul** fica do outro lado, a uns 30 metros.
- **O cliente** recebe a roupa em um pacote fechado. Se reclamar, recebe de volta o valor do pedido.
- **A loja** abre todos os dias, inclusive nos feriados.

## As missões

A [aula](aula.ipynb) ensina cada recurso antes de você precisar dele. Reserve de sete a oito horas, de preferência em dois dias. Uma boa hora para a **pausa** é depois da Missão 4, antes de sair dos dados.

> **Já desconfia da resposta?** Anote o seu palpite e o que faria você mudar de ideia. No fim, compare.

### Missão 1: o tamanho do problema

Com SQL, conte as reclamações de cada `motivo` e some os reembolsos. Depois, só para o cheiro de fumaça, veja quantos dias se passaram entre a secagem e a reclamação. O que isso diz sobre usar o dia da **reclamação** para achar o culpado?

<details>
<summary>Dica</summary>

As duas datas estão em tabelas diferentes: ligue-as pelo número do `pedido`. A diferença em dias está na Etapa 1.
</details>

### Missão 2: que dias foram ruins?

Com SQL, calcule, para cada dia de **secagem**, a porcentagem de pedidos que voltaram com cheiro de fumaça. Inclua os dias sem nenhuma reclamação. Compare também o número de pedidos de cada dia. Por que a porcentagem é melhor do que a contagem?

<details>
<summary>Dica 1</summary>

Para não perder os dias sem reclamação, use `LEFT JOIN`, como na Etapa 2.
</details>

<details>
<summary>Dica 2</summary>

A condição do motivo fica no `ON`, e não no `WHERE`. Se algum dia teve bem menos pedidos do que os outros, procure o motivo nos `registros`.
</details>

### Missão 3: os grupos

Com Python, desenhe a porcentagem de cada dia. Quanto é normal para esta lavanderia? Liste os dias fora do normal e junte os vizinhos em **grupos**. Quantos grupos há?

<details>
<summary>Dica</summary>

Use os outros motivos de reclamação como régua: na Etapa 3, eles nunca passam de 10%.
</details>

### Missão 4: norte e sul

Nos dias fora do normal, compare os dois varais. Em quais dias o cheiro pegou os dois lados? Em qual pegou só um? O que os `registros` e os `depoimentos` dizem sobre esse dia?

<details>
<summary>Dica</summary>

Uma `pivot_table` com os dias nas linhas e os varais nas colunas. Lembre-se de quem mora ao lado do varal norte.
</details>

### Missão 5: o grupo maior

Escolha o grupo com as maiores porcentagens e pesquise o que aconteceu em Nova York naqueles dias. Confirme em **duas fontes**. A causa combina com o que você viu nos dois varais?

<details>
<summary>Dica 1</summary>

Lugar, dias e o que foi estranho. Uma lavanderia não é notícia, mas o que cobriu a cidade inteira pode ser.
</details>

<details>
<summary>Dica 2</summary>

Pesquise `New York June 7 2023` e olhe as fotos.
</details>

### Missão 6: a resposta de Marge

Você contou o que descobriu. Agora, abra a [resposta de Marge](resposta-da-dona.md). Ela tem uma conta e dois argumentos. Confira a conta e teste os argumentos com os seus dados. Depois, baixe a **medição oficial** do Queens, como na Etapa 6, e junte-a às suas porcentagens. O que combina, e o que não combina?

<details>
<summary>Dica 1</summary>

Marge usou uma das duas datas da Missão 1. Qual delas?
</details>

<details>
<summary>Dica 2</summary>

Grave a medição no banco, como na Etapa 6. Depois, acrescente à consulta da Missão 2 outro `LEFT JOIN`, ligando as datas.
</details>

<details>
<summary>Dica 3</summary>

Olhe só os dias fora do normal, com o índice ao lado. Em algum deles, o ar da cidade estava comum?
</details>

### Missão 7: uma causa para cada grupo

Dê uma causa a cada dia fora do normal. Para os que ainda não têm explicação, pesquise de novo, com a data. Confira também o `Defining Parameter` de cada um: ele muda alguma causa? Depois, some os reembolsos por causa: quanto Otis deve?

<details>
<summary>Dica 1</summary>

O índice mostra só o **pior** poluente do dia. Os outros também podem estar altos. Se um dia tiver um parâmetro diferente, procure o aviso oficial do estado: `New York air quality health advisory`, com a data.
</details>

<details>
<summary>Dica 2</summary>

Dois dias com o mesmo índice podem ter causas diferentes. Pergunte-se que dia do ano é aquele.
</details>

<details>
<summary>Dica 3</summary>

Sobram algumas reclamações espalhadas, uma ou duas por dia. Sem prova, elas não têm culpado. Crie uma categoria para elas.
</details>

### Missão 8: conte para os dois

Faça uma página no Power BI ou no Tableau que Marge e Otis possam ler juntos, com **dois gráficos**: um junta o cheiro e a medição, dia por dia, e o outro divide a conta por causa. Siga o [passo a passo do painel](painel.md).

<details>
<summary>Dica</summary>

A página precisa ser justa com os dois. Mostre em que Marge tem razão e em que não tem.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Quantas reclamações de fumaça houve, e quanto custaram:
O que é normal nesta lavanderia:
Os grupos de dias fora do normal:
A causa de cada grupo, e a fonte ou a prova:
O que combina com a medição oficial, e o que não combina:
Minha resposta a Marge:
Quanto Otis deve:
O que fica sem explicação:
O que a medição oficial prova, e o que ela não prova:
Minha confiança (baixa, média ou alta) em cada causa:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

A lavanderia, as pessoas e as reclamações são fictícias. O Queens é um lugar real, e nada aqui descreve moradores ou negócios de lá.
