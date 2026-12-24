# Caso 08: A horta que bebia de madrugada

**Nível:** intermediário em Python · **Ferramenta:** Python (pandas e matplotlib)

**Você vai praticar:** `to_datetime`, `diff`, `loc`, `pivot_table`, `isin` e os primeiros gráficos, de linha e de barras

**Antes deste caso:** você precisa saber filtrar, agrupar e juntar tabelas com o pandas. Se ainda não sabe, comece pelo [Caso 07](../07-as-gorjetas-que-encolheram/README.md).

## A história

Quarta-feira, 2 de dezembro de 2026. No mural da Horta das Palmeiras, ao lado da lista de quem leva couve para casa, alguém pregou a conta de água. O consumo de novembro **dobrou**: de 24,3 para 48,9 metros cúbicos.

Odete Farias acha que sabe o motivo. Cinco vezes, antes do amanhecer, ela viu Anselmo Prado no portão com dois baldes. Ele não quis conversa em nenhuma delas. Quando Célia Moura, a coordenadora, perguntou o que havia nos baldes, Anselmo só respondeu que aquilo era assunto dele.

No sábado, a assembleia vai votar se tranca o portão e deixa uma chave só, com Célia. A horta está aberta aos vizinhos desde o primeiro canteiro. Antes da votação, Célia quer saber para onde foi a água. O hidrômetro registra a leitura de hora em hora, e ninguém olhou esses números ainda.

**Sua tarefa:** descobrir por que o consumo dobrou, medir quanto cada causa pesou e dizer se Anselmo tem algo a ver com isso.

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/08-a-horta-que-bebia-de-madrugada/aula.ipynb). O pandas e o matplotlib já vêm instalados. Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula da aula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final.

## Os dados

As leituras vão de 1º de outubro a 30 de novembro de 2026. As datas estão no formato `DD/MM/AAAA`.

| Arquivo | O que contém | Colunas |
|---|---|---|
| [contas.csv](contas.csv) | O consumo cobrado em cada mês | `mes`, `metros_cubicos` |
| [hidrometro.csv](hidrometro.csv) | Uma leitura por hora | `data_hora`, `leitura` (em litros) |
| [chuva.csv](chuva.csv) | A chuva de cada dia | `data`, `milimetros` |
| [temporizador.csv](temporizador.csv) | As regas automáticas do aparelho | `rega`, `horario`, `minutos`, `de_fabrica`, `na_horta` |
| [diario.csv](diario.csv) | O caderno em que os voluntários escrevem | `data`, `hora`, `voluntario`, `anotacao` |
| [depoimentos.csv](depoimentos.csv) | O que as pessoas contaram | `nome`, `papel`, `texto` |

Como funciona:

- **O hidrômetro** nunca volta a zero. Ele mostra **tudo** o que já passou por ali, como o hodômetro de um carro. O consumo de uma hora é a diferença entre duas leituras seguidas. Ele tem bateria própria e não depende da rede elétrica.
- **Um metro cúbico** são 1.000 litros.
- **O temporizador** abre a rega automática nos horários marcados, faça sol ou chuva. A coluna `de_fabrica` mostra como o aparelho sai da loja, e `na_horta`, o ajuste feito na instalação.
- **A mangueira** é usada entre 17h e 18h, só nos dias sem chuva.

## As missões

Resolva cada uma no notebook, na célula reservada para ela. Tente antes de abrir a dica.

### Missão 1: conheça os arquivos

Carregue os seis arquivos. Quantas leituras há? Leia o temporizador, o diário e os depoimentos. Anote as explicações de Odete, Bento e Ivo, para testar depois.

<details>
<summary>Dica</summary>

Para ler uma tabela inteira, escreva só o nome dela na última linha da célula.
</details>

### Missão 2: do hidrômetro ao consumo

Transforme `data_hora` em data de verdade. Depois, crie duas colunas em `hidrometro`: `consumo`, com os litros gastos desde a leitura anterior, e `inicio`, com o momento em que aquela hora começou. Guarde em `horas` só as linhas com consumo conhecido. Por que uma linha fica de fora?

<details>
<summary>Dica 1</summary>

`diff()` calcula a diferença entre cada linha e a anterior. A data tem hora e minuto: `format="%d/%m/%Y %H:%M"`.
</details>

