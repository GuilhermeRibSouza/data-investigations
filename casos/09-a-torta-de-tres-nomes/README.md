# Caso 09: A torta de três nomes

**Nível:** avançado em Python · **Ferramenta:** Python (pandas e matplotlib)

**Você vai praticar:** `concat`, limpeza de textos com `.str`, `replace`, datas em formatos diferentes, `duplicated`, `merge` com `indicator` e barras empilhadas

**Antes deste caso:** você precisa saber usar `to_datetime`, `merge`, `pivot_table` e gráficos. Se ainda não sabe, comece pelo [Caso 08](../08-a-horta-que-bebia-de-madrugada/README.md).

## A história

Segunda-feira, 12 de outubro de 2026. A Feira de Outono de Cedar Hollow, nos Estados Unidos, terminou ontem, e o concurso de tortas já virou briga. Pelo voto do público, a torta de maçã de Dorothy Hayes venceu a de noz-pecã de Frank Cole por **quatro votos**.

Frank foi olhar a planilha e encontrou votos **de novembro**. A feira acabou em 11 de outubro. Para ele, alguém acrescentou votos depois do encerramento, e só uma pessoa ficou com os arquivos: Walter Boone, que fez a apuração e é amigo de Dorothy há 30 anos.

O conselho da feira se reúne amanhã. Há duas propostas: jogar fora os votos de novembro ou anular o concurso inteiro. Walter entregou todos os arquivos e só pediu uma coisa: que alguém de fora refaça a conta.

**Sua tarefa:** descobrir de onde vieram os votos de novembro, refazer a apuração e dizer quem ganhou e se alguém trapaceou.

> **Datas nos Estados Unidos:** lá, o costume é escrever o mês antes do dia. O dia 9 de outubro aparece como `10/09/2026`.

## Como começar

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/09-a-torta-de-tres-nomes/aula.ipynb). O pandas e o matplotlib já vêm instalados. Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula da aula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final.

## Os dados

| Arquivo | O que contém | Colunas |
|---|---|---|
| [votos_papel.csv](votos_papel.csv) | As fichas da urna, digitadas depois da feira | `cedula`, `data_hora`, `torta` |
| [votos_tablet.csv](votos_tablet.csv) | Os envios feitos no tablet | `codigo`, `enviado_em`, `voto` |
| [inscricoes.csv](inscricoes.csv) | As dez tortas do concurso | `numero`, `concorrente`, `torta` |
| [resultado.csv](resultado.csv) | As cinco primeiras colocadas, segundo Walter | `torta`, `votos` |
| [anotacoes.csv](anotacoes.csv) | O caderno da mesa de votação | `dia`, `hora`, `anotacao` |
| [depoimentos.csv](depoimentos.csv) | O que as pessoas contaram | `nome`, `papel`, `texto` |

Como funcionou a votação:

- **Período:** de sexta, 9 de outubro, a domingo, 11 de outubro de 2026, das 10h às 17h.
- **A cédula:** cada visitante recebia uma, com um código. `SEX-0042` foi entregue na sexta e só valia naquele dia.
- **O voto:** a pessoa escrevia o nome da torta de que mais gostou, com as próprias palavras, em uma ficha de papel **ou** no tablet.
- **A regra:** cada código vale um voto. Se ele aparecer mais de uma vez, vale o **primeiro**.

Neste nível, o guia não explica todas as diferenças entre os arquivos. Encontrá-las faz parte do caso.

## As missões

As missões dizem o que descobrir, e não como. Há no máximo uma dica em cada uma.

### Missão 1: conheça os arquivos

Carregue os seis arquivos e compare os dois de votos. O que muda de um para o outro? Leia as anotações e os depoimentos e separe os fatos das acusações.

### Missão 2: os votos de novembro

Encontre os votos que assustaram Frank. De qual arquivo eles vêm? São só de novembro? Descubra o que aconteceu e **prove** com uma informação que não dependa da data.

<details>
<summary>Dica</summary>

Leia as datas dos dois arquivos com o mês na frente, como Frank fez, e conte os votos de cada dia. Repare no **dia** que aparece em todos os votos do tablet.
</details>

### Missão 3: refaça a conta de Walter

Junte os votos dos dois arquivos em uma tabela só. Depois, chegue aos mesmos números de `resultado.csv`, usando o método que ele descreve no depoimento.

<details>
<summary>Dica</summary>

Os números só batem quando você trata as letras maiúsculas e **todos** os espaços: no começo, no fim e os repetidos no meio.
</details>

### Missão 4: um código, um voto

Quantos votos estão repetidos? Quando eles aconteceram e por quê? Aplique a regra da feira. Quem venceria, se este fosse o único problema?

<details>
<summary>Dica</summary>

Antes de procurar as repetições, decida que coluna identifica um eleitor e em que ordem a tabela precisa estar.
</details>

### Missão 5: quem é quem

Quais nomes escritos nos votos não existem nas inscrições? Descubra a que torta cada um pertence e anote a **evidência** de cada junção. Se não houver como provar, não junte.

<details>
<summary>Dica</summary>

Primeiro, tire o começo `torta de`, que não muda o sentido. Depois, faça um `merge` com `indicator=True` e veja o que ficou sem par. Para o resto, as respostas estão nas anotações e nos depoimentos.
</details>

### Missão 6: o resultado

Com a regra do código e os nomes corrigidos, quem ganhou? Faça um gráfico de barras empilhadas com o total de cada concorrente, separando os votos com o nome da inscrição dos votos com outro nome. Só conta como nome da inscrição o que está escrito igual, sem considerar maiúsculas e espaços: um acento a menos já é outro nome. O que o gráfico mostra?

### Missão 7: e se parássemos antes?

Monte uma tabela com as três tortas mais votadas na Missão 6 em quatro situações: resultado oficial, só sem repetidos, só com os nomes juntos e com as duas correções. O que ela ensina?

Depois, teste a proposta do conselho. Jogue fora os votos de novembro e veja quem venceria de dois jeitos: com a conta de Walter e com as duas correções.

<details>
<summary>Dica</summary>

São sempre as mesmas contas, com tabelas e colunas diferentes. Uma função evita repetir o código.
</details>

### Missão 8: o veredito

- **Walter trapaceou?** As repetições favoreceram Dorothy mais do que as outras? Onde ele estava quando elas aconteceram?
- **O resultado é firme?** Os votos que ficaram sem dona poderiam mudar a vencedora?

Esta missão não tem dica: você já usou tudo de que precisa.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
De onde vieram os votos de novembro, e como eu provei:
Quem ganhou, e com quantos votos:
O que cada correção mudou:
Nomes que eu juntei, e a evidência de cada um:
Votos que eu não consegui atribuir, e o efeito deles:
O que os dados dizem sobre Walter:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que eu recomendo ao conselho, para agora e para o próximo ano:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra quem ficou com a fita azul.

---

Os personagens, a cidade, a feira e os dados são fictícios.
