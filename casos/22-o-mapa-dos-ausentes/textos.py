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
     "folha por noite, já impressa com o nome da escala; o vigia preenche hora e hodômetro"),
    ("Dugan Towing", "guincho", "Dugan Towing", "DT-1",
     "caminhonete-guincho branca, barra de luz âmbar no teto",
     "caderno do motorista, com hora, hodômetro e tipo de serviço"),
    ("Scenic Parks", "manutenção das trilhas", "Posto do parque", "SP-4",
     "caminhonete branca, barra de luz âmbar no teto",
     "ficha de fechamento dos estacionamentos"),
    ("Hospital St. Brendan", "van dos funcionários", "Hospital St. Brendan", "SB-1",
     "van azul, com o nome do hospital", "planilha do turno"),
    ("River City Linen", "entrega de roupa de cama", "River City Linen", "RL-3",
     "furgão branco, sem luz no teto", "romaneio de entrega"),
]

# (colhido em, pessoa, papel, texto)
DEPOIMENTOS = [
    ("2024-08-16", "Keisha Tillery", "esposa de Marcus Tillery",
     "O Marcus lava lençol de hospital há nove anos. Sai às onze, chega em casa um pouco depois da "
     "meia-noite, come em pé, na pia, e me pergunta da aula. Na quinta acordei às três da manhã e o prato "
     "ainda estava coberto. Ele nunca usou relógio: dizia que o ônibus era o relógio dele. No cordão do "
     "pescoço vão sempre juntos o crachá e o cartão do ônibus. O cartão termina em 0619, e a gente se casou "
     "num 19 de junho. Ele mostrava isso para todo mundo, como se a máquina tivesse adivinhado."),
    ("2024-08-16", "Rosa Delgado", "colega de Marcus na lavanderia do hospital",
     "Saímos juntos na quarta, como sempre. Eu tenho carro, ele não. Passei por ele às onze e dez: estava no "
     "ponto, debaixo da baleia, balançando o cordão, e fez sinal para eu ir embora, que estava tudo bem. "
     "Ofereci carona mil vezes. Ele dizia que a casa dele era fora do meu caminho, e era verdade. Penso nisso "
     "todos os dias."),
    ("2024-11-04", "Robert Whitfield", "marido de Carol Ann Whitfield",
     "Todo domingo, da primavera até o frio, a Carol sobe para ver a tarde cair naquela pedra virada para o "
     "oeste. Eu tenho o joelho ruim e fico. Sai às quatro e meia, senta lá até as seis em ponto e às sete está "
     "no carro, ainda com luz. Foram trinta e um anos dando aula: ela faz tudo pelo relógio. Ontem saiu na "
     "mesma hora de sempre. Às oito eu liguei para o parque."),
    ("2024-11-05", "Dana Pruitt", "guarda do parque",
     "Achamos por volta das dez da manhã, embaixo de um trecho estreito da trilha do paredão, uns oito metros "
     "abaixo. Folha molhada na beirada e um risco comprido de bota na terra. Só as pegadas dela, e nenhuma ao "
     "lado. Não tinha lanterna. Todo ano alguém se perde nesta mesma semana. Já pedi uma placa: as pessoas "
     "acertam o relógio de casa e não acertam a caminhada."),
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
     "Eu corro ali aos domingos. Parei para amarrar o tênis e vi a mochila. Estava a uns quinze passos da "
     "estrada, nem era trilha direito. Lembro de pensar que quem deixou aquilo ali não quis andar muito."),
    ("2025-05-18", "Monica Okafor", "irmã de Denise Okafor, mora em Nashville",
     "Eu estava lavando a louça, em casa, em Nashville, com o relógio do fogão bem na minha frente: dez e "
     "quarenta e seis da noite, quinta-feira. A mensagem dizia: 'Fiquei a pé de novo. Arrumei carona, amanhã "
     "te ligo.' Respondi com um coração, e ela nunca viu o coração. A Denise andava com tudo contado, o "
     "dinheiro e o tempo. Até o cartão do ônibus ela escolheu: o que terminava em 0707, que é o dia do "
     "aniversário dela."),
    ("2025-05-19", "Tasha Reed", "colega de Denise na central de atendimento",
     "Nosso turno acaba às dez e quarenta e cinco. Naquela quinta a gente desceu junto e ficou conversando na "
     "porta da velha fábrica de pianos até o ônibus dela aparecer. Era o último, e ele passa ali antes das "
     "onze. Ela subiu, eu fui a pé para casa. A polícia me perguntou se ela parecia com medo. Parecia com sono."),
    ("2025-08-22", "Samuel Price", "porteiro da noite do Hotel Marlow",
     "Fiz a ronda da meia-noite de quarta-feira, dia 20, e anotei no livro: recepção trocada, tudo em ordem. O "
     "Peter já tinha saído fazia uns quarenta minutos. Passou por mim na porta giratória, me desejou uma noite "
     "sem hóspedes e foi para o ponto da esquina, com aquele livro debaixo do braço. Foi a última vez que eu vi "
     "o Peter. Quarta-feira, dia 20: está escrito de próprio punho."),
    ("2025-08-22", "Ingrid Lindqvist", "filha de Peter Lindqvist",
     "Meu pai fica na recepção das três às onze, de segunda a sexta. Não dirige desde a cirurgia no olho. O "
     "hotel dá o cartão do ônibus aos funcionários, e ele brincava que era o único benefício que nunca "
     "atrasava. A gente toma café junto toda quarta, na casa dele. Nesta quarta bati na porta e ninguém abriu. "
     "A cama estava feita, e o gato, com fome."),
    ("2025-10-04", "Grant Sewell", "sócio de Dennis Rourke",
     "Fechamos a loja às sete, no sábado. O Dennis ficou fazendo o caixa, eu fui direto para casa e não saí "
     "mais. Está na cara que é o mesmo homem: a mesma montanha, o mesmo jeito, e levou o relógio do Dennis, "
     "como levou o dos outros. Eu só quero que peguem esse sujeito antes do próximo."),
    ("2025-10-05", "Kelly Rourke", "filha de Dennis Rourke",
     "Meu pai dormia de relógio. Era do meu avô. Ônibus? Ele teve picape desde os dezesseis anos, acho que "
     "nunca entrou em um. A picape ficou na loja, trancada. Ele e o Grant vinham brigando por causa da "
     "sociedade: pelo contrato, se um morre, o outro fica com a loja inteira. Meu pai queria desfazer isso. "
     "Iam assinar na segunda-feira."),
    ("2025-10-10", "Rev. Amos Tully", "reverendo em Highland Park",
     "Cada pessoa que some nesta cidade tem o nome escrito no quadro da entrada da igreja. Foram sessenta e "
     "seis em dezoito meses. Apaguei sessenta, porque voltaram: uma briga, uma dívida, um hospital, uma "
     "vergonha. O jornal só imprime os seis. Quando alguém disser que os seis são parecidos, pergunte: "
     "parecidos com quem?"),
    ("2025-10-12", "Ray Colley", "telefonou de Knoxville para a linha de denúncias",
     "Fui eu. Os seis. Eu subia com eles e ficava com os relógios. Estão todos guardados, só não lembro onde. "
     "Pode escrever aí o meu nome, com dois L."),
    ("2025-10-13", "Olivia Tran", "ligou para a linha de denúncias",
     "Foi na noite de Halloween do ano passado, e eu estava fantasiada de abelha, o que não ajuda. Desci no fim "
     "da linha e não tinha mais ônibus. Uma caminhonete branca encostou, com uma luz amarela no teto. O homem "
     "disse que àquela hora não passava mais ninguém, e que me deixava em casa. Era educado. Foi a educação que "
     "me assustou. Liguei para a minha irmã na frente dele, e ele foi embora."),
    ("2025-10-14", "Ben Castellano", "ligou para a linha de denúncias",
     "Véspera de Ação de Graças, no ano passado, eu com uma torta no colo. O quiosque já estava fechado. Um "
     "sujeito de jaqueta escura, com um bordado no peito, encostou a caminhonete e perguntou para que lado eu "
     "ia. Olhou a torta, olhou para mim, que tenho um metro e noventa e cinco, e disse: 'Você dá conta de ir "
     "andando.' Dei. Mas por que ele parou, então?"),
    ("2025-10-14", "Ruth Ann Mabry", "ligou para a linha de denúncias",
     "Foi no domingo em que a gente adianta o relógio, neste ano. Eu me enrolei com a hora, claro, e fiquei a "
     "pé. O rapaz da caminhonete disse: 'A esta hora não passa mais ninguém, minha senhora.' Eu respondi que "
     "estava esperando o meu genro. Eu não tenho genro. Tenho setenta e um anos e ainda sei mentir."),
    ("2025-10-15", "Priya Raman", "ligou para a linha de denúncias",
     "Estão falando mal de um homem decente. No dia 12 de junho eu fiquei a pé, tarde da noite, e um segurança "
     "numa caminhonete branca me levou até a porta de casa, em Lookout Valley, e esperou eu acender a luz. Não "
     "aceitou dinheiro. Se todo mundo fosse assim, esta cidade era outra."),
    ("2025-10-16", "Jerome Fields", "ligou para a linha de denúncias",
     "Domingo de Páscoa, eu de terno. Esperei sozinho, com contêiner empilhado atrás de mim e a rodovia "
     "zunindo. Passou uma caminhonete branca, deu a volta e passou de novo, devagar. Não parou. Fui a pé, "
     "olhando para trás. Na semana seguinte comprei um carro."),
    ("2025-10-17", "Kayla Brooks", "ligou para a linha de denúncias",
     "Foi na véspera do 4 de julho, já tinha gente soltando fogos. Ele parou e perguntou para que lado eu ia. "
     "Falei que o meu namorado estava chegando de moto, e ele quis saber o nome do meu namorado. Quem pergunta "
     "isso? Inventei um nome. Ele disse que depois das onze não passa mais ninguém ali, e ficou esperando comigo "
     "até eu fingir que atendia o telefone."),
    ("2025-10-18", "Curtis Bell", "ligou para a linha de denúncias",
     "Eu estava no ônibus com a moça da central de atendimento, na noite em que ela sumiu. Descemos no fim da "
     "linha, éramos três a pé. Eu moro perto e fui andando; o outro também. Ela ficou debaixo da luz, mexendo no "
     "telefone. Quando virei a esquina, ouvi um motor pegar. Durante cinco meses eu disse a mim mesmo que não "
     "tinha ouvido nada."),
    ("2025-10-20", "Gladys Moreau", "vizinha de Walter Boone",
     "Ele sai de casa ainda no escuro e volta com coisas nos bolsos. E de madrugada, mais de uma vez, vi farol "
     "na estrada: uma caminhonete clara, com uma luz amarela em cima, subindo devagar. Não digo que é ele. Digo "
     "que durmo mal desde o ano passado."),
    ("2025-10-22", "Madame Celeste", "vidente, ligou para a linha de denúncias",
     "Sonhei com água parada e com a letra W. A primeira consulta é cortesia para a polícia."),
    ("2025-10-28", "Victor Halloran", "dono do Halloran Yards",
     "O pátio é propriedade privada, e a nossa segurança cuida dos dois lados da Broad, da rodovia até o riacho. "
     "O que acontece ali, meus homens resolvem. É assim desde o meu pai. A câmera do portão grava por cima de si "
     "mesma a cada trinta dias, então não posso ajudar com datas. As folhas do caminhão e as notas de "
     "combustível dos últimos três meses eu já mandei. Ninguém me disse para que servem."),
    ("2025-10-28", "Cal Dugan", "motorista de guincho",
     "Minha caminhonete é branca e tem luz amarela, sim. Desde junho metade da cidade me olha torto por isso. "
     "Ando de noite porque é de noite que os carros quebram. Está tudo no caderno: hora, milha e serviço. Pode "
     "levar o caderno."),
    ("2025-10-29", "Neal Hargrove", "vigia da noite, Halloran Yards",
     "De quarta a domingo, das nove e meia da noite às seis. Cuido do portão, do pátio e da calçada. Depois das "
     "onze não passa mais ninguém aqui. O ponto fica vazio, nunca vi passageiro parado, e nunca precisei chamar "
     "a polícia: pode conferir. Da noite da moça da central de atendimento eu sei responder, porque guardo "
     "recibo para o imposto. Saí para jantar, como tenho direito, e às onze e cinquenta e oito estava em "
     "Kimball, pagando a conta. São vinte e sete milhas. Das outras noites eu não lembro."),
    ("2025-10-29", "Otis Grady", "vigia da noite, Halloran Yards",
     "Faço segunda e terça. O Neal faz o resto da semana: ele é de Jasper, gosta da noite. A folha do caminhão "
     "já vem impressa com o nome de quem está na escala, e a gente só preenche hora e hodômetro. Em agosto minha "
     "filha teve bebê, e o Neal me cobriu nas terças. Acho que ninguém trocou o nome na folha. É uma menina, "
     "nasceu no dia 19, com três quilos e duzentos. Quer ver a foto?"),
    ("2025-10-30", "Walter Boone", "morador da encosta",
     "Eu acho coisas. Luva, chave, uma dentadura uma vez. Ando ali às seis da manhã com a Biscuit há onze anos, "
     "e entrego tudo no posto do parque, com dia e hora. Dois desses corpos fui eu que achei, sim. Quem mais ia "
     "achar? Na noite da moça da churrascaria eu estava em Kimball, como toda sexta: sopa, torta de noz-pecã e a "
     "Patty me contando da neta. Guardo os recibos numa caixa de sapato. Dei ao investigador. Ele olhou a hora e "
     "sorriu."),
    ("2025-10-30", "Leon Tate", "manutenção das trilhas",
     "Fecho os estacionamentos quando o sol se põe, e a hora muda todo dia. No domingo em que a professora sumiu "
     "cheguei a Cravens às seis e dez. Já estava escuro, e tinha um carro só, um Subaru verde. Deixei o aviso no "
     "para-brisa e a cancela aberta, que é o que manda o manual. Eu devia ter esperado."),
    ("2025-10-31", "June Albright", "dona do quiosque de café",
     "Vendo café na calçada desde que o ponto existe. Fecho às onze e quinze, pego o último ônibus e vou para "
     "casa. O que acontece depois eu não sei, e não vi nada. As pessoas esquecem de tudo: guarda-chuva, marmita, "
     "cartão. Vai para uma caixa de charutos, na guarita. Neste ano, no primeiro sábado de março, o meu cartão "
     "estava zerado e eu estava apertada, e me deram um da caixa, com saldo. Usei até acabar. Isso é crime?"),
    ("2025-11-03", "Edna Marsh", "supervisora do atendimento 911",
     "Vinte e nove anos atendendo telefone nesta cidade. Quer saber como é um bairro? Veja do que ele reclama. "
     "Um liga por causa de cachorro, outro por causa de tiro, e onde não mora ninguém liga o alarme. Todo lugar "
     "por onde passa gente reclama de alguma coisa. O pastor diz que no paraíso não há queixa. Pois em vinte e "
     "nove anos, detetive, nunca atendi ninguém do paraíso. Pense no que isso quer dizer. Não é o que o pastor "
     "pensa."),
    ("2025-11-05", "Renata Prado", "coordenadora da noite, Scenic City Transit",
     "Vim de Belo Horizonte há onze anos e coordeno a noite desde 2021. São cinco linhas, e cada uma tem a sua "
     "última viagem. A regra é antiga: o último ônibus sai na hora, com ou sem quem estava para chegar. Já "
     "escrevi três memorandos pedindo cinco minutos de tolerância. Mandei para vocês a planilha das últimas "
     "viagens de todas as linhas, com o previsto e o real, e as validações dos cartões. Ninguém me perguntou "
     "nada sobre elas."),
    ("2025-11-05", "Lorraine Pike", "motorista de ônibus da noite",
     "Quando o trem de carga fecha o cruzamento, eu desligo o motor e conto vagão. Os passageiros olham o "
     "relógio e não falam comigo. Eu sei o que eles estão pensando. Eu também estou pensando, e não posso fazer "
     "nada."),
    ("2025-11-06", "Patty Rowe", "garçonete em Kimball",
     "O Walter? Banqueta do canto, sexta sim, sexta também. Chega umas nove e meia, quando o salão acalma, e só "
     "levanta quando eu começo a virar as cadeiras. A cozinha fecha às onze, e ele paga uns minutos antes, para "
     "eu não ter que reabrir o caixa. Naquela sexta de fevereiro trouxe um pote de mel para a minha neta, que "
     "faz anos no dia 21. O seu colega marcou de me ligar às oito e ligou às sete, eu ainda de touca. Detetive "
     "com pressa é assim."),
    ("2025-11-07", "Dra. Helen Zhou", "médica-legista",
     "As causas, por ordem de data: indeterminada, traumatismo, asfixia, indeterminada, traumatismo, asfixia. "
     "Não desenhem nada com isso. Quase todos ficaram dias ao relento, e 'indeterminada' é falta de resposta, "
     "não é resposta. Reparem nos sapatos, que ninguém me perguntou. Quem anda até ali chega com barro."),
    ("2025-11-10", "Tess Calloway", "repórter do Chattanooga Ledger",
     "Publiquei o que tinha. O mapa era meu, os seis meses de trabalho eram meus. Sobre os relógios, eu tinha uma "
     "fonte. Uma. Prefiro não falar mais disso."),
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
     "uma força-tarefa. A polícia não comenta o que foi encontrado com os corpos."),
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
