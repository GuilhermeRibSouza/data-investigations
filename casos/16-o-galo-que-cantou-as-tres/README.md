# Caso 16: O galo que cantou às três

**Nível:** básico, na fase das três ferramentas · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** passar os dados de uma ferramenta para a outra e, principalmente, procurar **fora dos dados** o que eles não explicam

**Antes deste caso:** você precisa saber consultar tabelas com SQL, desenhar um gráfico em Python e montar um painel. Se faltar alguma parte, passe pelos Casos [01](../01-o-sumico-no-armazem/README.md), [08](../08-a-horta-que-bebia-de-madrugada/README.md) e [11](../11-os-picoles-de-uva/README.md).

> **O que é real e o que não é:** este caso é fictício. A granja, as pessoas, a empresa e os dados foram inventados. Mas a **cidade existe**, e as datas são de verdade. Você pode, e deve, pesquisar sobre elas.

## A história

Terça-feira, 9 de abril de 2024. Você trabalha em Curitiba, no suporte da Porta do Poleiro, uma empresa que vende portas automáticas para galinheiros. Chegou uma reclamação de longe: uma granja em **Bloomington, no estado de Indiana, nos Estados Unidos**.

Ontem, segunda-feira, a porta fechou sozinha no meio da tarde, com **nove galinhas do lado de fora**. Minutos depois, abriu de novo. E o galo cantou, como se fosse de manhã.

O aplicativo já deu o veredito dele: "alguém cobriu o sensor". Ellen Carver, a dona, estava viajando. Na granja só havia **Wes Tanner**, o ajudante de 16 anos. Ellen quer descontar do salário dele a visita do técnico. Wes diz que não encostou em nada.

**Sua tarefa:** descobrir o que aconteceu em Bloomington naquela tarde e dizer se Wes mexeu no sensor.

## O que há de novo

Nos casos anteriores, a resposta estava em algum lugar dos arquivos. Desta vez, **não está**. Os dados mostram muito bem *o que* aconteceu, mas não dizem *por quê*. Você está a oito mil quilômetros e só vê números. Vai precisar descobrir o que acontecia naquela cidade, naquela hora.

É também a primeira vez que você usa as três ferramentas juntas:

| Ferramenta | Para que serve aqui |
|---|---|
| **SQL** | Buscar no banco só o que interessa e montar a ordem dos fatos |
| **Python** | Comparar as medidas e desenhar o que aconteceu |
| **Power BI ou Tableau** | Mostrar a resposta a quem não estava na investigação |

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/16-o-galo-que-cantou-as-tres/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara o banco de dados. Se ela mostrar `Tudo pronto!`, pode começar. O SQL e o Python ficam na mesma aula. O painel, no fim, tem um [passo a passo próprio](painel.md).

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final.

## Os dados

O banco [caso16.db](caso16.db) vai de sexta-feira, 5 de abril, a segunda-feira, 8 de abril de 2024. As horas são as de Bloomington.

| Tabela | O que contém |
|---|---|
| `sensores` | 4 linhas: `sensor`, `lugar` e `funcao`. São os sensores de luz da granja |
| `luz` | 14.416 linhas: `dia`, `hora`, `sensor` e `lux`. Uma leitura por minuto, das 6h às 21h |
| `eventos` | 20 linhas: `dia`, `hora`, `aparelho`, `evento` e `detalhe`. O que a porta, o aplicativo e o microfone do galinheiro registraram |
| `vendas` | 116 linhas: `dia`, `hora`, `produto`, `quantidade` e `valor`, em dólares. É a barraca do portão, onde Wes trabalha das 10h às 18h |
| `depoimentos` | 3 linhas: `pessoa`, `papel` e `depoimento` |

Como a granja funciona:

- **Lux** é a medida de luz. Uma sala bem iluminada tem uns 500 lux. Ao ar livre, em um dia de sol, são dezenas de milhares.
- **A porta** obedece só ao sensor `S1`, do galinheiro. Ela fecha depois de duas leituras seguidas abaixo de 50 lux e abre depois de duas leituras com 50 ou mais.
- **Os outros sensores** estão em lugares diferentes da granja e não falam com a porta.
- **O aplicativo** manda um alerta quando a porta fecha durante o dia. O texto do alerta é sempre o mesmo.
- **A garantia** não cobre a visita do técnico se uma pessoa cobrir o sensor.

## As missões

A [aula](aula.ipynb) ensina cada recurso antes de você precisar dele. Reserve umas quatro horas no total. Uma boa hora para a **pausa** é depois da Missão 5, antes de sair dos dados.

> **Já desconfia da resposta?** Ótimo: anote o seu palpite e o que os dados precisariam mostrar para ele estar certo. Depois, investigue como se não soubesse. Aqui, vale mais provar do que adivinhar.

### Missão 1: a ordem dos fatos

Com SQL, liste os eventos de 8 de abril, em ordem. A que horas a porta fechou e abriu à tarde? Por quanto tempo ficou fechada? O que há de estranho em relação aos outros dias?

<details>
<summary>Dica</summary>

`WHERE` para o dia e `ORDER BY` para a hora. Depois, repita a consulta sem o filtro do dia, só para a `porta`.
</details>

