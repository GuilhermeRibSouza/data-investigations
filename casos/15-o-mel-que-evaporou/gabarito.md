# Gabarito do Caso 15

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os gráficos foram feitos à parte, para você comparar a forma e os números.

**Resumo:** são histórias diferentes somadas em um número só. Uma balança pesa demais, um urso leva alguns baldes e uma pessoa dá o que é dela, escondida.

## Primeiro, o número de Harold

Juntando as duas balanças, com os códigos limpos e **sem tirar nada**, a safra de 2027 fica assim:

| | Libras |
|---|---|
| Recebido, segundo os registros | 11.218 |
| Em potes | 10.424 |
| **Diferença** | **794** |

É o número do painel. Em 2026, a diferença foi de 130 libras, ou 1,1% do que entrou. Então, **um pouco** de diferença é normal: é a cera que fica no filtro, como contou Nell.

As contas básicas:

- **No Power BI:** `Mel recebido = SUM(entregas[libras])`, `Mel em potes = SUM(envase[libras_em_potes])` e `Diferença = [Mel recebido] - [Mel em potes]`
- **No Tableau:** crie `Peso` com `IFNULL([Libras], [peso])`. A diferença é `SUM([Peso]) - SUM([Libras Em Potes])`. Depois de tirar as repetidas, troque `Peso` por `Peso unico`

## Pergunta 1: por que a conta não fecha?

### Parte 1: baldes registrados duas vezes

Há 344 linhas em 2027, mas só 340 códigos de `entrega`. Quatro entregas foram enviadas duas vezes, todas pela balança nova. Os dois registros vêm um logo depois do outro, iguais em tudo. Pete deu a pista: a internet de lá falha. Provavelmente, a balança enviou de novo o que já tinha chegado.

São **128 libras** que nunca existiram.

Anote esse número antes de limpar. Depois:

- **No Power BI:** no editor, selecione só a coluna `entrega` e use **Remover Duplicadas** (*Remove Duplicates*).
- **No Tableau:** crie `Valido`, que marca a primeira linha: `[Registro] = {FIXED [Entrega] : MIN([Registro])}` e use só o peso dela: `Peso unico = IF [Valido] THEN [Peso] END`.

### Parte 2: a balança que pesa o balde

Mostre a diferença **por balde**, mês a mês, sem os cinco baldes que não foram envasados. Eles aparecem no segundo gráfico: clique em cada um com o botão direito e escolha **Excluir** (*Exclude*).

![Colunas da diferença média por balde em 2027: meia libra em junho e julho, e mais de duas a partir de agosto](imagens/por-balde.png)

Ela salta de 0,5 para 2,4 libras em agosto. A balança nova chegou no dia 2 daquele mês.

Agora, um ponto para cada balde, com o peso em um eixo e a diferença no outro:

![Dispersão do peso registrado pela diferença: uma faixa entre 0 e 1 na balança antiga, outra entre 2 e 3 na nova, e cinco pontos soltos no alto](imagens/pontos.png)

Este gráfico conta quase tudo. Na balança antiga, a diferença é 0 ou 1. Na nova, é 2 ou 3, **com o balde cheio ou quase vazio**. Se o mel estivesse sendo tirado ou evaporasse, um balde maior perderia mais. Uma diferença que não muda com o tamanho vem do aparelho.

Duas libras são exatamente o peso do balde vazio, segundo Abe. A balança nova pesa o mel **com o balde**. Na velha, "eram três passos": um deles, provavelmente, era descontar o balde.

São 183 baldes envasados que passaram por ela. Vezes 2, dá **366 libras** que também nunca existiram.

### Parte 3: cinco baldes sem envase

Os cinco pontos soltos no alto são entregas sem nenhuma linha em `envase`. O balde inteiro sumiu. Somam **157 libras**, e são o assunto da Pergunta 3.

### Parte 4: o filtro

Sobram **143 libras** de cera no filtro, ou 1,4% do mel que foi envasado. Em 2026, foi 1,1%. É o normal.

### A conta fecha

| Parte | Libras | O que é |
|---|---|---|
| Peso do balde | 366 | Nunca existiu |
| Entregas repetidas | 128 | Nunca existiram |
| Baldes que sumiram | 157 | Perda de verdade |
| Cera no filtro | 143 | Normal, todos os anos |
| **Total** | **794** | |

Quatro dos baldes que sumiram também passaram pela balança nova, e as 8 libras de balde deles cabem em duas partes. Aqui, ficaram com os sumidos. Se você as pôs no peso do balde, chegou a 374 e 149, e também está certo. O que importa é não contar duas vezes.

**62% do mel que "evaporou" nunca existiu.**

### O que foi testado e descartado

| Ideia | Teste, só com a balança nova | Resultado |
|---|---|---|
| O mel evapora no galpão (Rosa) | Diferença por balde, por `dias_no_galpao` | 2,4 libras até 4 dias e 2,4 com 5 ou mais. O tempo não importa |
| Alguém da recepção tira mel | Diferença por balde, por `recebeu` | June 2,4, Pete 2,3, Rosa 2,4. É igual para todos |
| Alguns apicultores são enganados | Diferença em **porcentagem**, por `nome` | Vai de 4,7% a 11,6%, mas só porque uns entregam baldes mais vazios. Por balde, é igual |

