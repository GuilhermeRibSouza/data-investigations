# Caso 21: O que o gelo levou

**Nível:** muito difícil · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** tudo o que aprendeu, mais uma coisa nova: conversar com quem estava lá

**Antes deste caso:** termine os Casos 01 a 20. Este é o primeiro de uma série mais dura. Não há dicas nem lista de missões. A [preparação](aula.ipynb) ensina três técnicas novas, uma de cada ferramenta, e você decide onde usá-las.

> **O que é real e o que não é:** a história é fictícia. A fábrica, as pessoas, os barcos e a morte foram inventados. Mas a **cidade existe**, a **lei existe** e as **datas são de verdade**. Você pode, e deve, pesquisar sobre elas.

## A história

**Itajaí, Santa Catarina. Segunda-feira, 8 de dezembro de 2025.**

Quem te contratou foi a colônia de pescadores, com dinheiro de rifa. O pedido é de uma linha só: desde setembro, os barcos entregam o mesmo peixe de sempre e recebem menos. Ninguém sabe dizer por quê. A fábrica responde que é o gelo.

A fábrica é o **Frigorífico Vanzin**, o maior comprador do cais. Ela recebe o pescado, desconta o peso do gelo, paga o resto e congela. Quem conferia o peso na madrugada era **Nivaldo Brum**, conferente havia vinte e dois anos.

Nivaldo morreu em **12 de novembro**. O vigia achou o corpo às 5h40, na água, junto à rampa 3. O laudo diz afogamento, com uma pancada na cabeça compatível com queda. A delegacia fechou como acidente: ele teria saído mais cedo, descido até a rampa, que fica do lado de fora do muro, e escorregado. Chão molhado, noite escura, nenhum sinal de luta. A viúva diz que ele andava com um caderno de capa azul no bolso, anotando peso de barco. O caderno não apareceu.

A colônia não te pediu para investigar a morte. Te pediu para achar o dinheiro.

**Sua tarefa:** entender para onde foi o peso que falta. E ir até onde os registros levarem.

## Como começar

