# Caso 22: O mapa dos ausentes

**Nível:** muito difícil · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** investigar com um mapa, e com dados que chegaram do jeito que chegam no trabalho: sem limpeza e sem aviso

**Este caso é um desafio, feito para ser difícil até para quem já usa as três ferramentas todo dia.** Termine antes os Casos 01 a 21. Aqui não há aula: você recebe o banco, um [caderno](caderno.ipynb) quase em branco e quatro perguntas abertas. Escolher a ferramenta e o caminho é parte do trabalho. Dizer "isto os registros não mostram" também.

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

**No navegador, sem instalar nada:** abra o [caderno no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/22-o-mapa-dos-ausentes/caderno.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` (se o Windows não achar o comando, use `py -m pip install pandas matplotlib ipykernel`) e abra o [caderno.ipynb](caderno.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar. Reserve umas trinta horas, contando o painel, e não faça tudo em um dia.

> Não abra o `gabarito.md`, o `gerar_dados.py`, o `textos.py`, o `trancados.py`, o `verificar.py` nem a pasta `imagens` antes de terminar: eles contam o final. Os arquivos de `entrevistas`, menos o `como-usar.md`, são para a sua IA ler, não você. Os `.md` que aparecerem na pasta `pedidos` também.

**Se você travar e quiser desistir,** a pasta [socorro](socorro/LEIA-ANTES.md) é para esse momento, e só para ele. Ela traz empurrões e exemplos de comandos. Nenhum arquivo dali conta a resposta, mas o caso é melhor sem eles.

## As três ferramentas

Você vai precisar das três. Uma resposta sem a conta que leva a ela não está pronta.

| Ferramenta | O que ela faz neste caso | O que fica na entrega |
|---|---|---|
| **SQL** | Limpa, cruza as tabelas e conta | As consultas, no caderno |
| **Python** | Mede distância e tempo, compara padrões e testa o que pode ser coincidência | As contas e pelo menos três gráficos, sendo dois mapas, no caderno |
| **Power BI ou Tableau** | Põe tudo no mesmo mapa e deixa mudar a hora, o dia e o lugar | O arquivo do painel |

O [caderno](caderno.ipynb) abre o banco e o mapa, tem uma célula em branco para cada pergunta, e leva as tabelas para o painel.

## Os dados

O banco [caso22.db](caso22.db) tem quinze tabelas e cobre de 1º de maio de 2024 a 31 de outubro de 2025.

> **Ninguém limpou estes dados.** Cada tabela veio do sistema de alguém, ou da mão de alguém, e entrou no banco como chegou. Cada data, cada hora e cada distância está do jeito que a fonte escreveu, e ninguém padronizou nada. O que parecer errado pode ser defeito da máquina, preguiça de quem preencheu, ou a verdade. Descobrir qual dos três é trabalho seu, e a quarta pergunta da sargento é sobre isso.

| Tabela | O que contém |
|---|---|
| `vitimas` | 6 linhas: `caso`, `nome`, `idade`, `ocupacao`, `sumiu_em`, `achado_em`, `latitude` e `longitude` de onde o corpo foi achado, e `causa` |
| `pertences` | 35 linhas: `caso`, `item` e `observacao`. É tudo o que estava com cada pessoa |
| `depoimentos` | 39 linhas: `depoimento`, `colhido_em`, `pessoa`, `papel` e `texto` |
| `noticias` | 8 linhas do *Chattanooga Ledger*: `data`, `titulo` e `texto` |
| `lugares` | 26 linhas: `lugar`, `tipo`, `descricao`, `latitude` e `longitude` |
| `desaparecidos` | 66 linhas, uma por registro de desaparecimento: `registro`, `registrado_em`, `nome`, `idade`, `latitude_endereco`, `longitude_endereco`, `desfecho`, `encontrado_em`, `latitude_encontro` e `longitude_encontro` |
| `chamados` | 2.400 linhas: `chamado`, `data_hora`, `tipo`, `latitude` e `longitude` |
| `achados_trilha` | 240 linhas, uma por objeto achado nas trilhas da cidade, dos dois lados do rio: `achado`, `data_hora`, `objeto`, `latitude`, `longitude` e `entregue_por` |
| `paradas` | 74 linhas, uma por parada em cada linha de ônibus: `parada`, `linha`, `ordem`, `nome`, `latitude` e `longitude` |
| `cartoes` | 730 linhas: `cartao`, `tipo`, `emissor` e `emitido_em` |
| `validacoes` | 19.290 linhas: `cartao`, `data_hora`, `linha` e `parada` |
| `ultimas_viagens` | 2.745 linhas, uma por linha de ônibus e por noite: `noite`, `linha`, `saida_prevista`, `saida_real`, `chegada_prevista` e `chegada_real` |
| `empresas` | 5 linhas: `empresa`, `ramo`, `lugar`, `veiculo`, `descricao` e `como_registra` |
| `saidas_veiculos` | 7.146 linhas, uma por saída que alguém anotou: `empresa`, `veiculo`, `motorista`, `saida`, `volta`, `hodometro_saida`, `hodometro_volta` e `motivo` |
| `recibos` | 30 linhas: `recibo`, `pessoa`, `estabelecimento`, `cidade`, `impresso`, `valor_usd`, `itens` e `pagamento` |

Como os registros funcionam:

- **O endereço** em `desaparecidos` é o da casa de quem sumiu, copiado do documento. Onde a pessoa foi **vista pela última vez**, e a que horas, ninguém pôs em tabela nenhuma: está nos depoimentos, em palavras. A tabela `lugares` ajuda a transformar as palavras em pontos no mapa.
- **`sumiu_em`** é a data que a polícia anotou, na primeira conversa com quem deu falta.
- **Os chamados** são um sorteio de 2.400 ligações ao 911, o telefone de emergência, atendidas pela central da cidade.
- **O ônibus.** São cinco linhas, todas as noites do ano com o mesmo horário. A tabela `validacoes` traz os embarques das três últimas viagens de cada linha. O passageiro encosta o cartão ao **entrar**, em cada ônibus que pega, e não encosta ao sair. `ordem` diz a sequência das paradas, e uma parada pode servir a mais de uma linha.
- **Os cartões** comuns são comprados em máquina e não têm nome. As empresas também dão cartões aos funcionários.
- **`ultimas_viagens`** traz só a última viagem da noite: quando ela saiu da primeira parada e quando chegou à última. Quem anota é o fiscal, à mão. `validacoes` vem das máquinas de dentro dos ônibus.
- **Os veículos.** Em outubro, a força-tarefa pediu os registros de cinco empresas que rodam à noite. Quem preenche é o motorista, e só o serviço da noite: de dia os veículos também rodam, e isso ninguém mandou. O hodômetro, o contador do painel do carro, está em **milhas**. Três das cinco cobriram a coluna `motorista` antes de entregar. Empresa com advogado faz isso por costume, e não é confissão de nada.
- **Os recibos** foram entregues pelas próprias pessoas ou pedidos às lojas. `impresso` é o que está no papel, do jeito que a máquina de cada loja imprime: mês primeiro, e `AM` ou `PM` no fim. A numeração é a da força-tarefa.
- **O que não existe:** os registros das operadoras de telefone dependem de um juiz e não chegam antes de sexta. O laboratório não achou nada que aponte alguém.

O [mapa-fundo.png](mapa-fundo.png) é um mapa da cidade para você pôr os seus pontos em cima. Ele vai da latitude **34,982** à **35,080** e da longitude **-85,385** à **-85,235**, sem margem.

## Os pedidos à sargento

Nem tudo o que a força-tarefa recebeu está no banco. Há papéis cobertos, e há papéis que ficaram de fora. Kessler pode abrir alguns, mas precisa de um motivo que um juiz aceite, e o juiz só atende **cinco vezes** antes de sexta.

No caderno, ou no terminal com `py kessler.py`:

```python
from kessler import pedir
pedir("de quem são os papéis", ["um motivo", "outro motivo"])
```

- **De quem:** uma empresa ou uma pessoa que esteja nos registros.
- **Os motivos são números, e não opiniões**: uma contagem de noites, uma distância, uma data, um cartão. "Acho estranho" volta sem ser lido. O juiz conhece a regra da casa, e ela está logo abaixo das perguntas.
- **Pedido recusado não gasta.** Pedido aceito gasta um dos cinco, mesmo que não venha nada de novo: o juiz assina o que está justificado, e não o que vai dar certo.
- **O que chega vai para a pasta `pedidos`**, e pode vir tão sujo quanto o resto.

Peça depois das contas. Quem pede cedo gasta os cinco com quem não tem nada para mostrar.

## Os depoimentos

Eles dizem para onde olhar, e não a quem culpar. São 39, colhidos por gente diferente, ao longo de quinze meses, e nenhum foi cruzado com outro.

- **Quase todos dizem a verdade que conhecem.** Isso não quer dizer que estejam certos: gente séria erra data, hora e lugar.
- **Alguns mentem**, e nem todo mundo que mente fez alguma coisa.
- **Data e lugar vêm como as pessoas falam**: um feriado, um aniversário, uma parede pintada. Transformar isso em dia, hora e ponto no mapa é trabalho seu.
- **Nenhum depoimento basta.** Se a sua conclusão ficar de pé só com o que as pessoas disseram, desconfie dela.

## As entrevistas

Nove pessoas já aceitaram falar com você: Walter Boone, Monica Okafor, June Albright e seis que dirigem para as empresas. Na pasta [entrevistas](entrevistas/) há um arquivo para cada uma.

**Só dá tempo de ouvir cinco antes de sexta.** Escolher quem, e em que ordem, é parte do trabalho. Um pedido à sargento pode trazer mais gente, e essas pessoas contam nas mesmas cinco. Cinco é o limite, e não a meta: as contas todas saem dos registros. **Os papéis, porém, podem parar em um número.** Se isso acontecer, o nome não está em tabela nenhuma. Alguém tem que dizer.

**Como funciona:** envie **um arquivo por conversa** para a sua IA, seja ela paga ou gratuita, e converse. Envie sem ler: o arquivo diz como aquela pessoa reage, e ler antes estraga a conversa. A lista de nomes e as regras estão no [como-usar.md](entrevistas/como-usar.md), que você pode ler.

As regras são as do Caso 21, com menos respostas: cada pessoa atende quatro perguntas, ninguém sabe o caso inteiro, elas podem mentir, e **nada se resolve só com entrevista**. Quem chega sem um registro na mão sai sem nada. Deixe para depois das consultas.

## O que a sargento precisa saber

São quatro perguntas. Nenhuma diz por onde começar.

1. **O que o xerife vai dizer.** São três afirmações: que as seis pessoas foram mortas pela mesma mão, que o mapa mostra onde essa pessoa mora, e que ela é Walter Boone. Quais ficam de pé? Para cada uma, traga a conta, e diga que registro mudaria a sua resposta.
2. **A última noite.** Para cada uma das seis pessoas: onde ela esteve, a que horas, e onde a história dela muda de rumo. Ao lado de cada linha, escreva se está **provado**, se é **provável** ou se **não dá para saber**.
3. **A sexta-feira.** Os registros apontam para alguém? Se apontam, diga para quem, pelo nome ou pelo número que você tiver, com que provas, e escreva você mesmo a melhor defesa que essa pessoa teria. Diga também quem mais poderia ser, e por que não é. Depois, o que pode ser dito na televisão, o que não pode, e o que Kessler deve dizer a cada uma das seis famílias.
4. **Os dados.** O que está errado, repetido ou faltando neste banco? Como você descobriu, o que fez com cada defeito, e que conclusão teria saído errada se você não tivesse visto?

**A regra da casa:** nenhum nome é apontado com base em uma fonte só. Para cada pessoa ou acontecimento que você afirmar, traga pelo menos **duas evidências independentes**, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Dois depoimentos de quem conversou entre si valem como um. Nem tudo o que você precisa saber está no banco: quando usar um fato de fora, traga a fonte. E, se chamar alguma coisa de estranha, mostre com que frequência ela acontece nas outras noites.

## O seu painel

Além da conclusão, faça no Power BI ou no Tableau **um painel de uma página**, para a sargento abrir na reunião de quinta-feira:

- o centro da página é **um mapa** com mais de uma camada, e quem abre pode ligar e desligar cada uma. O visual de mapa do Power BI só funciona com conta de trabalho ou de escola. Se a sua é pessoal, ou se você não tem nenhuma, veja os outros caminhos em [mapa-no-painel.md](mapa-no-painel.md): valem igual;
- quem abre escolhe um lugar da lista `lugares`, e o painel diz **quantos chamados, quantos embarques e quantos objetos achados** há num raio de 500 metros, em linha reta. São medidas ou campos calculados, nunca números colados, e feitas sobre os dados **já tratados**;
- tem filtro de hora do dia e de dia da semana;
- alguém de fora deve entender a mensagem principal em **um minuto**, e ela deve ser alguma coisa que só o mapa mostra;
- nada de acusação na página: só o que os registros mostram.

**A prova do clique.** Na reunião, cada um vai perguntar uma coisa, e ninguém espera você voltar ao caderno. Com o painel aberto, responda só clicando, e anote os quatro valores na entrega. O dia da semana é o da data do registro: 0h10 de sábado já é sábado.

1. O gerente do Hotel Marlow: "Quantos chamados houve num raio de 500 metros da gente? E só entre as 22h e as 4h?"
2. O guarda do parque: "Quantos objetos foram achados num raio de 500 metros do estacionamento de Cravens? E quantos desses foi o Walter que entregou?"
3. A coordenadora dos ônibus: "Quantos embarques a linha 4 teve às sextas-feiras?" Cada embarque conta uma vez.
4. O xerife: "De todos os lugares da lista, qual tem mais chamados num raio de 500 metros, e quantos?"

## O que entregar

1. **Uma conclusão de até duas páginas**, em texto, com letra 11, respondendo às três primeiras perguntas, com as fontes. A resposta da quarta vai em uma tabela, à parte, junto com as listas dos itens 4 e 5: não contam nessas páginas. Ao lado de cada número, diga de que pergunta do caderno ele saiu.
2. **O caderno**, com as consultas, as contas e os gráficos. Quem clicar em **Executar tudo** tem que chegar aos mesmos números.
3. **O painel**: o arquivo da ferramenta (`.pbix` ou `.twbx`), uma imagem da página e as quatro respostas da prova do clique. Se abriu a pasta de socorro, diga o que abriu.
4. **Os depoimentos que você usou**, com o que cada um virou: que dia, que hora, que ponto no mapa. Diga também quais você descartou, e por quê.
5. **A lista de quem você ouviu e do que perguntou**, por que escolheu essas pessoas, e o que cada resposta mudou na sua investigação. Inclusive as que não deram em nada. Junto dela, a lista dos seus pedidos à sargento, com os motivos: `pedidos()` escreve essa lista para você.

Quando terminar, compare com o [gabarito.md](gabarito.md).

---

Mapa: ruas, trilhas e rios © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), sob a licença ODbL. As coordenadas das tabelas foram sorteadas ou escolhidas sobre esse mapa, e o `base_mapa.json` é um recorte dele. Nesse arquivo as ruas se cruzam sem ter um ponto em comum: ele serve para desenhar, e não para calcular caminho por rua.
