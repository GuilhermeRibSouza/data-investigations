# Caso 22: O mapa dos ausentes

**Nível:** muito difícil · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** tudo o que aprendeu, mais uma coisa nova: ler um mapa, inclusive o que ele não mostra

**Antes deste caso:** termine os Casos 01 a 21. Não há dicas nem lista de missões. A [preparação](aula.ipynb) ensina três técnicas novas, uma de cada ferramenta, e você decide onde usá-las.

> **O que é real e o que não é:** a história é fictícia. As pessoas, as mortes, as empresas, as linhas de ônibus e o jornal foram inventados. Mas a **cidade existe**, as **ruas e as trilhas existem**, e o **calendário é de verdade**. Você pode, e deve, pesquisar sobre eles.

> **Sobre o tema:** o caso trata de mortes. Não há cenas de violência, e as vítimas aparecem pelo que faziam em vida.

## A história

**Chattanooga, Tennessee. Segunda-feira, 17 de novembro de 2025.**

A sargento Joanne Kessler, do condado, ligou de dentro do próprio carro, com os vidros fechados. Queria alguém de fora, que soubesse ler dados e não devesse favor a ninguém.

Seis pessoas foram achadas mortas na encosta de Lookout Mountain, entre agosto de 2024 e outubro de 2025. Uma lavava lençóis de hospital, outra tinha dado aula por trinta e um anos. Uma servia mesas, uma atendia telefone, um recebia hóspedes, um vendia ferramentas. O jornal pôs os seis pontos em um mapa, e a cidade parou de caminhar à noite.

Na sexta-feira, dia 21, às dez da manhã, o xerife vai para a televisão dizer que existe um assassino em série na montanha. E vai dizer um nome: **Walter Boone**, 63 anos, que mora sozinho no meio do mapa e achou dois dos corpos.

"Não estou dizendo que ele é inocente", disse Kessler. "Estou dizendo que ninguém conferiu. Todo mundo olhou para o mesmo mapa e viu a mesma coisa."

**Sua tarefa:** conferir, antes de sexta.

## Como começar

