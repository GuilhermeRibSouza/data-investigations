# Caso 19: O forno do 302

**Nível:** avançado, na fase das três ferramentas · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** separar causa de coincidência, com comparações justas, quando a explicação errada também combina com os dados

**Antes deste caso:** resolva os Casos [17](../17-as-coxinhas-que-ninguem-pediu/README.md) e [18](../18-os-lencois-que-cheiravam-a-fumaca/README.md). Eles ensinam a escolher fontes e a trazer uma medição oficial para dentro do banco.

> **O que é real e o que não é:** este caso é fictício. O prédio, as pessoas e as quedas de luz foram inventados. Mas a **cidade existe**, e as datas são de verdade. Você pode, e deve, pesquisar sobre elas.

## A história

Quinta-feira, 15 de dezembro de 2022, em Salvador. No Edifício Maresia, prédio velho e de bom coração, a luz caiu **cinco vezes** em um mês. Hoje à noite tem reunião de condomínio, e só há um assunto.

**Seu Valter**, o síndico, já escreveu a multa: 600 reais, em nome de **Tainá**, do 302. Ela chegou em 14 de novembro e faz bolos para vender, em um forno elétrico. Antes dela, nenhuma queda. Depois, cinco. E, na maioria das vezes, o forno estava ligado.

Tainá diz que o forno trabalha quase todo dia, e que a luz não cai quase todo dia.

Os dois têm bons argumentos, e **os números dão razão aos dois**.

**Sua tarefa:** dizer se o forno *causou* as quedas ou se só *estava lá* quando elas aconteceram.

## O que há de novo

Nos casos anteriores, bastava achar a explicação certa. Aqui, a explicação errada também combina com os dados. Você terá de **derrubá-la**.

Para isso, vai aprender a perguntar: *e quando o suspeito não estava? E quando ele estava, e nada aconteceu?*

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/19-o-forno-do-302/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. O `resposta-do-sindico.md` e o `tabela-do-edvaldo.csv` são para a **Missão 6**, o `carga-oficial.csv`, para a **Missão 7**, e o `painel.md`, para a **Missão 8**. Antes disso, eles estragam a surpresa.

## Os dados

O banco [caso19.db](caso19.db) vai de 7 de novembro a 14 de dezembro de 2022. As horas são as de Salvador, as mesmas de Brasília.

| Tabela | O que contém |
|---|---|
| `quedas` | 5 linhas: `queda` (o número), `caiu` e `voltou`, com dia e hora |
| `consumo` | 10.944 linhas, uma a cada cinco minutos: `horario` e `kw`, o **maior** consumo do prédio naqueles cinco minutos. A leitura das 8h40 vale até as 8h44 |
| `usos` | 61 linhas: `equipamento` (`forno do 302` ou `bomba d'água`), `liga` e `desliga` |
| `registros` | 8 linhas: `dia` e `registro`. O que o porteiro anotou no livro |
| `depoimentos` | 4 linhas: `pessoa`, `papel` e `depoimento` |

Como o prédio funciona:

- **O prédio** tem 24 apartamentos e uns 80 moradores.
- **O disjuntor geral** desliga o prédio inteiro quando o consumo passa de **60 kW**. O porteiro desce e religa.
- **kW** (quilowatt) mede quanta energia está sendo puxada **naquele momento**. O forno do 302 puxa 5 kW, e a bomba-d'água, 4 kW. Para comparar: um chuveiro elétrico puxa uns 5,5 kW, e um micro-ondas, cerca de 1,2 kW.
- **Um `kw` igual a zero** quer dizer que o prédio estava sem luz.

## As missões

A [aula](aula.ipynb) ensina cada recurso antes de você precisar dele. Reserve de nove a dez horas, de preferência em dois ou três dias. Uma boa hora para a **pausa** é depois da Missão 4, antes de sair dos dados.

> **Já desconfia da resposta?** Anote o seu palpite. Depois, anote o argumento mais forte **contra** ele. É esse que você vai ter de vencer.

### Missão 1: a acusação

Com SQL, liste as quedas e quanto tempo cada uma durou. Para cada uma, diga se o forno estava ligado naquele instante. Em quantas ele estava? Isso basta para a multa?

<details>
<summary>Dica</summary>

Uma queda é um instante, e o uso do forno é um período. A Etapa 1 mostra como ligar os dois com `LEFT JOIN`.
</details>

### Missão 2: a conta de Seu Valter

Some as horas em que o forno ficou ligado e as horas em que ficou desligado, de 7 de novembro a 14 de dezembro. Depois, calcule quantas quedas houve a cada 100 horas em cada situação. Antes de seguir, confira: as quedas dos dois grupos somam cinco? O que essa conta sugere?

<details>
<summary>Dica 1</summary>

O período tem 38 dias completos. As horas desligado são o total menos as horas ligado.
</details>

<details>
<summary>Dica 2</summary>

Taxa é quedas dividido por horas, vezes 100, como na Etapa 2. Não se assuste com o resultado: ele é mesmo grande.
</details>

### Missão 3: os minutos antes da queda

Com Python, desenhe o consumo em volta de cada queda. Quantos kW o prédio puxava meia hora antes, e quantos no momento da queda? O consumo subiu aos poucos ou de repente? O forno, com os seus 5 kW, explica essa subida?

<details>
<summary>Dica</summary>

