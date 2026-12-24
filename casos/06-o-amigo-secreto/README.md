# Caso 06: O amigo secreto

**Nível:** básico, não exige saber Python · **Ferramenta:** Python

**Você vai praticar:** variáveis, listas, `for`, `if`, dicionários, conjuntos, textos, arquivos e funções

**Antes deste caso:** você não precisa saber Python. Se ainda não fez os casos de SQL, também dá para começar por aqui.

## A história

Sábado, 19 de dezembro de 2026. Na festa de fim de ano do Coral Bem-te-vi, chega a hora do amigo secreto. São 16 participantes, e cada um deve ganhar um presente.

Dorinha ganha **dois**. Caetano não ganha **nenhum**.

O grupo de mensagens já tem um suspeito: Nilo foi visto saindo mais cedo com um pacote debaixo do braço. Amália, que organizou tudo, conferiu a mesa três vezes e não entende o que houve. Ela separou o sorteio, a lista de presentes e a conversa do grupo, e pede a sua ajuda antes da reunião de segunda-feira.

**Sua tarefa:** descobrir por que Caetano ficou sem presente e dizer quanta certeza os dados permitem ter.

## Por que Python?

Tabelas são o forte do SQL. Só que a pista principal deste caso é uma **conversa**, um texto escrito por gente. Além disso, as pessoas trocaram de papelzinho várias vezes, e cada troca depende da anterior. Em Python, dá para ler o texto linha por linha e repetir os acontecimentos na ordem.

## Como começar

A aula é um **notebook**: uma página que mistura texto e código, e o código roda ali mesmo.

**No navegador, sem instalar nada:** abra a [aula no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/06-o-amigo-secreto/aula.ipynb). É gratuito e pede uma conta Google. Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso e abra o [aula.ipynb](aula.ipynb) no VS Code, com as extensões Python e Jupyter, ou no JupyterLab.

