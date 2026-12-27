"""Textos do Caso 22, lidos pelo gerar_dados.py. Conta o final: não abra antes de terminar.

Tudo aqui é ficção: pessoas, empresas, linhas de ônibus e mortes foram inventadas.
A cidade, as ruas, o calendário e o pôr do sol são de verdade.
"""

# (nome, tipo, descrição, latitude, longitude)
LUGARES = [
    ("Hospital St. Brendan", "hospital",
     "Entrada de funcionários na E 3rd St com a Hampton St. Na parede lateral há o mural de uma baleia.",
     35.04865, -85.29165),
    ("Earl's Smokehouse", "restaurante",
     "Churrascaria na E 3rd St, quase na esquina da N Holly St. Fecha às 23h.",
     35.04285, -85.27735),
    ("Ducky Wash & Dry", "lavanderia",
     "Lavanderia 24 horas na E 3rd St com a N Holly St. Letreiro de neon em forma de pato.",
     35.04275, -85.27680),
    ("Edifício Corwin", "prédio comercial",
     "Na Dodson Ave com a Sherman St. Foi fábrica de pianos até 1987; hoje aluga salas, a maior para uma central de atendimento.",
     35.05862, -85.25793),
    ("Hotel Marlow", "hotel",
     "Porta giratória na E 4th St com a Cherry St.",
     35.05256, -85.30837),
    ("Halloran Yards", "pátio privado",
     "Pátio fechado, de contêineres e veículos, entre a Broad St, a rodovia e o riacho. Portão e guarita na Broad St com a W 27th St.",
     35.02560, -85.31735),
    ("Quiosque da June", "café",
     "Café e jornais na calçada da Broad St com a W 27th St. Fecha às 23h15.",
     35.02583, -85.31790),
    ("Casa de Walter Boone", "residência", "Casa térrea na Shingle Rd, na encosta.",
     35.00780, -85.33900),
    ("Rourke & Sewell Ferramentas", "loja", "Loja na Brainerd Rd com a N Germantown Rd. Fecha às 19h.",
     35.02430, -85.24660),
    ("Casa de Grant Sewell", "residência", "Sobrado na Talley Rd.",
     35.02120, -85.24170),
    ("Estacionamento de Cravens", "trilha",
     "Pátio de cascalho no começo das trilhas da encosta. Cancela fechada ao pôr do sol.",
     35.01395, -85.34190),
    ("Sunset Rock", "mirante",
     "Pedra virada para o oeste. São 2,6 km a pé desde o estacionamento de Cravens, pela trilha do paredão.",
     35.00069, -85.35461),
    ("Posto do parque", "guarita do parque",
     "Onde se entregam os objetos achados nas trilhas. Também guarda a caminhonete da manutenção.",
     35.00930, -85.32960),
    ("Posto Scenic", "posto de gasolina", "Na Cummings Hwy, aos pés da montanha. Aberto até meia-noite.",
     35.02350, -85.34580),
    ("Posto Broad 23", "posto de gasolina", "Na Broad St com a W 23rd St. Aberto 24 horas.",
     35.03050, -85.31515),
    ("Dugan Towing", "guincho", "Galpão na 4th Ave.", 35.01840, -85.28010),
    ("River City Linen", "lavanderia industrial", "Entrega roupa de cama a hotéis e ao hospital.",
     35.04420, -85.29930),
    ("Coolidge Park", "parque", "Gramado e carrossel na margem norte do rio.", 35.06050, -85.30700),
    ("Biblioteca do Centro", "biblioteca", "Na Broad St, no centro.", 35.04560, -85.31062),
    ("Mercado da Main", "mercado", "Na Market St com a E Main St.", 35.03650, -85.30750),
    ("The Lamplighter", "bar", "Na Market St, perto do rio. Música ao vivo de quinta a sábado.",
     35.05453, -85.30933),
    ("Igreja da Bailey", "igreja", "Em Highland Park. O reverendo mantém um quadro com nomes na entrada.",
     35.03790, -85.27980),
    ("Escola St. Elmo", "escola", "Escola pública na St Elmo Ave.", 35.00560, -85.32778),
    ("Clínica da Rossville", "clínica", "Pronto atendimento, 24 horas.", 35.01080, -85.28200),
    ("Ginásio Northshore", "ginásio", "Na N Market St.", 35.06820, -85.30850),
    ("Mercearia Tiftonia", "mercado", "Na Cummings Hwy, em Lookout Valley.", 35.02040, -85.36650),
]