### Missão 2: onde estava Wes?

Com SQL, conte as vendas de cada dia. Depois, liste as de 8 de abril entre 14h45 e 15h30. As vendas provam que Wes estava no portão quando a porta fechou?

<details>
<summary>Dica</summary>

`GROUP BY` para a contagem e `BETWEEN` para o intervalo. Procure o **buraco** entre uma venda e outra. Depois, veja o dia inteiro: há outros buracos desse tamanho?
</details>

### Missão 3: um sensor ou todos?

Com SQL, veja a luz que **cada um dos quatro sensores** marcou às 15h06 de 8 de abril, com o nome do lugar. Compare com o mesmo minuto dos outros dias. O que isso diz sobre a ideia de que alguém cobriu o sensor?

<details>
<summary>Dica</summary>

O nome do lugar está em `sensores`: use `JOIN`. Para comparar os dias, filtre só a hora e ordene por lugar e dia. Assim, os quatro dias de cada lugar ficam juntos.
</details>

### Missão 4: de repente ou aos poucos?

Com Python, desenhe a luz do galinheiro das 13h às 17h de 8 de abril, ao lado da de 6 de abril. A luz caiu de repente ou aos poucos? A que horas começou a cair, e a que horas voltou ao normal? A linha treme, então uma hora aproximada basta.

<details>
<summary>Dica</summary>

Uma coluna para cada dia, com `pivot_table`, e a hora nas linhas. Quanto tempo antes de a porta fechar a linha do dia 8 se afasta da linha do dia 6?
</details>

### Missão 5: como é um sensor coberto?

No dia 6, de manhã, Ellen cobriu o sensor do galinheiro com um pano para limpá-lo. Esse é o seu caso conhecido. Teste duas explicações para o dia 8:

- **Parte A, o pano:** ache o registro em `eventos` e desenhe a luz dos quatro sensores naquela meia hora. Faça o mesmo gráfico para a tarde do dia 8. São a mesma coisa? E o galo, o que fez depois de cada um?
- **Parte B, a nuvem:** os dias 5 e 7 tiveram nuvens. Qual foi o menor valor do galinheiro em cada um, das 10h às 17h? Uma nuvem explicaria o dia 8?

<details>
<summary>Dica</summary>

**Parte A:** agora é uma coluna para cada **lugar**, como no exemplo da Etapa 5. Mude só o dia e as horas da consulta.

**Parte B:** no SQL, `MIN(lux)` com `GROUP BY dia` resolve. Lembre-se de filtrar o sensor `S1`.
</details>

### Missão 6: o que os dados não contam

Primeiro, escreva duas frases: o que os dados mostram e o que eles **não** conseguem explicar. Depois, saia dos dados e pesquise o que aconteceu em Bloomington naquela tarde. Confirme em **duas fontes** e anote os horários. Pelo menos uma deve ser boa para horários, como um órgão oficial.

<details>
<summary>Dica 1</summary>

Sua pesquisa precisa de três partes: o lugar, o dia e a hora. Tente também em inglês, a língua de quem mora lá.
</details>

<details>
<summary>Dica 2</summary>

Comece só com a cidade e a data, sem nenhuma teoria. Quando souber o que houve, faça **outra** pesquisa, só para os horários: junte o nome do acontecimento, a cidade e a palavra `times`.
</details>

<details>
<summary>Dica 3</summary>

Pergunte-se: o que apaga a luz de uma granja inteira, aos poucos, com o céu limpo?
</details>

### Missão 7: volte e teste

Encontrar uma boa história não basta. Se ela for a causa, os horários das suas fontes precisam **bater com a curva da luz**. Primeiro, escreva a sua **previsão**: a que horas a luz deve começar a cair, sumir e voltar? Só então marque esses horários no gráfico da Missão 4. Eles combinam com o começo da queda, com o escuro e com a volta?

<details>
<summary>Dica</summary>

`plt.axvline` desenha uma linha em pé no gráfico, como na Etapa 7 da aula. Use no `get_loc` a **mesma tabela** do gráfico. E confira se as fontes usam a hora de Bloomington.
</details>

### Missão 8: conte para Ellen

Faça uma página no Power BI ou no Tableau que explique a Ellen o que houve, com um gráfico só. Siga o [passo a passo do painel](painel.md). Ela deve responder a três perguntas: o que aconteceu, como você sabe e o que isso diz sobre Wes.

<details>
<summary>Dica</summary>

Qual dos seus gráficos convenceria, sozinho, alguém que acredita no alerta do aplicativo? E não se esqueça de citar a fonte do que veio de fora.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que os dados mostram, com horários:
O que os dados, sozinhos, não explicam:
O que eu pesquisei, e com que palavras:
O que aconteceu em Bloomington, e as minhas duas fontes:
Como testei se era mesmo a causa:
Que explicações eu descartei, e por quê:
O que eu diria a Ellen sobre Wes:
O que a empresa deveria mudar no aplicativo:
Minha confiança (baixa, média ou alta) e por quê:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

A granja, as pessoas, a empresa e os dados são fictícios. Bloomington é uma cidade real, e nada aqui descreve moradores ou negócios de lá.
