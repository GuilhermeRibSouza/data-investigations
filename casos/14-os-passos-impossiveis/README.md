# Caso 14: Os passos impossíveis

**Nível:** avançado em Power BI ou Tableau · **Ferramenta:** Power BI ou Tableau

**Você vai praticar:** juntar e limpar arquivos, tirar repetições, contas que ignoram ou fixam filtros (`ALL` e `ALLEXCEPT`, no Power BI, e `FIXED`, no Tableau), parâmetros e navegação do resumo ao detalhe

**Antes deste caso:** você precisa saber ligar tabelas e criar contas com condição. Se ainda não sabe, comece pelo [Caso 13](../13-as-meias-sem-par/README.md).

## A história

Segunda-feira, 31 de maio de 2027. Em Ponta do Caju, no litoral do Brasil, acabou o Desafio da Orla. Durante oito semanas, 40 moradores andaram com um contador de passos no bolso. Quem desse mais passos ganharia uma rede bordada à mão e um ano de água de coco.

Na lista final, quem lidera é **dona Nair**, de 78 anos. Pelos registros, ela andou uns 14 quilômetros **por dia**.

Em segundo lugar ficou **Evaldo**, o relojoeiro, que pediu a desclassificação dela: "Ninguém dessa idade anda tanto." A entrega do prêmio é no sábado, e meia cidade já concorda com ele.

Dona Nair não se defendeu. Só disse: "Pois olhem os meus. E olhem os de todo mundo."

**Sua tarefa:** descobrir se os passos de dona Nair são verdadeiros e dizer quem merece a rede.

## O que há de novo

Até aqui, os arquivos chegavam limpos. Desta vez, não. No meio do desafio, o aplicativo mudou, e cada versão exportou os dados do seu jeito. As pessoas digitaram o próprio código como quiseram. E, quando o sinal do celular falhava, a mesma caminhada podia ser enviada **duas vezes**.

Ninguém fez isso por mal. Mas, antes de julgar alguém, você vai ter que arrumar a casa.

## Como começar

1. Baixe os quatro arquivos `.csv` para uma pasta. Guarde a [prova_lacrada.txt](prova_lacrada.txt) em **outra**, sem abrir.
2. Abra a [aula](aula.md) e siga a partir da Etapa 0. Ela traz o passo a passo no Power BI e no Tableau.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. E deixe a `prova_lacrada.txt` fechada até a última missão.

## Os dados

O desafio foi de 5 de abril a 30 de maio de 2027. Cada linha dos dois primeiros arquivos é uma caminhada enviada.

**[app_antigo.csv](app_antigo.csv)**, com 1.675 linhas, das quatro primeiras semanas, e **[app_novo.csv](app_novo.csv)**, com 1.559 linhas, das quatro últimas:

| No aplicativo antigo | No novo | O que contém |
|---|---|---|
| `registro` | `registro` | O número do envio, como `A0001` ou `N0001`. Cada envio ganha um número novo |
| `participante` | `codigo` | O código da pessoa, digitado por ela |
| `data` | `data` | O dia |
| `inicio` | `inicio` | A hora em que a caminhada começou, como `07h05` |
| `minutos` | `segundos` | A duração. Atenção à unidade |
| `passos` | `passos` | Quantos passos |
| `metros` | `metros` | A distância calculada pelo aplicativo |

**[participantes.csv](participantes.csv)**, com 40 linhas: `pessoa` (o código, como `P01`), `nome`, `idade`, `bairro` e `ocupacao`.

**[dias.csv](dias.csv)**, com 56 linhas: `dia`, `semana` (de `S1` a `S8`), `dia_semana` e `tempo` (`chuva` ou `seco`).

O regulamento:

- **Vale todo passo** dado pela própria pessoa: na rua, em casa, no trabalho ou dançando.
- **Cada pessoa** pode gravar com o contador de bolso, com o próprio celular ou com os dois. Tudo entra no mesmo código.
- **O contador** grava só enquanto a pessoa manda gravar. Ele não sabe onde está nem quem o carrega.
- **Os testes** de quem instalou o aplicativo usam o código `TESTE` e não contam.

O que se diz por lá:

- **Evaldo, relojoeiro:** "Eu ando o normal, com constância. Já dona Nair, francamente."
- **Dona Nair, cozinheira:** "Entrego marmita a pé, no morro, faz 40 anos. E sexta tem forró. O celular é que é ruim: às vezes eu aperto 'enviar' e não sei se foi."
- **Regina, professora de academia:** "Chuva não me segura. Tenho esteira."
- **Davi, corredor:** "Eu corro, ué. Claro que o meu ritmo é alto."
- **Sérgio, carteiro:** "Subo o morro todo dia e sempre cruzo com dona Nair. Com o Evaldo, só cruzo na porta da oficina."

## As missões

A [aula](aula.md) ensina cada recurso antes de você precisar dele. Cada missão tem uma dica só, e nenhuma traz a fórmula pronta.

### Missão 1: arrume a casa

Junte os dois arquivos em uma tabela só, com uma coluna de código limpa e a duração em minutos. Depois de tirar os testes, quantos envios sobram? Os códigos correspondem a 40 pessoas, nem mais nem menos?

<details>
<summary>Dica</summary>

Se aparecerem mais de 40, ainda há códigos com espaço ou letra minúscula.
</details>

### Missão 2: a lista da cidade

**Ainda sem tirar as repetições**, some os passos por `nome`. Quem são os dois primeiros, e com que diferença? É a lista que Evaldo viu. **Anote** os envios e os passos dos cinco primeiros: depois da limpeza, esses números somem.

<details>
<summary>Dica</summary>

Uma tabela com `nome`, a contagem de `registro` e a soma de `passos` basta. Ordene pelos passos.
</details>

### Missão 3: a lista limpa

Agora, conte cada caminhada uma vez só. Quem, entre os primeiros, perdeu mais passos com a limpeza? Quem passou para o primeiro lugar? Isso prova que Evaldo tinha razão?

<details>
<summary>Dica</summary>

Compare a quantidade de envios de cada pessoa com a de caminhadas. E releia o que dona Nair disse sobre o celular.
</details>

### Missão 4: dona Nair é um ser humano?

Um total alto pode vir de três lugares: **mais** caminhadas, caminhadas **mais longas** ou passos **mais rápidos**. Compare dona Nair com a média de todos nos três. De onde vem o total dela? Há algo de impossível nisso?

<details>
<summary>Dica</summary>

Crie o `ritmo`, em passos por minuto. Para a média de todos aparecer ao lado da média de cada pessoa, use uma conta que ignore o participante, como na Etapa 3 da aula.
</details>

### Missão 5: e quando chove?

Compare os passos **por dia de chuva** com os passos **por dia seco**, para cada pessoa. Quem quase não diminui? Há uma explicação para cada um?

<details>
<summary>Dica</summary>

É a mesma ideia do fim de semana, na Etapa 3. Leia de novo o que cada um disse.
</details>

### Missão 6: um limite que se move

Crie um parâmetro com a **duração mínima** da caminhada, em minutos. Mostre, para cada pessoa, a diferença entre o ritmo mais alto e o mais baixo, só nas caminhadas que passam desse mínimo. Aumente o mínimo aos poucos, de 0 até 120. O que acontece?

<details>
<summary>Dica</summary>

Mostre também **quantas** caminhadas sobram de cada pessoa. Uma diferença pequena com duas ou três caminhadas não quer dizer nada.
</details>

### Missão 7: do resumo ao detalhe

Monte um painel em que um clique em uma pessoa leve às caminhadas dela, uma a uma, com a data e o ritmo. Compare o suspeito com dona Nair.

Que tipo de caminhada só ele tem? Ela aparece durante o desafio inteiro? O que há de diferente nos dias em que ela não aparece?

<details>
<summary>Dica</summary>

Um gráfico de dispersão, com o dia em um eixo e o ritmo no outro, e um ponto para cada caminhada. A Etapa 5 da aula mostra como pôr o dia no eixo em cada ferramenta.
</details>

### Missão 8: a classificação justa

Refaça a classificação sem os passos que não são de gente. Quem ganha a rede? Em que lugar fica cada um dos dois?

Antes de abrir a prova, escreva o que você acha que o contador estava fazendo, com o **número** que sustenta a sua ideia. Só depois abra a [prova_lacrada.txt](prova_lacrada.txt) e compare.

<details>
<summary>Dica</summary>

O que é capaz de repetir o mesmo movimento por horas, sem acelerar nem cansar? E onde ele encontraria isso?
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Quem merece a rede:
De onde vêm os passos de dona Nair:
O que a limpeza mudou, e por que ela quase me enganou:
O que não é humano nos passos do outro:
Os dias que confirmaram a suspeita:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que o próximo desafio deveria mudar:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, a cidade, o desafio e os dados são fictícios.