# (empresa, ramo, onde fica, veículo, descrição do veículo, como o registro é feito)
EMPRESAS = [
    ("Halloran Yards", "pátio de contêineres, com segurança própria", "Halloran Yards", "HY-2",
     "caminhonete branca, barra de luz âmbar no teto",
     "folha por noite, com hora, hodômetro e motivo; o nome de quem dirigiu veio coberto"),
    ("Dugan Towing", "guincho", "Dugan Towing", "DT-1",
     "caminhonete-guincho branca, barra de luz âmbar no teto",
     "caderno do motorista, com hora, hodômetro e tipo de serviço"),
    ("Scenic Parks", "manutenção das trilhas", "Posto do parque", "SP-4",
     "caminhonete branca, barra de luz âmbar no teto",
     "ficha de fechamento dos estacionamentos"),
    ("Hospital St. Brendan", "van dos funcionários", "Hospital St. Brendan", "SB-1",
     "van azul, com o nome do hospital", "planilha do turno; o nome de quem dirigiu veio coberto"),
    ("River City Linen", "entrega de roupa de cama", "River City Linen", "RL-3",
     "furgão branco, sem luz no teto", "romaneio de entrega; o nome de quem dirigiu veio coberto"),
]

# (colhido em, pessoa, papel, texto)
DEPOIMENTOS = [
    ("2024-08-16", "Keisha Tillery", "esposa de Marcus Tillery",
     "O Marcus lava lençol de hospital há nove anos. Sai às onze, chega em casa um pouco depois da meia-noite,"
     " come em pé, na pia, e me pergunta da aula. Na quinta acordei às três da manhã e o prato ainda estava "
     "coberto. Ele nunca usou relógio: dizia que o ônibus era o relógio dele. No cordão do pescoço vão sempre "
     "juntos o crachá e o cartão do ônibus. A gente se casou no Juneteenth, e os quatro últimos números do "
     "cartão são essa data. Ele mostrava isso para todo mundo, como se a máquina tivesse adivinhado."),
    ("2024-08-16", "Rosa Delgado", "colega de Marcus na lavanderia do hospital",
     "Saímos juntos na quarta, como sempre. Eu tenho carro, ele não. Passei por ele às onze e dez: estava no "
     "ponto, debaixo da baleia, balançando o cordão, e fez sinal para eu ir embora, que estava tudo bem. "
     "Ofereci carona mil vezes. Ele dizia que a casa dele era fora do meu caminho, e era verdade. Penso nisso "
     "todos os dias."),
    ("2024-11-04", "Robert Whitfield", "marido de Carol Ann Whitfield",
     "Todo domingo, da primavera até o frio, a Carol sobe para ver a tarde cair naquela pedra virada para o "
     "oeste. Eu tenho o joelho ruim e fico. Sai às quatro e meia, senta lá até as seis em ponto e às sete está"
     " no carro, ainda com luz. Foram trinta e um anos dando aula, e ela nunca chegou atrasada a lugar nenhum."
     " Ontem saiu na mesma hora de sempre. Às oito eu liguei para o parque."),
    ("2024-11-05", "Dana Pruitt", "guarda do parque",
     "Achamos por volta das dez da manhã, embaixo de um trecho estreito da trilha do paredão, uns oito metros "
     "abaixo. Folha molhada na beirada. Pegada, ali, tem de todo mundo. O marido disse que ela subia havia "
     "anos e conhecia a trilha melhor do que eu. Pode ser. Eu não gosto quando morre quem conhece."),
    ("2025-02-23", "Brianna Cole", "dividia o apartamento com Hannah Boyd",
     "Na sexta, às onze e quarenta e quatro da noite, ela me escreveu: 'arrumei carona, me espera acordada'. "
     "Esperei até as três. Não disse de quem era a carona, e eu achei que fosse alguém do restaurante. A Hannah "
     "se mudou para cá no primeiro dia de outubro, e a primeira coisa que comprou foi o cartão do ônibus, antes "
     "do travesseiro. É o mesmo até hoje. Ela dizia que ainda não era da cidade, mas o cartão já era."),
    ("2025-02-24", "Earl Simmons", "dono da churrascaria onde Hannah trabalhava",
     "Fecho às onze. Toda noite levo a equipe até a calçada e só tranco a porta quando o último vai embora. Na "
     "sexta a Hannah atravessou para o ponto, o que fica em frente ao pato de neon, e o ônibus veio logo. Vi ela "
     "subir, vi sentar na janela. Ninguém seguiu aquele ônibus. Eu teria visto: a rua estava vazia."),
    ("2025-03-09", "Megan Ortiz", "encontrou Hannah Boyd",
     "Eu corro ali aos domingos. Parei para amarrar o tênis e vi a mochila, a uns quinze passos da estrada. "
     "Achei que alguém tinha esquecido. Cheguei a pegar pela alça."),
    ("2025-05-18", "Monica Okafor", "irmã de Denise Okafor, mora em Nashville",
     "Eu estava lavando a louça, em casa, com o relógio do fogão bem na minha frente: dez e quarenta e seis da"
     " noite, quinta-feira. A mensagem dizia: 'Fiquei a pé de novo. Arrumei carona, amanhã te ligo.' Respondi "
     "com um coração, e ela nunca viu o coração. A Denise andava com tudo contado, o dinheiro e os dias. Até o"
     " cartão do ônibus ela escolheu pelos quatro últimos números, que eram o aniversário dela: três dias "
     "depois do Quatro de Julho."),
    ("2025-05-19", "Tasha Reed", "colega de Denise na central de atendimento",
     "Nosso turno acaba às dez e quarenta e cinco. Naquela quinta a gente desceu junto e ficou conversando na "
     "porta da velha fábrica de pianos até o ônibus dela aparecer. Era o último, e ele passa ali antes das "
     "onze. Ela subiu, eu fui a pé para casa. A polícia me perguntou se ela parecia com medo. Parecia com sono."),
    ("2025-08-22", "Samuel Price", "porteiro da noite do Hotel Marlow",
     "Fiz a ronda da meia-noite de quarta-feira, dia 20, e anotei no livro: recepção trocada, tudo em ordem. O"
     " Peter já tinha saído fazia uns quarenta minutos. Passou por mim na porta giratória, me desejou uma "
     "noite sem hóspedes e foi para o ponto da esquina, com aquele livro debaixo do braço. Foi a última vez "
     "que eu vi o Peter."),
    ("2025-08-22", "Ingrid Lindqvist", "filha de Peter Lindqvist",
     "Meu pai fica na recepção das três às onze, de segunda a sexta. Não dirige desde a cirurgia no olho. O "
     "hotel dá o cartão do ônibus aos funcionários, e ele brincava que era o único benefício que nunca "
     "atrasava. A gente toma café junto toda quarta, na casa dele. Nesta quarta bati na porta e ninguém abriu. "
     "A cama estava feita, e o gato, com fome."),
    ("2025-10-04", "Nell Haskins", "dona da padaria ao lado da loja de Dennis",
     "A porta de ferro baixou às sete, como todo sábado, e a luz do fundo ficou acesa. Às dez, quando eu saí, "
     "continuava acesa, e a picape estava no lugar dela. No domingo também. Achei que ele tinha esquecido. A "
     "gente sempre acha que a pessoa esqueceu."),
    ("2025-10-05", "Kelly Rourke", "filha de Dennis Rourke",
     "Falei com ele no sábado, às sete e meia. Ainda estava na loja, esperando um fornecedor de Atlanta, desses "
     "que cobram até de domingo. Meu pai dormia de relógio. Era do meu avô. Ele não vai nem à esquina sem a "
     "picape, mas ela ficou lá, trancada, e ninguém me explica por quê. Foi um ano ruim. Em agosto ele mandou o "
     "Trent embora, e o Trent gritou na frente dos clientes."),
    ("2025-10-07", "Trent Voss", "ex-funcionário de Dennis Rourke",
     "Ele me demitiu, e eu disse coisas que não devia. Disse que ele ia se arrepender, e tinha gente ouvindo. "
     "No sábado em que ele sumiu eu estava na porta do Lamplighter, conferindo identidade. É o que eu faço "
     "agora. Podem perguntar."),
    ("2025-10-10", "Rev. Amos Tully", "reverendo em Highland Park",
     "Cada pessoa que some nesta cidade tem o nome escrito no quadro da entrada da igreja. Foram sessenta e "
     "seis em dezoito meses. Apaguei sessenta, porque voltaram: uma briga, uma dívida, um hospital, uma "
     "vergonha. O jornal só imprime os outros seis, sempre juntos, sempre na mesma ordem."),
    ("2025-10-12", "Ray Colley", "telefonou de Knoxville para a linha de denúncias",
     "Fui eu. Os seis. Eu subia com eles e ficava com os relógios. Estão todos guardados, só não lembro onde. "
     "Pode escrever aí o meu nome, com dois L."),
    ("2025-10-13", "Olivia Tran", "ligou para a linha de denúncias",
     "Foi na noite de Halloween do ano passado, e eu estava fantasiada de abelha, o que não ajuda. Desci do "
     "ônibus e não tinha mais outro. Encostou um carro grande, branco ou prateado, com uma luz amarela em "
     "cima, e o homem disse que me deixava em casa. Era educado. Foi a educação que me assustou. Liguei para "
     "a minha irmã na frente dele, e ele foi embora."),
    ("2025-10-14", "Ben Castellano", "ligou para a linha de denúncias",
     "Véspera de Ação de Graças, no ano passado, eu com uma torta no colo e sem ônibus. Um sujeito de boné "
     "encostou a caminhonete e perguntou para que lado eu ia. Cinza, eu acho. Era noite. Olhou a torta, olhou "
     "para mim, que tenho um metro e noventa e cinco, e disse: 'Você dá conta de ir andando.' Dei. Mas por "
     "que ele parou, então?"),
    ("2025-10-14", "Ruth Ann Mabry", "ligou para a linha de denúncias",
     "Foi no domingo em que a gente adianta o relógio, neste ano. Fiquei a pé. O rapaz da caminhonete disse: "
     "'A esta hora não passa mais ninguém, minha senhora.' Eu respondi que estava esperando o meu genro. Eu "
     "não tenho genro. Tenho setenta e um anos e ainda sei mentir."),
    ("2025-10-15", "Priya Raman", "ligou para a linha de denúncias",
     "Estão falando mal de um homem decente. No dia 12 de junho eu fiquei a pé, tarde da noite, e um senhor "
     "de cabelo grisalho, numa caminhonete branca, me levou até a porta de casa, em Lookout Valley, e esperou "
     "eu acender a luz. Não aceitou dinheiro. Se todo mundo fosse assim, esta cidade era outra."),
    ("2025-10-16", "Jerome Fields", "ligou para a linha de denúncias",
     "Domingo de Páscoa, eu de terno. Esperei sozinho, com a rodovia zunindo. Passou uma caminhonete branca, "
     "deu a volta e passou de novo, devagar. Não parou. Fui a pé, olhando para trás. Na semana seguinte "
     "comprei um carro."),
    ("2025-10-17", "Kayla Brooks", "ligou para a linha de denúncias",
     "Foi na véspera do 4 de julho, já tinha gente soltando fogos. Uma caminhonete parou, com uma corrente "
     "balançando atrás, e ele perguntou para que lado eu ia. Falei que o meu namorado estava chegando de "
     "moto, e ele quis saber o nome do meu namorado. Quem pergunta isso? Inventei um nome. Ele não foi "
     "embora: ficou ali comigo, de motor ligado, até eu fingir que atendia o telefone."),
    ("2025-10-18", "Curtis Bell", "ligou para a linha de denúncias",
     "Eu estava no ônibus com a moça da central de atendimento, na noite em que ela sumiu. Descemos no mesmo "
     "ponto, e éramos três a pé. Eu moro perto e fui andando; o outro também. Ela ficou debaixo da luz, "
     "mexendo no telefone. Durante cinco meses eu disse a mim mesmo que não tinha visto nada. E não vi. Só "
     "ouvi um motor pegar."),
    ("2025-10-19", "Wendy Sparks", "ligou para a linha de denúncias",
     "Foi na segunda-feira do Labor Day, neste ano. Eu desci para levar o lixo, de pijama. Uma van azul "
     "parou, o motorista abriu a porta e perguntou se eu ia para a lavanderia. Eu disse que não. Ele pediu "
     "desculpa e foi embora. Fiquei pensando naquele rapaz que lavava lençol."),
    ("2025-10-20", "Gladys Moreau", "vizinha de Walter Boone",
     "Ele sai de casa ainda no escuro e volta com coisas nos bolsos. E de madrugada, mais de uma vez, vi "
     "farol na estrada, subindo devagar, como quem não quer acordar ninguém. Não digo que é ele. Digo que "
     "durmo mal desde o ano passado."),
    ("2025-10-21", "Dale Purvis", "ligou para a linha de denúncias",
     "Foi no domingo do Super Bowl, neste ano. Eu saí da casa do meu cunhado, fiquei a pé e uma caminhonete "
     "branca me ofereceu carona. Tinha uma luz amarela, isso eu lembro. Eu tinha bebido, então não me peça a "
     "hora. Agradeci e fui andando, que era melhor para todo mundo."),
    ("2025-10-22", "Madame Celeste", "vidente, ligou para a linha de denúncias",
     "Sonhei com água parada e com a letra W. A primeira consulta é cortesia para a polícia."),
    ("2025-10-28", "Cal Dugan", "motorista de guincho",
     "Caminhonete branca, luz amarela: já me pararam duas vezes desde que abriram essa linha de denúncias. "
     "Ando de noite porque é de noite que os carros quebram, e à meia-noite os bares esvaziam. Está tudo no "
     "caderno: hora, milha e serviço. Quando eu esqueço de anotar, eu esqueço. Podem levar, mas me devolvam, "
     "que tem telefone de cliente."),
    ("2025-10-29", "Det. Carla Simms", "força-tarefa, nota sobre as empresas",
     "Cinco empresas têm veículo na rua depois do pôr do sol, e as cinco entregaram os registros. Falei com "
     "as nove pessoas que dirigem. Ninguém viu nada, todo mundo foi educado, e a única discussão foi por "
     "causa da minha vaga. Os papéis estão com vocês. Eu não tive tempo de ler."),
    ("2025-10-30", "Walter Boone", "morador da encosta",
     "Eu acho coisas. Luva, chave, uma dentadura uma vez. Ando ali às seis da manhã com a Biscuit há onze "
     "anos, e entrego tudo no posto do parque, com dia e hora. Dois desses corpos fui eu que achei, sim. Quem "
     "mais ia achar? Na noite da moça da churrascaria eu estava em Kimball, como toda sexta: sopa, torta de "
     "noz-pecã e a Patty me contando da neta. Guardo os recibos numa caixa de sapato. Dei ao investigador."),
    ("2025-10-30", "Leon Tate", "manutenção das trilhas",
     "Fecho os estacionamentos quando o sol se põe. No domingo em que a professora sumiu cheguei a Cravens às "
     "seis e dez, e tinha um carro só, um Subaru verde. Deixei o aviso no para-brisa e a cancela aberta, que é"
     " o que manda o manual. Eu devia ter esperado."),
    ("2025-10-31", "June Albright", "dona de um quiosque de café",
     "Vendo café e jornal na calçada há vinte e dois anos, de segunda a sábado. O jornal ninguém compra mais. "
     "Fecho às onze e quinze e vou para casa de ônibus. Trouxeram as fotos e perguntaram se eu conhecia "
     "alguém. Eu vejo duzentas pessoas por dia, meu bem, e olho para as mãos, que é onde está o dinheiro."),
    ("2025-11-03", "Edna Marsh", "supervisora do atendimento 911",
     "Vinte e nove anos atendendo telefone nesta cidade. Cada bairro reclama do seu jeito: um liga por causa "
     "de cachorro, outro por causa de tiro, e onde não mora ninguém liga o alarme. O reverendo diz que no "
     "paraíso não há queixa. Pode ser. Em vinte e nove anos, detetive, nunca atendi ninguém de lá."),
    ("2025-11-05", "Renata Prado", "coordenadora da noite, Scenic City Transit",
     "Vim de Belo Horizonte há onze anos e coordeno a noite desde 2021. São cinco linhas. Já escrevi três "
     "memorandos sobre a noite, e ninguém respondeu. Mandei para vocês o que pediram: as validações "
     "dos cartões e a planilha das últimas viagens. Saíram do sistema do jeito que estão. Ninguém aqui tem "
     "tempo de conferir."),
    ("2025-11-05", "Lorraine Pike", "motorista de ônibus da noite",
     "Quando o trem de carga fecha o cruzamento, eu desligo o motor e conto vagão. Os passageiros olham o "
     "relógio e não falam comigo. Não posso fazer nada. Eu também estou olhando."),
    ("2025-11-06", "Patty Rowe", "garçonete em Kimball",
     "O Walter? Banqueta do canto, sexta sim, sexta também. Chega quando o salão acalma, e só levanta quando "
     "eu começo a virar as cadeiras. A cozinha fecha às onze, e ele paga uns minutos antes, para eu não ter "
     "que reabrir o caixa. Naquela sexta de fevereiro trouxe um pote de mel para a minha neta, que faz anos no"
     " dia 21."),
    ("2025-11-07", "Dra. Helen Zhou", "médica-legista",
     "As causas, por ordem de data: indeterminada, traumatismo, asfixia, indeterminada, traumatismo, asfixia. "
     "Quase todos ficaram dias ao relento, e 'indeterminada' é falta de resposta, não é resposta. Eu não "
     "assino mais do que isso."),
    ("2025-11-10", "Tess Calloway", "repórter do Chattanooga Ledger",
     "Publiquei o que tinha. O mapa era meu, os seis meses de trabalho eram meus. A fonte é uma pessoa que eu "
     "conheço há anos, e nome eu não dou."),
    ("2025-11-12", "Det. Paul Renner", "força-tarefa, memorando para a coletiva",
     "Seis corpos, uma encosta. O centro dos seis pontos cai a menos de cem metros da casa de Walter Boone, 63, "
     "que mora sozinho e dirige um Buick azul. Ele achou dois dos corpos. Cinco das seis vítimas moravam a poucos "
     "minutos dele. Para a noite de Hannah Boyd ele apresentou um recibo de Kimball, impresso às 10h58 da noite. "
     "São vinte e sete milhas, trinta e cinco minutos de estrada: às 11h35 já podia estar de volta, e a última "
     "mensagem dela é das 11h44. Sobra tempo. O resto é convencer o promotor."),
]