A primeira célula da aula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md` nem o `gerar_dados.py` antes de terminar: os dois contam o final.

## Os dados

| Arquivo | O que contém | Colunas ou formato |
|---|---|---|
| [sorteio.csv](sorteio.csv) | Quem cada pessoa tirou no sorteio original | `pessoa`, `tirou` |
| [presentes.csv](presentes.csv) | O que chegou à mesa da festa, anotado por Amália | `numero`, `para`, `descricao`, `embrulho` |
| [conversa.txt](conversa.txt) | A conversa do grupo, de 05/12 a 20/12/2026, exportada do celular de Amália | `DD/MM/AAAA HH:MM - Autor: texto` |

Como funciona:

- **Para trocar de papelzinho,** uma pessoa escreve `TROCA com Fulano`. A troca só vale quando a outra responde `FECHADO com Fulana`. Quem muda de ideia escreve `CANCELA com Fulano`. As regras não dizem se o cancelamento precisa de resposta.
- **Numa troca,** cada um fica com o nome que o outro tinha **naquele momento**, que pode já ter vindo de outra troca.
- **Uma mensagem pode ter mais de uma linha.** Só a primeira linha começa com data e hora.
- **Avisos do aplicativo,** como `Davi saiu do grupo`, têm data e hora, mas não têm `Autor:`.
- **A lista de presentes** diz para quem cada um era, mas não quem o deu.

## As missões

Resolva cada uma no notebook, na célula reservada para ela. Tente antes de abrir a dica.

### Missão 1: leia a conversa

Abra `conversa.txt`, conte quantas linhas ele tem e mostre todas. Leia com calma, como quem lê a conversa de um amigo. O que chama a sua atenção? O que já é fato e o que é só acusação?

<details>
<summary>Dica</summary>

`arquivo.read().splitlines()` devolve uma lista com as linhas. Um `for` mostra uma de cada vez.
</details>

### Missão 2: conte o que chegou

Carregue `sorteio.csv` e `presentes.csv`. Quantos participantes há? E quantos presentes chegaram? O que essa comparação sugere? E o que ela, sozinha, não prova?

<details>
<summary>Dica</summary>

`list(csv.DictReader(arquivo))` devolve uma lista de dicionários, um por linha. Use `len` nas duas listas.
</details>

### Missão 3: quem ganhou quantos?

Conte os presentes de cada participante e mostre quem não ganhou exatamente um. Depois, procure na lista o pacote que Nilo levou. Para quem ele era?

<details>
<summary>Dica 1</summary>

Comece com um dicionário em que **todos** os participantes têm zero. Assim, quem não ganhou nada também aparece.
</details>

<details>
<summary>Dica 2</summary>

Na conversa, Feliciano descreve o embrulho do pacote.
</details>

### Missão 4: o sorteio estava certo?

Verifique se alguém ficou de fora do sorteio, se alguém saiu duas vezes e se alguém tirou a si mesmo.

<details>
<summary>Dica</summary>

Compare o conjunto (`set`) de quem participou com o conjunto de quem foi sorteado. Para a última, use um `for` com um `if`.
</details>

### Missão 5: organize a conversa

Transforme as linhas do arquivo em uma lista de mensagens. Cada mensagem é um dicionário com `quando`, `autor` e `texto`. Nos avisos do aplicativo, use `"sistema"` como autor. Você deve chegar a **52 mensagens**.

<details>
<summary>Dica 1</summary>

Uma linha começa uma mensagem nova quando `linha[16:19] == " - "`. Se não for assim, ela continua a mensagem anterior.
</details>

<details>
<summary>Dica 2</summary>

`mensagens[-1]` é a última mensagem da lista. Acrescente a ela `"\n" + linha`, para guardar a quebra de linha.
</details>

### Missão 6: refaça as trocas

Comece pelo sorteio e aplique, na ordem, todas as trocas que valeram. São **cinco**. Por enquanto, deixe os cancelamentos de lado. No fim, quem deveria comprar para Dorinha? E para Caetano?

<details>
<summary>Dica 1</summary>

Qual das palavras, `TROCA` ou `FECHADO`, mostra que uma troca valeu? Procure em **todas** as linhas de cada mensagem.
</details>

<details>
<summary>Dica 2</summary>

Escreva uma função que recebe a situação atual e duas pessoas, e troca os nomes delas. Trabalhe em uma cópia do sorteio.
</details>

### Missão 7: a história de um cancelamento

Alguém tentou cancelar uma das trocas. Quem, e quando? Quem precisava saber? O que essa pessoa pôde ler no grupo?

> **Como o aplicativo funciona:** quem sai do grupo não vê o que foi escrito na sua ausência, nem depois de voltar.

<details>
<summary>Dica</summary>

Use `enumerate` para achar as posições do cancelamento e dos avisos de quem saiu e voltou. Depois, compare as posições.
</details>

### Missão 8: teste a sua explicação

Cada uma das duas pessoas da troca cancelada pode ter agido como se a troca **valesse** ou como se tivesse sido **desfeita**. São quatro combinações. Simule cada uma e conte quantos presentes cada participante ganharia. Quais delas reproduzem a festa?

Essa simulação supõe que todas as outras trocas foram cumpridas. Por isso, ela não basta: procure uma **segunda evidência** de quem deu os dois presentes de Dorinha, que não dependa das trocas.

<details>
<summary>Dica 1</summary>

Na Missão 6, veja quem cada uma das duas pessoas tinha **antes** dessa troca. Em cada simulação, comece com `situacao.copy()` e mude só o nome que cada uma das duas tirou.
</details>

<details>
<summary>Dica 2</summary>

Antes da festa, algumas pessoas comentaram o próprio presente no grupo. Compare o que disseram com `presentes.csv`.
</details>

### Desafio extra (opcional)

E se outra troca, além da cancelada, também não tiver sido cumprida pelos dois lados? Procure outra versão que reproduza a festa. Que evidência separa essa versão da sua?

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que provavelmente aconteceu:
Evidências:
O que eu diria sobre Nilo:
Outras explicações possíveis:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que eu mudaria nas regras do próximo amigo secreto:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, o coral e os dados são fictícios.