A última linha é uma armadilha: em porcentagem, Clara Whitman parece perder mais que o dobro de Leonard Hayes. Tirar 2 de um balde de 20 pesa mais do que tirar 2 de um de 50.

## Pergunta 2: quanto mel foi perdido de verdade?

Só o dos cinco baldes: 157 libras na balança. Quatro deles passaram pela balança nova, então o mel eram umas **149 libras**. É 1,4% da safra.

## Pergunta 3: e o urso?

Compare `baldes_a_noite` com `baldes_de_manha`, separando pela `cerca`:

| Cerca | Noites | Noites em que sumiu balde | Baldes sumidos |
|---|---|---|---|
| Ligada | 123 | 0 | 0 |
| Desligada | 14 | 4 | 5 |

Os sumiços foram nas noites de 20 de julho, 26 de agosto, 28 de setembro e 5 de outubro. Em **nenhuma** noite com a cerca ligada faltou um balde.

Três fontes independentes concordam:

1. **A contagem do galpão:** cinco baldes a menos, sempre com a cerca desligada.
2. **O envase:** cinco entregas que nunca chegaram lá, todas recebidas antes de uma dessas noites.
3. **Dale, o vizinho:** achou uma tampa mordida na manhã de 21 de julho e mais duas na de 29 de setembro. São exatamente as manhãs em que faltaram um e dois baldes. Para as outras duas noites, só há as duas primeiras fontes: ali, o urso é provável, mas a confiança é menor.

A piada da cidade estava certa, mas o urso só explica **20%** da diferença. E repare no contrário: em 10 noites com a cerca desligada, nada sumiu. Cerca desligada é uma oportunidade, e não uma certeza.

## Pergunta 4: o que June fez?

### O mel foi para os potes

Filtre as 14 entregas que June alterou. Elas somam 568 libras na balança e 544 nos potes. A diferença é de 24 libras, do tamanho esperado: balde e cera. **Todas foram envasadas.**

As 568 libras de Harold são 72% da diferença, mas isso é uma coincidência. São dois números de tamanho parecido, sem relação um com o outro.

### O que mudou foi o nome

O campo alterado é sempre `apicultor`. As 14 entregas estão no nome de **Walt Perkins**. Compare o mel com o número de colmeias:

![Barras de libras por colmeia em 2027: quase todos entre 34 e 47, June com 25 e Walt com 227](imagens/colmeia.png)

- **No Power BI:** `Libras por colmeia = DIVIDE([Mel recebido], SUM(apicultores[colmeias_2027]))`, com a safra filtrada
- **No Tableau:** `SUM([Peso unico]) / SUM([Colmeias 2027])`, com a safra filtrada

Walt tinha 22 colmeias em 2026 e só **3** em 2027. Mesmo assim, aparece com 680 libras. June tem as mesmas 26 colmeias de sempre, mas o mel dela caiu quase pela metade.

Devolva as 14 entregas a June, e os dois voltam ao normal: ela, com 46,8 libras por colmeia, e ele, com 37,3.

### A tampa confirma

A `marca` foi anotada no envase, por outra pessoa, em outro lugar. A de Walt é o **moinho**. Nas 14 entregas alteradas, a tampa tinha o **sino**, que é a marca de June. As três entregas dele que ninguém alterou têm o moinho.

Outras 5 entregas de 2027 têm tampa trocada, mas estão espalhadas entre pessoas diferentes. (No Tableau, elas só aparecem se houver uma conta na planilha.) Abe avisou que isso acontece às vezes. Catorze vezes, sempre as mesmas duas marcas, não é acaso.

São três evidências independentes: o número de colmeias, a marca na tampa e o que Walt disse sem perceber: "Este ano, quase não tive o que levar." Os registros dizem que ele levou 17 baldes.

**June não tirou mel de ninguém. Deu o dela.** Descontado o balde, são 550 libras, que valem cerca de 2.200 dólares.

E ela também errou. Mudou registros da cooperativa sem avisar ninguém, em um sistema de que todos dependem. A intenção era boa, mas quem confere as contas não tinha como saber.

## Pergunta 5: o que vai para o telão?

![Modelo de painel: título com a conclusão, barras com as quatro partes, a diferença por balde mês a mês e as noites com a cerca ligada e desligada](imagens/painel-modelo.png)

**O que vai:** as quatro partes da conta, a balança e a cerca. São problemas da cooperativa, e todos têm conserto.

**O que se diz sobre June:** que as 14 entregas foram conferidas e que todo aquele mel está nos potes. É o que basta para retirar a acusação, que foi pública.

**O que não vai:** o nome de Walt e o motivo das alterações. Antes da assembleia, alguém conversa com June e com Walt, em particular. O registro precisa ser corrigido ou autorizado, mas quem recebe ajuda não precisa descobrir isso em um telão.