# (data, título, texto)
NOTICIAS = [
    ("2024-08-24", "Corpo achado em trilha é de funcionário de hospital",
     "O corpo encontrado na manhã de sexta em uma trilha de Lookout Mountain é o de Marcus Tillery, 34, "
     "desaparecido desde o dia 14. Um morador que passeava com o cachorro fez o achado. A polícia não divulgou a "
     "causa da morte."),
    ("2024-11-06", "Professora aposentada morre na montanha",
     "Carol Ann Whitfield, 58, foi encontrada na terça-feira perto da trilha do paredão. Ex-alunos deixaram "
     "flores no estacionamento de Cravens. As autoridades investigam as circunstâncias."),
    ("2025-03-10", "Garçonete desaparecida é encontrada morta",
     "Hannah Boyd, 27, sumiu em 21 de fevereiro, depois do trabalho. É a terceira morte em trilhas da encosta em "
     "sete meses. A polícia pede que as pessoas não caminhem sozinhas."),
    ("2025-05-25", "Quarto corpo na encosta",
     "Denise Okafor, 41, saiu do trabalho em 15 de maio e não chegou em casa. A família diz que ela tomava "
     "ônibus todos os dias. O gabinete do xerife não quis comentar se os casos têm relação."),
    ("2025-06-08", "Quatro mortes, uma montanha",
     "O Ledger pôs os quatro corpos em um mapa, e eles cabem em um círculo de três quilômetros. Uma pessoa que "
     "teve acesso aos laudos disse ao jornal que houve asfixia e que os relógios das vítimas foram levados. Se for "
     "verdade, alguém está guardando lembranças. O mapa completo está na página A8."),
    ("2025-08-31", "Recepcionista de hotel é a quinta vítima",
     "Peter Lindqvist, 52, foi encontrado no sábado por um morador da encosta, o mesmo que achou a primeira "
     "vítima. A prefeitura discute fechar as trilhas à noite."),
    ("2025-10-03", "Sexta morte leva cidade ao limite",
     "Dennis Rourke, 47, dono de uma loja de ferramentas em Brainerd, foi achado na quinta-feira. O condado criou "
     "uma força-tarefa. A polícia não comenta o que foi encontrado com os corpos. A loja segue aberta: pelo contrato, a "
     "parte dele passa inteira para o sócio."),
    ("2025-10-19", "Quem é o homem do cachorro?",
     "Ele mora sozinho no meio do mapa e achou dois dos seis corpos. Vizinhos dizem que sai antes do amanhecer. O "
     "Ledger apurou que a força-tarefa já o ouviu duas vezes. Procurado, ele perguntou se o repórter tinha perdido "
     "alguma luva."),
]