<details>
<summary>Dica 2</summary>

A leitura das 7h fecha a hora que começou às 6h. Subtraia `pd.Timedelta(hours=1)`.
</details>

### Missão 3: confira a conta

Some o consumo de outubro e o de novembro e compare com `contas.csv`. A empresa de água cobrou certo? Depois, faça um gráfico de barras com as contas dos cinco meses.

<details>
<summary>Dica</summary>

Crie a coluna `mes` a partir de `inicio`, com `.dt.month`. Se sobrar um pouco de água em dezembro, você usou `data_hora`.
</details>

### Missão 4: em que dia mudou?

Some o consumo de cada dia e faça um gráfico de linha. O consumo subiu aos poucos ou de repente? Quantas vezes? Descubra as datas.

<details>
<summary>Dica</summary>

Crie a coluna `dia` com `.dt.normalize()`. Use o gráfico para achar a região e, depois, `loc` para ler os números daqueles dias. Confira qual é o **primeiro** dia com consumo alto: ele pode vir depois do fato que causou a mudança.
</details>

### Missão 5: em que horas?

Divida os dias em fases, usando as datas que você achou na Missão 4. O primeiro dia alto já entra na fase nova. Monte uma tabela com a hora nas linhas, a fase nas colunas e o consumo médio no meio. Faça o gráfico de linha. O que mudou em cada fase?

<details>
<summary>Dica 1</summary>

Crie a coluna `fase` com o mesmo valor para todos e depois troque o valor das linhas certas com `loc[condição, "fase"]`.
</details>

<details>
<summary>Dica 2</summary>

Olhe para dois lugares do gráfico: os picos e o chão. Em que horas a horta deveria gastar zero?
</details>

### Missão 6: o que aconteceu naquele momento?

Encontre a **primeira** vez que a horta gastou água no horário do pico novo e a **última** hora em que o consumo foi zero. Leia o diário perto dessas duas datas e volte ao temporizador, aos depoimentos e à chuva. O que causou cada mudança?

<details>
<summary>Dica 1</summary>

Filtre as linhas e use `min()` ou `max()` na coluna `inicio`.
</details>

<details>
<summary>Dica 2</summary>

Tarsila acha que a poça "deve ser da chuva". Quantos dias antes dela choveu pela última vez?
</details>

### Missão 7: teste as outras explicações

- **Anselmo:** compare o consumo entre 5h e 6h nos dias em que ele foi visto e nos outros dias, dentro de cada fase. Dois baldes levam 20 litros. Eles aparecem?
- **A chuva:** choveu menos em novembro, como diz Bento? A mangueira gastou mais?
- **O hidrômetro:** ele marca água que não existe, como diz Ivo? Procure um período em que a horta estava fechada e veja o que ele marcou.

<details>
<summary>Dica 1</summary>

Odete anotou os cinco encontros no diário. `isin` marca as linhas de `horas` que caem nesses dias.

Cuidado com a média: no dia de uma mudança, parte das horas ainda é da fase anterior. Veja também o menor e o maior valor.
</details>

<details>
<summary>Dica 2</summary>

Crie em `chuva` uma coluna `dia`, com a data de verdade, e use `merge(..., on="dia")` para juntá-la ao consumo das 17h. Nem tudo o que passa às 17h sai da mangueira: lembre-se do que você achou na Missão 5.
</details>

### Missão 8: meça cada causa

Quantos litros de novembro vieram de cada causa? E quanto foi o uso normal? Mostre as três partes em um gráfico de barras.

Por fim, pense no que vem depois. Se nada fosse feito, quanto cada causa gastaria em dezembro, um mês inteiro? Célia só tem dinheiro para um conserto antes do Natal: em qual dos dois problemas ela deve gastá-lo?

Esta missão não tem dica: você já usou tudo de que precisa. Só tome cuidado para não contar a mesma água duas vezes.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Por que o consumo dobrou:
Evidências, com datas e horas:
Quanto cada causa pesou em novembro:
O que os dados dizem sobre Anselmo:
Outras explicações que eu testei, e o que as descarta:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que a horta deve consertar primeiro:
O que eu diria à assembleia sobre o portão:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o que havia nos baldes.

---

Os personagens, a horta e os dados são fictícios.