### Confira o seu painel

- [ ] O título diz a conclusão, e não só "Diferença da safra de 2027".
- [ ] As partes somam 794, e dá para ver qual é a maior.
- [ ] As barras começam no zero, e cada número tem a unidade.
- [ ] Nenhum gráfico separa a diferença por pessoa sem necessidade.
- [ ] Há uma linha com o que não se sabe.
- [ ] Alguém de fora entendeu em um minuto.

O valor das entregas repetidas some depois da limpeza. Para mostrá-lo, use o número que você anotou antes, em uma caixa de texto ou em um cartão.

### Por que o painel de Harold convencia

Os números dele estavam **certos**. Faltavam 794 libras, June fez 14 alterações e elas somam 568. O erro estava no que o painel não mostrava: ele punha dois fatos lado a lado e deixava o leitor ligar os dois. Bastava uma pergunta para desfazer: "O mel dessas 14 entregas chegou aos potes?"

## Conclusão modelo

> **As partes da diferença:** 366 libras são o peso do balde, 128 são entregas repetidas, 157 são baldes que sumiram e 143 são cera no filtro. Somam 794.
>
> **Como testei:** a diferença por balde salta em agosto e é a mesma em qualquer peso. As repetidas têm o mesmo código. Os sumidos não aparecem no envase. A cera tem o tamanho de 2026.
>
> **Mel perdido de verdade:** cerca de 149 libras, em cinco baldes.
>
> **O urso:** a contagem do galpão, o envase e as tampas que Dale achou concordam. Só sumiu balde com a cerca desligada.
>
> **O que June fez:** passou 14 entregas dela para Walt, que perdeu 19 das 22 colmeias. As colmeias, as tampas e a fala dele concordam. Nenhuma libra sumiu com isso.
>
> **O painel de Harold:** fatos certos, ligação errada.
>
> **O que corrigi:** juntei as balanças, limpei os códigos, tirei quatro linhas repetidas e descontei 2 libras de cada balde da balança nova. Com isso, a diferença por balde volta ao que era em 2026.
>
> **Confiança:** alta para a balança, as repetidas e as 14 entregas. Alta para o sumiço com a cerca desligada. Média para alta para o urso em julho e em setembro, e média nas outras duas noites: ninguém o viu levar um balde.
>
> **O que os dados não mostram:** por que June não contou, se Walt sabia e quem mais passou pelo galpão naquelas quatro noites. O histórico também não guarda o nome antigo das entregas.
>
> **O que mudar:** zerar a balança com o balde vazio, recusar código repetido, pôr uma bateria na cerca e guardar o valor antigo de cada alteração. Fora do telão, eu deixaria Walt e o motivo de June.

## Epílogo

Na quarta-feira, Harold leu a investigação duas vezes. Depois, pôs um balde vazio na balança nova. O visor marcou 2. Ele ficou olhando para aquele número por um bom tempo.

Naquela mesma tarde, June foi até a casa de Walt com uma torta e contou tudo. Ele ouviu em silêncio, no meio das caixas vazias do quintal. "Achei que o sistema tinha se enganado", disse. "Eu ia devolver no sábado." Os dois riram, e a torta não durou até o jantar.

Na assembleia, o painel novo ficou no telão por um minuto, e ninguém precisou de explicação. Harold pediu a palavra. Disse que tinha mostrado números certos do jeito errado e pediu desculpas a June na frente de todos.

Depois, June pediu a palavra também. Contou só a parte dela: que tinha mexido em registros sem avisar e que isso não se faz. E propôs que a cooperativa tivesse um **fundo para quem perde as colmeias no inverno**, com regras e às claras. Foi aprovado sem nenhum voto contra. Ela fez a primeira contribuição, desta vez com recibo.

Na primavera, Walt recebeu 12 colmeias novas. Pintou um moinho em cada uma e, embaixo, um sino pequeno.

A cerca ganhou uma bateria. O urso ganhou um pote com o nome dele, que Dale deixa perto do riacho, bem longe do galpão. Todo ano, a tampa volta mordida.

## O que levar deste caso

- **Um total pode juntar várias histórias.** Antes de procurar um culpado, separe as partes.
- **Uma diferença constante aponta para o aparelho.** Quem tira mel não tira sempre a mesma quantidade.
- **Dois números parecidos podem não ter relação.** Procure o caminho que liga um ao outro.
- **Porcentagem também engana.** Um erro fixo parece maior em quem entrega menos.
- **Um registro alterado pede uma pergunta, e não uma sentença.** O que mudou, e quem ganhou com isso?
- **Mostrar é diferente de investigar.** Um bom painel responde a uma pergunta de cada vez e diz o que não sabe.
- **Pense em quem está no gráfico.** Uma verdade pode ser dita em particular.

Parabéns: você concluiu os cinco casos de Power BI e Tableau. Na próxima fase, as três ferramentas trabalham juntas.
