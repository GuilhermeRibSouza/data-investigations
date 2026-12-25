# Caso 15: O mel que evaporou

**Nível:** difícil · **Ferramenta:** Power BI ou Tableau

**Você vai praticar:** tudo o que aprendeu até aqui, e um painel para mostrar a outras pessoas

**Antes deste caso:** resolva os Casos 11 a 14. Esta é a prova final de Power BI e Tableau: não há comandos novos, dicas nem lista de missões. Se quiser se aquecer, comece pela [preparação](aula.md).

## A história

Segunda-feira, 18 de outubro de 2027. Em Clover Ridge, cidadezinha de Vermont, nos Estados Unidos, 24 apicultores levam o mel para a mesma cooperativa. Ela pesa os baldes, enche os potes e divide o dinheiro.

Neste ano, a conta não fecha. Pelos registros, entraram **794 libras de mel a mais** do que saíram em potes.

Harold Finch, o tesoureiro, montou um painel e achou uma culpada. **June Hollis**, que cuida da recepção há 20 anos, alterou 14 entregas depois de prontas. Ela admite que alterou, mas não diz por quê. Na cidade, a piada é que foi o urso.

![Painel de Harold: faltam 794 libras; June fez 14 alterações, que somam 568 libras](imagens-aula/painel-do-harold.png)

A assembleia é no sábado, e esse painel vai aparecer no telão. Harold é duro, mas é justo: disse que troca o painel se alguém trouxer um melhor.

**Sua tarefa:** descobrir para onde foi o mel e refazer o painel que a assembleia vai ver.

## Como começar

1. Baixe os oito arquivos `.csv` para uma pasta.
2. Abra a sua ferramenta, Power BI Desktop ou Tableau. Se ainda não instalou, veja como no [Caso 11](../11-os-picoles-de-uva/README.md).
3. Se quiser, passe pela [preparação](aula.md). Ela mostra como ligar as tabelas e onde rever cada recurso, sem dar pistas.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final.

## Os dados

Há duas safras: a de 2026 e a de 2027, sempre de junho a outubro.

| Arquivo | O que contém |
|---|---|
| [balanca_antiga.csv](balanca_antiga.csv) | 508 linhas: as entregas até 31 de julho de 2027. `registro`, `entrega`, `apicultor`, `data`, `recebeu` e `libras` |
| [balanca_nova.csv](balanca_nova.csv) | 191 linhas: as entregas a partir de 2 de agosto de 2027. `registro`, `entrega`, `socio`, `data`, `recebeu` e `peso`, também em libras |
| [envase.csv](envase.csv) | 690 linhas: cada balde que virou potes. `entrega`, `data_envase`, `dias_no_galpao`, `marca` (a da tampa) e `libras_em_potes` |
| [apicultores.csv](apicultores.csv) | 24 linhas: `apicultor` (o código), `nome`, `marca_da_tampa`, `anos_na_cooperativa`, `colmeias_2026` e `colmeias_2027` |
| [dias.csv](dias.csv) | 306 linhas: `dia`, `safra` e `mes` |
| [galpao.csv](galpao.csv) | 137 linhas, só de 2027: `noite`, `cerca`, `baldes_a_noite` e `baldes_de_manha` |
| [alteracoes.csv](alteracoes.csv) | 21 linhas, só de 2027: `alteracao`, `entrega`, `data`, `hora`, `quem` e `campo` |
| [depoimentos.csv](depoimentos.csv) | 9 linhas: `pessoa`, `papel` e `depoimento` |

Como funciona a cooperativa:

- **Uma entrega** é um balde de mel, com um código só dele, como `E0001`. O `registro` é o número da linha que a balança enviou ao sistema.
- **A tampa** de cada balde leva pintada a marca do apicultor. A lista de marcas está em `apicultores`.
- **A recepção** pesa o balde e anota de quem ele é. Na balança nova, o código do apicultor é digitado à mão.
- **O galpão** guarda os baldes até o envase, por alguns dias. À noite, uma cerca elétrica fica em volta dele. Alguém conta os baldes no fim do dia e de novo de manhã.
- **O envase** abre um balde de cada vez, até o fim, e pesa o mel já nos potes. A última safra terminou em 15 de outubro, com o galpão vazio.
- **O sistema** guarda quem alterou uma entrega e qual campo mudou. Não guarda o que estava escrito antes.
- **O pagamento** é de 4 dólares por libra registrada no nome de cada um. O de 2027 só sai depois da assembleia.

> **Uma libra** (*pound*, ou `lb`) tem cerca de 450 gramas. É a unidade de peso do dia a dia nos Estados Unidos. Como tudo aqui está em libras, você não precisa converter nada.

## O que Harold precisa saber

Responda na ordem que quiser:

1. Por que a conta não fecha? A mesma explicação serve para **toda** a diferença?
2. Quanto mel foi perdido de verdade?
3. O urso tem alguma coisa a ver com isso?
4. O que June fez, e o que aconteceu com o mel daquelas 14 entregas?
5. O que deve ir para o telão no sábado, e o que deve ser conversado antes, em particular?

**A regra da casa:** nenhum nome vai para a reunião com base em uma única fonte. Para cada pessoa (ou urso) que você apontar, traga pelo menos duas evidências independentes, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Duas contas sobre os mesmos registros valem como uma só.

## O seu painel

Além da conclusão, faça **um painel de uma página** para substituir o de Harold. Ele vai para um telão, diante de pessoas que nunca abriram uma planilha:

- alguém deve entender a mensagem principal em **um minuto**;
- use no máximo três gráficos;
- o título deve dizer o que você descobriu, e não só o assunto;
- as partes devem somar o total. Se alguma libra couber em duas partes, escolha uma e diga qual.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
As partes da diferença, em libras, somando 794:
Como eu testei cada parte:
Quanto mel foi perdido de verdade, e como:
O urso, com que evidências independentes:
O que June fez, com que evidências independentes:
Por que o painel de Harold convencia, e onde ele errava:
O que corrigi nos dados, e como sei que a correção está certa:
Minha confiança (baixa, média ou alta) em cada resposta, e por quê:
O que os dados não mostram:
O que a cooperativa deve mudar, e o que eu deixaria fora do telão:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Os personagens, a cooperativa e os dados são fictícios.
