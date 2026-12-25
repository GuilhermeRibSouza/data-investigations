# Caso 17: As coxinhas que ninguém pediu

**Nível:** iniciante, na fase das três ferramentas · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** achar fora dos dados um acontecimento real e decidir em qual fonte confiar quando elas **não concordam**

**Antes deste caso:** resolva o [Caso 16](../16-o-galo-que-cantou-as-tres/README.md). Ele ensina a usar o SQL dentro do Python e a pesquisar com lugar, dia e hora.

> **O que é real e o que não é:** este caso é fictício. A salgaderia, as pessoas e os pedidos foram inventados. Mas a **cidade existe**, e as datas são de verdade. Você pode, e deve, pesquisar sobre elas.

## A história

Março de 2022, Belo Horizonte. A salgaderia de **Dona Cotinha** está fechando as contas do ano anterior. Em outubro, a loja não bateu a meta: faltaram **100 coxinhas**. Sem a meta, **Nina**, a atendente, ficou sem o bônus.

Dona Cotinha já sabe quando o mês desandou. Na segunda-feira, 4 de outubro de 2021, ela chegou à noite e encontrou **160 coxinhas na estufa**. Os pedidos por mensagem tinham parado de repente, no meio do almoço. Para ela, a explicação é simples: Nina largou o celular da loja.

Nina jura que não. Só que já se passaram cinco meses, e ninguém guardou na memória o que mais houve naquele dia.

**Sua tarefa:** descobrir o que calou o celular da loja e dizer se Nina merece o bônus.

> **Coxinha**, para quem não conhece, é um salgado frito de massa com recheio de frango. **Estufa** é a vitrine aquecida onde os salgados esperam o cliente.

## O que há de novo

No Caso 16, as fontes concordavam. Aqui, você vai encontrar páginas sérias que dão **horários diferentes** para o mesmo acontecimento, e a diferença importa. Você vai aprender a perguntar: *de onde esta fonte tirou o número?*

Além disso, achar o acontecimento **não encerra o caso**. Dona Cotinha vai responder.

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/17-as-coxinhas-que-ninguem-pediu/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara o banco de dados. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. O arquivo `resposta-da-dona.md` é para a **Missão 6**. Antes dela, ele estraga a surpresa.

## Os dados

O banco [caso17.db](caso17.db) vai de 13 de setembro a 9 de outubro de 2021. A loja abre de segunda a sábado, das 10h às 20h. As horas são as de Belo Horizonte, iguais às de Brasília.

| Tabela | O que contém |
|---|---|
| `pedidos` | 5.446 linhas: `pedido` (o número), `dia`, `hora`, `canal`, `atendente`, `coxinhas` (a quantidade) e `valor`, em reais |
| `producao` | 24 linhas, uma por dia: `feitas`, `vendidas` e `sobraram` |
| `registros` | 14 linhas: `dia`, `hora`, `origem` e `registro`. O que foi anotado no caderno da loja |
| `depoimentos` | 3 linhas: `pessoa`, `papel` e `depoimento` |

Como a loja funciona:

- **Os pedidos** chegam por três canais: `mensagem`, no celular da loja, `telefone`, que é uma linha fixa, e `balcão`.
- **Nina** cuida do celular e do telefone. **Rui** cuida do balcão e a substitui quando ela sai.
- **Um pedido por mensagem** só entra no sistema quando Nina o confirma no celular. A hora registrada é a dessa confirmação, que costuma sair em um ou dois minutos.
- **Cada coxinha** custa 5 reais. As coxinhas são feitas de manhã, pela média da semana. O que sobra não é vendido no dia seguinte.

## As missões

A [aula](aula.ipynb) ensina cada recurso antes de você precisar dele. Reserve de seis a sete horas, de preferência em dois dias. Uma boa hora para a **pausa** é depois da Missão 4, antes de sair dos dados.

> **Já desconfia da resposta?** Anote o seu palpite e o que os dados precisariam mostrar para ele estar certo. Neste caso, saber o que houve é só a metade do caminho.

### Missão 1: o tamanho do estrago

Com SQL, compare as quatro **segundas-feiras**: quantas coxinhas foram feitas, vendidas e quantas sobraram. A loja fez coxinhas demais em 4 de outubro ou vendeu de menos?

<details>
<summary>Dica</summary>

A tabela é `producao`. Para ficar só com as segundas, use `strftime`, da Etapa 1 da aula.
</details>

### Missão 2: qual canal parou?

Ainda nas segundas-feiras, conte os pedidos e some as coxinhas de **cada canal**. O que caiu, o que ficou igual e o que subiu em 4 de outubro? Dá para dizer que a loja ficou sem clientes naquele dia?

