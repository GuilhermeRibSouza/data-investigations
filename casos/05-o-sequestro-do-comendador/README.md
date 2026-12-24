# Caso 05: O sequestro do Comendador

**Nível:** difícil · **Ferramenta:** SQL (SQLite)

**Você vai praticar:** tudo o que aprendeu até aqui

**Antes deste caso:** resolva os quatro primeiros. Esta é a prova final de SQL: não há comandos novos, dicas nem lista de missões. Se quiser se aquecer, leia a [preparação](aula.md).

## A história

Na madrugada de domingo, 18 de outubro de 2026, o Comendador Alcides, anão de jardim e mascote do Edifício Jabuticabeira, sumiu durante a festa de 80 anos de dona Zulmira, que tinha começado no sábado à noite. No lugar dele, ficou um pedestal vazio. No elevador, apareceu um bilhete:

> *Estou com o Comendador. Quero 30 brigadeiros na escada do térreo até as 18h. Nada de beijinho.*
>
> *O Sequestrador*

O jardim só tem uma entrada, um portão que abre com chaveiro eletrônico. Eunice, a síndica, tirou o relatório da noite: **ninguém passou pelo portão entre meia-noite e uma da manhã.** Só que, à meia-noite e dez, o Comendador ainda aparecia em uma foto e, à meia-noite e quarenta e um, já não estava lá.

Eunice não sabe explicar o portão, mas já tem um culpado. Valdir, do 302, reclamou do anão em três assembleias, e o bilhete foi impresso com o usuário dele. A reunião de condomínio está marcada para as 11h.

**Sua tarefa:** descobrir o que aconteceu com o Comendador antes da reunião.

## Como começar

1. Baixe o arquivo [caso05.db](caso05.db).
2. Abra-o no [DB Browser for SQLite](https://sqlitebrowser.org/).
3. Rode uma consulta de teste:

```sql
SELECT * FROM pessoas;
```

Se apareceram 20 pessoas, está tudo pronto.

> Não abra o `gabarito.md` nem o `gerar_banco.py` antes de terminar: os dois contam o final.

## Os dados

Os dados vão de 21/09/2026 a 18/10/2026, às 10h, quando foram extraídos.

| Tabela | O que contém | Colunas |
|---|---|---|
| `pessoas` | Moradores e o porteiro da noite | `id`, `nome`, `nascimento` (ano), `apartamento`, `papel` |
| `caderno_chaveiros` | As entregas de chaveiro, como foram escritas à mão | `id`, `data` (`DD/MM/AAAA`), `chaveiro` (o número), `entregue_a`, `motivo` |
| `acessos` | Registros dos leitores de chaveiro | `id`, `leitor` (`portaria`, `jardim`, `escritório` ou `oficina`), `horario`, `chaveiro`, `direcao` (`entrada` ou `saida`) |
| `elevador` | As viagens do elevador | `id`, `horario`, `chaveiro`, `origem`, `destino`, `peso_kg` (tudo o que estava na cabine) |
| `impressoes` | O que saiu da impressora do escritório | `id`, `horario`, `usuario`, `paginas` |
| `fotos` | Fotos da festa e da manhã seguinte | `id`, `horario`, `autor_id`, `descricao` |
| `patrimonio` | Os bens do condomínio | `id`, `item`, `local`, `peso_kg`, `desde` |
| `depoimentos` | O que as pessoas contaram | `id`, `pessoa_id`, `texto` |

Como funciona:

- **Horários** estão no formato `AAAA-MM-DD HH:MM`. As fotos usam a hora do celular, acertada pela internet.
- **Chaveiros** mudam de mão. Quando um falha, a pessoa o devolve e recebe outro; o antigo é consertado e volta a circular. Cada entrega vale a partir do dia anotado no caderno, até que o mesmo chaveiro seja entregue a outra pessoa.
- **No `leitor` da portaria**, `entrada` é entrar no prédio. Nos outros, é entrar no jardim, no escritório ou na oficina.
- **No elevador**, os andares vão de 1 a 6, `0` é o térreo e `-1` é o subsolo, onde fica a oficina. O jardim e o escritório ficam no térreo. O primeiro número do apartamento é o andar. O elevador só anda com um chaveiro, e o peso pode variar 1 kg para mais ou para menos.
- **A escada** vai do subsolo ao 6º andar e não tem leitor.
- **Na impressora**, cada pessoa digita o próprio nome de usuário. Não há senha.

## O que Eunice precisa saber

Responda na ordem que quiser:

1. Quando o Comendador saiu do jardim, e como alguém passou pelo portão se o relatório não mostra ninguém?
2. Com quem estava o chaveiro usado para levá-lo?
3. Onde ele provavelmente está agora, às 10h?
4. Quem provavelmente imprimiu o bilhete? É a mesma pessoa que levou o Comendador?
5. O que há contra Valdir, e o que resta depois da sua investigação?

**A regra da casa:** nenhum nome vai para a reunião com base em uma única fonte. Para cada acusação, traga pelo menos duas evidências independentes, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Duas consultas sobre os mesmos registros contam como uma só.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que aconteceu com o Comendador, em ordem:
Por que o relatório do portão não mostrava ninguém:
Com quem estava o chaveiro, e quais evidências independentes apoiam isso:
Onde o Comendador provavelmente está:
De onde veio o bilhete:
O que eu diria sobre Valdir na reunião:
O que corrigi nos dados, e como sei que a correção está certa:
Minha confiança (baixa, média ou alta) em cada resposta, e por quê:
O que os dados não mostram:
O que o condomínio deveria mudar:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Personagens, prédio e dados são fictícios.
