# A resposta de Seu Valter

> **Só leia depois da Missão 5.** Este arquivo conta uma parte do que aconteceu.

Você encontrou Seu Valter na portaria e explicou: quatro das cinco quedas aconteceram no **intervalo de um jogo do Brasil**, na Copa do Mundo. Ele ouviu até o fim, tirou os óculos e foi buscar um papel:

> Bonita a história. Agora me escute.
>
> **Primeiro:** eu fiz a conta. Com o forno ligado, a luz cai **22 vezes mais** por hora do que com ele desligado. E a moça tem mais encomendas em dia de jogo, ela mesma contou. Então, o jogo não derrubou nada. Ele só fez o forno trabalhar mais!
>
> **Segundo:** em 5 de dezembro, o Brasil jogou às quatro da tarde. Teve intervalo, teve pipoca, teve tudo. E a luz **não caiu**. Se a culpa fosse do intervalo, teria caído.
>
> Me responda essas duas, e eu rasgo a multa na frente de todo mundo.

A conta dele está **certa**, e o que ele diz de 5 de dezembro também. O problema é o que ele conclui.

Edvaldo, o porteiro, ouviu tudo e ofereceu ajuda. Ele tem, atrás do balcão, a tabela da Copa, com **todos os jogos** até 14 de dezembro, e não só os do Brasil. Ela está no arquivo [tabela-do-edvaldo.csv](tabela-do-edvaldo.csv).

| Coluna | O que contém |
|---|---|
| `comeco` | Dia e hora em que o jogo começou, no horário de Salvador |
| `jogo` | As duas seleções |

*"No jogo dos outros, a dona do 302 também assa bolo"*, ele disse, e voltou para a portaria.

**As regras da comparação**, para todo mundo medir do mesmo jeito:

- Use **todos** os horários da tabela, de manhã e à tarde.
- Em cada um, olhe do minuto **45 ao 65** depois do começo, que é onde cai o intervalo. O forno conta como ligado se estava ligado no minuto 50.
- Conte só as quedas que aconteceram dentro dessa janela.
- Deixe 5 de dezembro no grupo dele. Não o tire por ter dado um resultado diferente: explique-o.

➡️ Volte ao [guia do caso](README.md) e faça a **Missão 6**. A Etapa 6 da [aula](aula.ipynb) mostra como montar uma comparação justa.