<details>
<summary>Dica</summary>

`GROUP BY dia, canal`. Uma `pivot_table`, com os dias nas linhas e os canais nas colunas, facilita a comparação.
</details>

### Missão 3: a que horas parou, e a que horas voltou?

Com Python, desenhe os pedidos por mensagem das quatro segundas-feiras, em faixas de tempo. Depois, ache a hora **exata** do último pedido antes do silêncio e do primeiro depois dele. Um silêncio desse tamanho é normal na loja?

<details>
<summary>Dica 1</summary>

`dt.floor` cria as faixas, e `diff` mede o tempo entre um pedido e o seguinte. Os dois estão na Etapa 3.
</details>

<details>
<summary>Dica 2</summary>

Ordene os pedidos por mensagem do dia 4 e procure o maior `diff`. A linha dele traz a volta. A linha de cima traz a parada.
</details>

### Missão 4: os suspeitos da casa

Liste os `registros` de 4 de outubro. Para cada um, pergunte: aconteceu **antes** ou **depois** de as mensagens pararem? Pode ter sido a causa? Depois, veja quem atendeu o telefone naquela tarde.

<details>
<summary>Dica</summary>

Uma causa não pode vir depois do efeito. Para o telefone, conte os pedidos por `atendente`, das 12h39 às 19h03.
</details>

### Missão 5: o que os dados não contam

Escreva o que os dados mostram e o que eles **não** explicam. Depois, pesquise o que aconteceu naquele dia. Abra pelo menos **três fontes** e anote, para cada uma, a que horas ela diz que começou e que terminou.

<details>
<summary>Dica 1</summary>

Escreva o que falta em uma frase: "por que as mensagens de celular pararam, se o telefone e o balcão funcionavam?" Use o dia e a hora na pesquisa.
</details>

<details>
<summary>Dica 2</summary>

O lugar pode atrapalhar desta vez. Nem todo acontecimento cabe em uma cidade só. Tente sem Belo Horizonte.
</details>

<details>
<summary>Dica 3</summary>

Por onde viajam as mensagens que os brasileiros mandam pelo celular?
</details>

### Missão 6: a resposta de Dona Cotinha

Você contou o que descobriu. Agora, abra a [resposta de Dona Cotinha](resposta-da-dona.md). Ela tem um bom argumento. Para responder, descubra **de onde cada fonte tirou o horário** e qual delas mediu o acontecimento, em vez de só contar o que houve.

<details>
<summary>Dica 1</summary>

"Por volta de" é um aviso: a fonte arredondou. Procure quem trabalha **medindo** esse tipo de coisa.
</details>

<details>
<summary>Dica 2</summary>

Empresas que acompanham o tráfego da internet publicaram análises naquela semana, em inglês. Pesquise o nome do acontecimento com `outage`, `October 4 2021` e `UTC`.
</details>

<details>
<summary>Dica 3</summary>

Os horários dessas empresas estão em UTC. Converta com `tz_convert`, da Etapa 6, antes de comparar com a hora do último pedido. Se a página trouxer mais de um horário, leia o que **cada um** marca: o começo do problema ou uma consequência dele.
</details>

### Missão 7: quanto custou?

Quantas coxinhas a loja deixou de vender por causa daquele dia? Compare com as outras segundas-feiras. Dê também o menor e o maior valor **possíveis**: o maior cabe no que a loja tinha para vender? Sem aquele dia, a loja teria batido a meta?

<details>
<summary>Dica</summary>

Se você olhar só para o canal `mensagem`, vai exagerar o prejuízo. Compare o total do dia. E lembre-se de que ninguém vende uma coxinha que não foi feita. Na história, faltaram 100 coxinhas para a meta.
</details>

### Missão 8: conte para Dona Cotinha

Faça uma página no Power BI ou no Tableau com **dois gráficos**: um mostra quando as mensagens pararam, e o outro, para onde foram os clientes. Siga o [passo a passo do painel](painel.md).

<details>
<summary>Dica</summary>

Ela já rebateu você uma vez. O que precisa estar na página para que não possa rebater de novo?
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que os dados mostram, com horários:
O que os dados, sozinhos, não explicam:
O que aconteceu em 4 de outubro de 2021:
As fontes que abri e o horário que cada uma dá:
Em qual delas confiei para o horário, e por quê:
Minha resposta ao argumento de Dona Cotinha:
Que explicações eu descartei, e por quê:
Quantas coxinhas se perderam (o provável, o menor e o maior valor):
Nina merece o bônus?
Minha confiança (baixa, média ou alta) e por quê:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

A salgaderia, as pessoas e os pedidos são fictícios. Belo Horizonte é uma cidade real, e nada aqui descreve moradores ou negócios de lá.