**No navegador, sem instalar nada:** abra a [preparação no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/21-o-que-o-gelo-levou/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` (se o Windows não achar o comando, use `py -m pip install pandas matplotlib ipykernel`) e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar. Reserve de dezoito a vinte e quatro horas, contando o painel, em cinco ou seis dias.

> Não abra o `gabarito.md`, o `gerar_dados.py`, o `verificar.py` nem a pasta `imagens` antes de terminar: eles contam o final. Os arquivos de `entrevistas` são para a sua IA ler, não você. O `defeso-reserva.md` é um plano B. Só abra se você **já souber** que norma procura e o site oficial não responder.

## As três ferramentas

Você vai precisar das três. Uma resposta sem a conta que leva a ela não está pronta.

| Ferramenta | O que ela faz neste caso | O que fica na entrega |
|---|---|---|
| **SQL** | Cruza as tabelas, soma, e põe registros de fontes diferentes na mesma linha do tempo | As consultas, no caderno |
| **Python** | Junta relógios diferentes, mede distância e velocidade, conta o que é normal e desenha | As contas e pelo menos três gráficos, no caderno |
| **Power BI ou Tableau** | Liga as tabelas e refaz a conta a cada clique | O arquivo do painel |

O caderno é a própria [aula](aula.ipynb): ela termina com uma célula em branco para cada pergunta, e outra que leva as tabelas para o painel.

## Os dados

O banco [caso21.db](caso21.db) tem quinze tabelas. As compras, o estoque e a produção cobrem de 1º de agosto a 12 de novembro de 2025. Os registros de crachá e as posições dos barcos cobrem só de 1º a 12 de novembro, da meia-noite do primeiro dia até o fim do último.

| Tabela | O que contém |
|---|---|
| `descargas` | 224 linhas, uma por viagem: `descarga`, `embarcacao`, as três horas do atracamento, `especie_declarada`, `peso_bruto_kg`, `gelo_declarado_kg` e `conferente` |
| `pagamentos` | 224 linhas: `descarga`, `peso_pago_kg`, `preco_kg` e `valor_reais` |
| `embarcacoes` | 14 linhas: `embarcacao`, `dono`, `mestre`, `comprimento_m`, `arqueacao_ab` e `rastreador` |
| `posicoes` | 3.456 linhas: `rastreador`, `hora_local`, `latitude` e `longitude`, de hora em hora, de 1º a 12 de novembro |
| `manutencao_rastreador` | 6 linhas: `data`, `embarcacao` e `servico` |
| `combustivel` | 8 linhas: `data_hora_local`, `embarcacao`, `litros` e `bomba` |
| `lotes` | 172 linhas: `lote`, `data_producao`, `especie` e `caixas_iniciais` |
| `estoque` | 490 linhas: `data`, `camara`, `lote`, `especie`, `caixas`, `kg`, `operacao` e `documento`. Entrada é positiva, saída é negativa |
| `producao` | 172 linhas, uma por espécie e por dia de trabalho: `dia`, `linha`, `especie`, `horas` e `toneladas` |
| `etiquetas` | 314 linhas do log da impressora de etiquetas: `data_hora_local`, `lote`, `caixas` e `usuario` |
| `cracha` | 870 linhas: `data_hora_local`, `pessoa`, `leitor` e `sentido` |
| `mare` | 12 linhas da tábua de maré: `data_hora_local`, `altura_m` e `tipo` |
| `pontos` | 8 linhas: `ponto`, `metros_da_barra` e `descricao` |
| `pessoas` | 22 linhas: `nome`, `funcao`, `turno` e `cracha` |
| `depoimentos` | 8 linhas: `pessoa`, `papel` e `depoimento` |

Como funciona o cais:

- **A descarga.** Há um berço de descarga só, o berço 2, e um barco por vez, grande ou pequeno. A carga é pesada inteira, com gelo, e o resultado é o `peso_bruto_kg`. O escritório lança depois o `gelo_declarado_kg`, desconta e paga o que sobra, ao preço da espécie declarada. O conferente do turno abre a descarga com a senha dele; o `fim_local` é a última pesagem, que a balança registra sozinha.
- **Os turnos.** Manhã, das 7h às 15h. Tarde, das 15h às 23h. Noite, das 23h às 7h. A linha de produção e a expedição não trabalham no domingo; o conferente vem se houver barco.
- **A linha.** O peixe comprado passa pela linha, é pesado sem gelo na tabela `producao`, congela e vira caixa no estoque.
- **Os preços por quilo** vêm da espécie: anchova vale dez vezes mais que mistura. **Mistura** é o peixe miúdo e misturado, que vira farinha ou isca.
- **As câmaras.** A câmara 1 guarda tudo; a câmara 2, só sardinha. As duas estavam vazias em 1º de agosto, depois da limpeza do ano. Cada caixa leva 20 quilos e uma etiqueta com o lote. O lote nasce no dia em que o peixe é congelado, e há um só por espécie e por dia.
- **O crachá** abre a portaria e as câmaras. Ele registra o sentido, mas não tira foto, e a portaria é a mesma para gente e para carro. Durante uma descarga, o portão do cais fica aberto para a tripulação, e ali não há leitor. O vigia não passa crachá nas rondas, que são por dentro.
- **Os rastreadores** são aparelhos de satélite exigidos por lei nos barcos grandes. Eles mandam a posição de hora em hora. O número do aparelho fica no cadastro da embarcação.
- **A hora** nos registros da fábrica e nas posições já está no horário local de Itajaí.
- **O rio.** A fábrica fica na margem do Itajaí-Açu, perto da foz. A tabela `pontos` diz a distância de cada lugar até a barra, que é a saída para o mar. Quando a maré vaza, a água do rio corre para a barra; quando enche, ela sobe. A tábua de maré é a do caso: não use a de verdade.

## As entrevistas

Quatro pessoas aceitaram falar com você: Sílvia Tomazzoni, Dorival Küster, Marlene Cardoso e Ivo Haas. Na pasta [entrevistas](entrevistas/) há um arquivo para cada uma.

**Como funciona:** envie **um arquivo por conversa** para a sua IA, seja ela paga ou gratuita, e converse. Envie sem ler: o arquivo diz como aquela pessoa reage, e ler antes estraga a conversa. Ela responde como aquela pessoa. Leia o [como-usar.md](entrevistas/como-usar.md) antes.

As regras do jogo:

- **Cada pessoa responde um número fixo de perguntas** e depois encerra. O número está no `como-usar.md`. Pergunta mal feita gasta uma resposta.
- **Ninguém sabe o caso inteiro.** Cada um sabe o seu pedaço, e vai dizer "não sei" no resto.
- **Eles podem mentir**, por medo, por vergonha ou por cálculo. Nada do que disserem é prova.
- **Nada se resolve só com entrevista.** Toda pista que importa pode ser confirmada nos registros. Se você só tem a palavra de alguém, você ainda não tem nada.
- Se você exigir a resposta do caso, vai receber o que aquela pessoa acredita. Não é o mesmo que a verdade.

Não precisa das quatro. Um bom detetive faz três perguntas certas e vai embora.

## O que a colônia precisa saber

Responda na ordem que quiser:

1. **O dinheiro.** Por que os barcos recebem menos desde setembro? Mostre quando começou, como você sabe, quanto cada barco deixou de receber, em reais, e quanto disso a colônia pode cobrar. O gelo que você tomar como normal é uma escolha sua: diga qual foi e por quê. Faça essa conta duas vezes, por caminhos separados: em Python, no caderno, e como medida, no painel. As duas têm que bater.
2. **A carga.** O peixe que está nas câmaras é o peixe que a fábrica comprou no cais? Se não for, diga o que mudou, quanto, em quais viagens, e para onde foi.
3. **A lei.** Uma parte desta história só vira problema para quem conhece a lei, e ela não está nos dados. Descubra qual é, e traga a norma pelo nome e número, com as datas e a área que ela cobre. Diga também quais barcos desta lista são obrigados a ter rastreador, e por quê.
4. **O álibi.** Dorival Küster, mestre do *Novo Horizonte*, diz que na noite de 11 para 12 de novembro estava pescando a 38 milhas náuticas da costa, e manda conferir no rastreador. O rastreador confirma. Confere mesmo? Mostre a conta e um gráfico, feitos em Python.
5. **A noite.** Os registros sustentam a conclusão de acidente? Monte a linha do tempo da noite de 11 para 12 de novembro, diga quem estava na fábrica depois da meia-noite e o que cada registro mostra que fez. Separe o que vai para a delegacia do que ainda é só suspeita, e explique a diferença.

**A regra da casa:** nenhum nome é apontado com base em uma fonte só. Para cada pessoa, máquina ou acontecimento que você afirmar, traga pelo menos **duas evidências independentes**, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Duas contas sobre a mesma tabela valem como uma. A palavra de uma testemunha, sozinha, não vale como evidência. E um registro estranho só vale alguma coisa se você mostrar que ele **não** acontece nos outros dias.

## O seu painel

Além da conclusão, faça no Power BI ou no Tableau **um painel de uma página**, que vai junto com a representação da colônia:

- ele parte das **tabelas do caso**, ligadas entre si, e a perda é uma medida ou um campo calculado, nunca um número colado;
- tem filtro de barco, de dono e de mês, e a perda muda com eles;
- alguém de fora deve entender a mensagem principal em **um minuto**;
- o dinheiro que falta, barco por barco, tem que caber na página;
- a noite de 11 para 12 de novembro tem que aparecer como linha do tempo. Ela vem da pergunta 5: salve o resultado da sua consulta como mais um CSV e leve junto;
- nada de acusação na página: só o que os registros mostram.

**A prova do clique.** Na assembleia da colônia, cada um vai perguntar do que é seu, e ninguém espera você voltar ao caderno. Com o painel aberto, responda só clicando, e anote os quatro valores na entrega. **Perda** é tudo o que o gelo a mais tirou; **o que dá para cobrar** é só a parte que a colônia pode reclamar. Veja qual das duas cada pergunta pede:

1. Zenaide, do *Flor de Maio*: "Quanto eu perdi só nas viagens que chegaram em outubro?"
2. Alguém do fundo: "Que dono perdeu mais, somando todos os barcos dele, e quanto?"
3. Dorival: "Juntando os meus dois barcos, quanto dá para cobrar?"
4. A tesoureira: "Em que espécie declarada a perda foi maior, e quanto?"

## O que entregar

1. **Uma página de conclusão**, em texto, respondendo às cinco perguntas, com as fontes. Ao lado de cada número, diga de que pergunta do caderno ele saiu.
2. **O caderno**, com as consultas, as contas e os gráficos. Quem clicar em **Executar tudo** tem que chegar aos mesmos números.
3. **O painel**: o arquivo da ferramenta (`.pbix` ou `.twbx`), uma imagem da página e as quatro respostas da prova do clique.
4. **A lista de perguntas que você fez nas entrevistas** e o que cada resposta mudou na sua investigação. Inclusive as perguntas que não deram em nada.

Quando terminar, compare com o [gabarito.md](gabarito.md).