**No navegador, sem instalar nada:** abra a [preparação no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/22-o-mapa-dos-ausentes/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` (se o Windows não achar o comando, use `py -m pip install pandas matplotlib ipykernel`) e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar. Reserve de vinte a vinte e seis horas, contando o painel, em seis ou sete dias.

> Não abra o `gabarito.md`, o `gerar_dados.py`, o `textos.py`, o `verificar.py` nem a pasta `imagens` antes de terminar: eles contam o final. Os arquivos de `entrevistas` são para a sua IA ler, não você. O `consulta-reserva.md` é um plano B: só abra se você **já souber** o que procura fora daqui e não conseguir achar.

## As três ferramentas

Você vai precisar das três. Uma resposta sem a conta que leva a ela não está pronta.

| Ferramenta | O que ela faz neste caso | O que fica na entrega |
|---|---|---|
| **SQL** | Cruza as tabelas e procura também o que **não** aconteceu | As consultas, no caderno |
| **Python** | Desenha os mapas, mede distância e tempo, e testa o que pode ser coincidência | As contas e pelo menos três gráficos, sendo dois mapas, no caderno |
| **Power BI ou Tableau** | Põe tudo no mesmo mapa e refaz a conta a cada clique | O arquivo do painel |

O caderno é a própria [aula](aula.ipynb): ela termina com uma célula em branco para cada pergunta, e outra que leva as tabelas para o painel.

## Os dados

O banco [caso22.db](caso22.db) tem quinze tabelas e cobre de 1º de maio de 2024 a 31 de outubro de 2025.

| Tabela | O que contém |
|---|---|
| `vitimas` | 6 linhas: `caso`, `nome`, `idade`, `ocupacao`, `sumiu_em`, `achado_em`, `latitude` e `longitude` de onde o corpo foi achado, e `causa` |
| `pertences` | 35 linhas: `caso`, `item` e `observacao`. É tudo o que estava com cada pessoa |
| `depoimentos` | 38 linhas: `depoimento`, `colhido_em`, `pessoa`, `papel` e `texto` |
| `noticias` | 8 linhas do *Chattanooga Ledger*: `data`, `titulo` e `texto` |
| `lugares` | 26 linhas: `lugar`, `tipo`, `descricao`, `latitude` e `longitude` |
| `desaparecidos` | 66 linhas, uma por registro de desaparecimento: `registro`, `registrado_em`, `nome`, `idade`, `latitude_endereco`, `longitude_endereco`, `desfecho`, `encontrado_em`, `latitude_encontro` e `longitude_encontro` |
| `chamados` | 1.400 linhas: `chamado`, `data_hora`, `tipo`, `latitude` e `longitude` |
| `achados_trilha` | 240 linhas, uma por objeto achado: `achado`, `data_hora`, `objeto`, `latitude`, `longitude` e `entregue_por` |
| `paradas` | 74 linhas, uma por parada em cada linha de ônibus: `parada`, `linha`, `ordem`, `nome`, `latitude` e `longitude` |
| `cartoes` | 718 linhas: `cartao`, `tipo`, `emissor` e `emitido_em` |
| `validacoes` | 18.879 linhas: `cartao`, `data_hora`, `linha` e `parada` |
| `ultimas_viagens` | 2.745 linhas, uma por linha de ônibus e por noite: `noite`, `linha`, `saida_prevista`, `saida_real`, `chegada_prevista` e `chegada_real` |
| `empresas` | 5 linhas: `empresa`, `ramo`, `lugar`, `veiculo`, `descricao` e `como_registra` |
| `saidas_veiculos` | 7.267 linhas, uma por saída: `empresa`, `veiculo`, `motorista`, `saida`, `volta`, `hodometro_saida`, `hodometro_volta` e `motivo` |
| `recibos` | 33 linhas: `recibo`, `pessoa`, `estabelecimento`, `cidade`, `impresso`, `valor_usd`, `itens` e `pagamento` |

Como os registros funcionam:

- **O endereço** em `desaparecidos` é o da casa de quem sumiu, copiado do documento. Onde a pessoa foi **vista pela última vez**, e a que horas, ninguém pôs em tabela nenhuma: está nos depoimentos, em palavras. A tabela `lugares` ajuda a transformar as palavras em pontos no mapa.
- **`sumiu_em`** é a data que a polícia anotou, na primeira conversa com quem deu falta.
- **Os chamados** são um sorteio de 1.400 ligações ao 911, o telefone de emergência, atendidas pela central da cidade.
- **O ônibus.** São cinco linhas, todas as noites do ano com o mesmo horário. A tabela `validacoes` traz os embarques das três últimas viagens de cada linha. O passageiro encosta o cartão ao **entrar**, em cada ônibus que pega, e não encosta ao sair. `ordem` diz a sequência das paradas, e uma parada pode servir a mais de uma linha.
- **Os cartões** comuns são comprados em máquina e não têm nome. As empresas também dão cartões aos funcionários.
- **`ultimas_viagens`** traz só a última viagem da noite: quando ela saiu da primeira parada e quando chegou à última.
- **Os veículos.** Em outubro, a força-tarefa pediu os registros de cinco empresas que rodam à noite. Quem preenche é o motorista. O hodômetro está em **milhas**.
- **Os recibos** foram entregues pelas próprias pessoas ou pedidos às lojas. `impresso` é o que está no papel, do jeito que a máquina de cada loja imprime: mês primeiro, e `AM` ou `PM` no fim.
- **O que não existe:** os registros das operadoras de telefone dependem de um juiz e não chegam antes de sexta. O laboratório não achou nada que aponte alguém.

O [mapa-fundo.png](mapa-fundo.png) é um mapa da cidade para você pôr os seus pontos em cima. Ele vai da latitude **34,982** à **35,080** e da longitude **-85,385** à **-85,235**, sem margem.

## Os depoimentos

Neste caso eles são metade da investigação. São 38, colhidos por gente diferente, ao longo de quinze meses, e nenhum foi cruzado com outro.

- **Quase todos dizem a verdade que conhecem.** Isso não quer dizer que estejam certos: gente séria erra data, hora e lugar.
- **Alguns mentem**, e nem todo mundo que mente fez alguma coisa.
- **Data e lugar vêm como as pessoas falam**: um feriado, um aniversário, uma parede pintada. Transformar isso em dia, hora e ponto no mapa é trabalho seu.
- Leia todos uma vez antes de consultar qualquer tabela. E leia de novo no meio do caminho: vários só fazem sentido depois.

## As entrevistas

Cinco pessoas aceitaram falar com você de novo: Walter Boone, Monica Okafor, June Albright, Otis Grady e Neal Hargrove. Na pasta [entrevistas](entrevistas/) há um arquivo para cada uma.

**Como funciona:** envie **um arquivo por conversa** para a sua IA, seja ela paga ou gratuita, e converse. Envie sem ler: o arquivo diz como aquela pessoa reage, e ler antes estraga a conversa. Leia o [como-usar.md](entrevistas/como-usar.md) antes.

As regras do jogo são as do Caso 21: cada pessoa responde um número fixo de perguntas, ninguém sabe o caso inteiro, elas podem mentir, e **nada se resolve só com entrevista**. Não precisa das cinco.

## O que a sargento precisa saber

Responda na ordem que quiser:

1. **O mapa.** Os seis pontos ficam juntos, e a casa de Walter Boone fica no meio deles. O que esse mapa prova sobre ele, e o que não prova? Mostre com um mapa e com uma conta, comparando com registros que não têm nada a ver com as mortes.
2. **A série.** Quais dessas mortes contam a mesma história? Diga o que as une e mostre, em Python, a chance de ser coincidência: explique o que você sorteou, e por quê. Se alguma não couber, diga o que os registros mostram sobre ela.
3. **O lugar.** Onde as pessoas da série cruzaram o caminho de quem fez isso? Aponte no mapa, e chegue ao mesmo lugar por mais dois caminhos que não dependam um do outro.
4. **Os álibis.** Confira o de Walter Boone para a noite de Hannah Boyd, e o de qualquer outra pessoa que você ache que deva ser conferido. Mostre a linha do tempo, com a hora de cada registro.
5. **O nome.** Diga quem, para quais mortes, e com que provas. Depois escreva o que pode ser dito na televisão na sexta-feira, o que não pode, e o que Kessler deve dizer a cada uma das seis famílias.

**A regra da casa:** nenhum nome é apontado com base em uma fonte só. Para cada pessoa ou acontecimento que você afirmar, traga pelo menos **duas evidências independentes**, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Dois depoimentos de quem conversou entre si valem como um. Nem tudo o que você precisa saber está no banco: quando usar um fato de fora, traga a fonte. E um registro estranho só vale alguma coisa se você mostrar que ele **não** acontece nas outras noites.

## O seu painel

Além da conclusão, faça no Power BI ou no Tableau **um painel de uma página**, para a sargento abrir na reunião de quinta-feira:

- o centro da página é **um mapa** com mais de uma camada, e quem abre pode ligar e desligar cada uma. Se o visual de mapa não funcionar na sua conta, use os pontos sobre a imagem, como a aula mostra: vale igual;
- quem abre escolhe um lugar da lista `lugares`, e o painel diz **quantos chamados, quantos embarques e quantos objetos achados** há num raio de 500 metros. São medidas ou campos calculados, nunca números colados;
- tem filtro de hora do dia e de dia da semana;
- alguém de fora deve entender a mensagem principal em **um minuto**;
- nada de acusação na página: só o que os registros mostram.

**A prova do clique.** Na reunião, cada um vai perguntar uma coisa, e ninguém espera você voltar ao caderno. Com o painel aberto, responda só clicando, e anote os quatro valores na entrega:

1. O gerente do Hotel Marlow: "Quantos chamados houve num raio de 500 metros da gente? E só entre as 22h e as 4h?"
2. O guarda do parque: "Quantos objetos foram achados num raio de 500 metros do estacionamento de Cravens? E quantos desses foi o Walter que entregou?"
3. A coordenadora dos ônibus: "Quantos embarques a linha 4 teve às sextas-feiras?"
4. O xerife: "De todos os lugares da lista, qual tem mais chamados num raio de 500 metros, e quantos?"

## O que entregar

1. **Uma página de conclusão**, em texto, respondendo às cinco perguntas, com as fontes. As listas dos itens 4 e 5 vão à parte, e não contam nessa página. Ao lado de cada número, diga de que pergunta do caderno ele saiu.
2. **O caderno**, com as consultas, as contas e os gráficos. Quem clicar em **Executar tudo** tem que chegar aos mesmos números.
3. **O painel**: o arquivo da ferramenta (`.pbix` ou `.twbx`), uma imagem da página e as quatro respostas da prova do clique.
4. **Os depoimentos que você usou**, com o que cada um virou: que dia, que hora, que ponto no mapa. Diga também quais você descartou, e por quê.
5. **A lista de perguntas que você fez nas entrevistas** e o que cada resposta mudou na sua investigação. Inclusive as que não deram em nada.

Quando terminar, compare com o [gabarito.md](gabarito.md).

---

Mapa: ruas, trilhas e rios © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), sob a licença ODbL. As coordenadas das tabelas foram sorteadas ou escolhidas sobre esse mapa, e o `base_mapa.json` é um recorte dele.