# (caso, item, observação)
PERTENCES = [
    ("V1", "carteira", "documentos e 23 dólares"),
    ("V1", "celular", "sem bateria"),
    ("V1", "cordão de pescoço", "com o crachá do hospital"),
    ("V1", "chaves", "casa"),
    ("V1", "aliança", "no dedo"),
    ("V1", "sapatos", "sola limpa"),
    ("V2", "celular", "última foto às 17h38: o sol encostando no horizonte"),
    ("V2", "relógio de pulso", "funcionando, na hora certa"),
    ("V2", "cartão do ônibus", "na carteira"),
    ("V2", "carteira", "documentos e 41 dólares"),
    ("V2", "chave do carro", "Subaru"),
    ("V2", "garrafa de água", "pela metade"),
    ("V2", "botas de trilha", "barro até o cano"),
    ("V3", "mochila", "avental dobrado e um livro da biblioteca"),
    ("V3", "envelope", "gorjetas, 61 dólares"),
    ("V3", "celular", "sem bateria"),
    ("V3", "relógio de pulso", "no pulso"),
    ("V3", "chaves", "apartamento"),
    ("V3", "tênis", "sola limpa"),
    ("V4", "bolsa", "carteira com 18 dólares e lista de compras"),
    ("V4", "celular", "tela trincada, sem bateria"),
    ("V4", "relógio digital", "no pulso"),
    ("V4", "brincos", "os dois"),
    ("V4", "sapatos", "sola limpa"),
    ("V5", "carteira", "documentos e 55 dólares"),
    ("V5", "crachá do hotel", "preso no paletó"),
    ("V5", "óculos", "no bolso, inteiros"),
    ("V5", "relógio de pulso", "no pulso"),
    ("V5", "livro de bolso", "marcador na página 212"),
    ("V5", "celular", "sem bateria"),
    ("V5", "sapatos", "sola limpa"),
    ("V6", "carteira", "documentos e 140 dólares"),
    ("V6", "celular", "desligado"),
    ("V6", "chave da picape", "a picape estava na loja"),
    ("V6", "botinas", "sola limpa"),
]