A função `janela`, da Etapa 3, recorta um pedaço do consumo. Use o horário de cada queda. Se a queda foi em um minuto quebrado, como 8h43, ela está na leitura anterior, a das 8h40.
</details>

### Missão 4: o que se repete, e o que destoa

Compare as cinco quedas: dia da semana, hora, forno e consumo antes delas. Uma é diferente das outras. Qual, e o que a causou? Leia os `registros` e os `depoimentos`. O que alguém disse que os números não mostram?

<details>
<summary>Dica 1</summary>

Olhe a leitura **logo antes** de cada queda. Em quatro delas, o consumo já tinha começado a subir. Em uma, saltou do nada, como se alguém ligasse uma máquina só.
</details>

<details>
<summary>Dica 2</summary>

Dona Irene viu duas quedas de dentro da cozinha. O que ela estava fazendo? E por que não era a única?
</details>

### Missão 5: o que os dados não contam

Escreva o que falta explicar. Depois, pesquise as quatro datas parecidas. Se achar uma explicação, não pare no dia: ela combina também com a **hora** de cada queda? Confirme em **duas fontes**.

<details>
<summary>Dica 1</summary>

Por que um prédio inteiro iria para a cozinha no mesmo minuto, em uma tarde de quinta-feira?
</details>

<details>
<summary>Dica 2</summary>

Não é algo de Salvador. As quatro datas, sozinhas, talvez não tragam nada: junte uma palavra. O que fez o Brasil inteiro parar entre novembro e dezembro de 2022?
</details>

### Missão 6: a resposta de Seu Valter

Você contou o que descobriu. Agora, abra a [resposta de Seu Valter](resposta-do-sindico.md). Ela tem **dois** bons argumentos. Para vencê-los, use a [tabela do Edvaldo](tabela-do-edvaldo.csv) e monte uma comparação justa: o mesmo tipo de momento, **com** e **sem** o forno, **com** e **sem** a causa que você achou. As regras da comparação estão no fim da resposta. E se o forno não existisse, a luz teria caído?

<details>
<summary>Dica 1</summary>

Para cada horário da tabela, responda a três perguntas sobre a janela de minutos: o forno estava ligado? Qual foi o maior consumo? Houve queda?
</details>

<details>
<summary>Dica 2</summary>

Às vezes, dois itens da tabela começam na mesma hora. Junte os que têm o mesmo `comeco`, para não contar a mesma queda duas vezes.
</details>

<details>
<summary>Dica 3</summary>

Um começo para o código, com `horarios` no lugar da sua tabela sem repetições. Complete o que falta e, depois, use `groupby`:

```python
linhas = []
for comeco in horarios["comeco"]:
    trecho = janela(comeco, antes=0).loc[45:65]
    linhas.append({
        "comeco": comeco,
        "maior_kw": trecho.max(),
        "caiu": trecho.min() == 0,
        # falta: o forno estava ligado? era a causa que você achou?
    })
```
</details>

<details>
<summary>Dica 4</summary>

Para imaginar o prédio sem o forno, tire 5 kW do consumo no momento da queda. Continua acima de 60? E, para o argumento de 5 de dezembro, releia os `registros` e lembre quantas pessoas moram no prédio.
</details>

### Missão 7: o país inteiro

Se você estiver certo, o efeito não pode existir só no Edifício Maresia. Baixe a carga de energia do Nordeste, como na Etapa 7, e compare os dias do acontecimento com dias comuns, hora a hora. O que muda? Por que o salto que derrubou o prédio **não** aparece nesse arquivo? Ache uma fonte que tenha medido o país de minuto em minuto.

<details>
<summary>Dica 1</summary>

Compare com o mesmo dia da semana e a mesma hora, sem usar os dias do acontecimento na média.
</details>

<details>
<summary>Dica 2</summary>

O que acontece com um salto de dez minutos quando você tira a média da hora inteira? Teste com o próprio prédio.
</details>

<details>
<summary>Dica 3</summary>

Quem opera o sistema elétrico do Brasil é o **ONS**. Pesquise o nome dele com o acontecimento e a palavra que resume os 15 minutos importantes.
</details>

### Missão 8: conte para o condomínio

Faça uma página no Power BI ou no Tableau para a reunião de hoje, com **dois gráficos**: um alinha os dias pelo minuto, e o outro mostra a comparação da Missão 6. Escreva o veredito sobre a multa e **uma recomendação** para não acontecer de novo. Siga o [passo a passo do painel](painel.md).

<details>
<summary>Dica</summary>

Para a recomendação, faça uma conta: quantos micro-ondas a menos deixariam o pior momento abaixo de 60 kW? E com alguma folga?
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Por que a acusação de Seu Valter parecia certa:
A queda diferente das outras, e a causa dela:
O que aconteceu nas outras quatro, e as fontes:
Minha comparação, com e sem o forno:
O ponto fraco dessa comparação (quantas ocasiões há em cada grupo?):
Se o forno não existisse:
Minha resposta aos dois argumentos de Seu Valter:
O que os dados oficiais confirmam, e o que eles não mostram:
Tainá deve pagar a multa?
Minha recomendação ao condomínio:
O que faria eu mudar de ideia:
Minha confiança (baixa, média ou alta) e por quê:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

O prédio, as pessoas e as quedas de luz são fictícios. Salvador é uma cidade real, e nada aqui descreve moradores ou prédios de lá.
