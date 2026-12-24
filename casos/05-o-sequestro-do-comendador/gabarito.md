# Gabarito do Caso 05

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

As consultas abaixo são um caminho possível. Neste caso, há muitos outros. Se o seu chega às mesmas respostas com evidências independentes, ele também está certo.

## Pergunta 1: quando ele saiu, e por que o portão não mostra ninguém?

### O intervalo

```sql
SELECT f.horario, p.nome AS autor, f.descricao
FROM fotos AS f
JOIN pessoas AS p ON p.id = f.autor_id
WHERE f.horario >= '2026-10-18 00:00'
ORDER BY f.horario;
```

| horario | autor | descricao |
|---|---|---|
| 2026-10-18 00:10 | Hugo Bastos | Luzinhas da festa no jardim, com o Comendador ao fundo |
| 2026-10-18 00:41 | Olga Teles | Flores do jardim à noite, com um pedestal vazio no canto |
| 2026-10-18 08:52 | Eunice Carvalho | Pedestal vazio, de perto |

O Comendador sumiu entre **0h10 e 0h41**.

### O relatório de Eunice

```sql
SELECT COUNT(*) AS passagens
FROM acessos
WHERE leitor = 'jardim'
  AND horario BETWEEN '2026-10-18 00:00' AND '2026-10-18 00:59';
```

| passagens |
|---|
| 0 |

O relatório está certo sobre o que o leitor registrou. Mas Hugo e Olga fotografaram o jardim nesse intervalo, e o porteiro diz ter passado por lá à meia-noite. **Um registro que contradiz três fontes precisa ser investigado.**

### O relógio do jardim

Jurandir faz a ronda sempre no mesmo passo. Por isso, a entrada dele no jardim deveria vir sempre os mesmos minutos depois da entrada na portaria. Numerando as rondas em cada leitor, dá para comparar:

```sql
WITH rondas AS (
    SELECT leitor, horario,
           ROW_NUMBER() OVER (PARTITION BY leitor ORDER BY horario) AS ronda
    FROM acessos
    WHERE chaveiro = 1
      AND direcao = 'entrada'
)
SELECT (strftime('%s', j.horario) - strftime('%s', p.horario)) / 60 AS minutos,
       COUNT(*) AS rondas,
       MIN(p.horario) AS primeira,
       MAX(p.horario) AS ultima
FROM rondas AS p
JOIN rondas AS j ON j.ronda = p.ronda
WHERE p.leitor = 'portaria'
  AND j.leitor = 'jardim'
GROUP BY minutos
ORDER BY primeira;
```

| minutos | rondas | primeira | ultima |
|---|---|---|---|
| 3 | 135 | 2026-09-21 00:00 | 2026-10-17 22:00 |
| 63 | 4 | 2026-10-18 00:00 | 2026-10-18 06:00 |

A diferença é de 3 minutos em todas as rondas, até a meia-noite de domingo. A partir dali, passa a 63. **O relógio do jardim adiantou 60 minutos à meia-noite.** Trocando `'jardim'` por `'escritório'` ou `'oficina'`, a diferença nunca muda: 6 e 10 minutos. O problema é só do jardim.

A regra de correção é: **no jardim, a partir de 18/10 à 0h, subtraia uma hora.** Os registros de sábado estão certos.

Três fotos servem de prova independente, porque o celular tem outro relógio. Cada uma cai dentro da visita do seu autor, já corrigida: Hugo, das 0h07 às 0h16, Olga, das 0h37 às 0h52, e Eunice, das 8h50 às 8h54.

## Pergunta 2: com quem estava o chaveiro?

### Quem estava no jardim

```sql
SELECT chaveiro,
       MIN(CASE WHEN direcao = 'entrada' THEN strftime('%H:%M', horario, '-1 hour') END) AS entrada,
       MIN(CASE WHEN direcao = 'saida' THEN strftime('%H:%M', horario, '-1 hour') END) AS saida
FROM acessos
WHERE leitor = 'jardim'
  AND horario BETWEEN '2026-10-18 01:00' AND '2026-10-18 01:59'
GROUP BY chaveiro
ORDER BY entrada;
```

| chaveiro | entrada | saida |
|---|---|---|
| 1 | 00:03 | 00:04 |
| 16 | 00:07 | 00:16 |
| 31 | 00:12 | 00:21 |
| 17 | 00:24 | 00:33 |
| 27 | 00:37 | 00:52 |

O chaveiro 1 é da ronda, antes da foto de 0h10. Restam quatro: 16, 17, 27 e 31.

### De quem é o 17?

São 72 entregas, e quase todo chaveiro já teve vários donos. O caderno tem ainda duas armadilhas. As datas estão em `DD/MM/AAAA`, que não se ordena como texto, e os nomes foram escritos de vários jeitos. Esta consulta trata as duas e usa `LEAD` para achar o dia em que cada posse termina:

```sql
WITH entregas AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           chaveiro,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(entregue_a)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS nome
    FROM caderno_chaveiros
)
SELECT chaveiro, nome, data AS inicio,
       LEAD(data) OVER (PARTITION BY chaveiro ORDER BY data) AS fim
FROM entregas
WHERE chaveiro IN (16, 17, 27, 30, 31)
ORDER BY chaveiro, inicio;
```

| chaveiro | nome | inicio | fim |
|---|---|---|---|
| 16 | ingrid sales | 2026-09-22 | 2026-09-28 |
| 16 | renan coelho | 2026-09-28 | 2026-10-08 |
| 16 | renan coelho | 2026-10-08 | 2026-10-16 |
| 16 | hugo bastos | 2026-10-16 | NULL |
| 17 | valdir rocha | 2026-08-28 | 2026-09-26 |
| 17 | murilo dantas | 2026-09-26 | 2026-10-03 |
| 17 | beatriz moura | 2026-10-03 | NULL |
| 27 | olga teles | 2026-08-28 | NULL |
| 30 | valdir rocha | 2026-09-25 | NULL |
| 31 | ciro fontes | 2026-09-22 | 2026-10-11 |
| 31 | raquel nunes | 2026-10-11 | NULL |

Na noite da festa, o 17 estava com **Beatriz Moura**, e não com Valdir, que usa o 30 desde 25 de setembro. Entre os dois, ele ainda foi de Murilo. Os quatro da lista são Hugo (16), Beatriz (17), Olga (27) e Raquel (31).

**A armadilha:** quem procura a entrega "mais recente" sem converter a data chega a Valdir, porque `'28/08/2026'` vem depois de `'03/10/2026'` na ordem dos textos. Quem une o caderno a `pessoas` sem limpar os nomes também chega a ele, porque as linhas de `MURILO DANTAS` e `Moura, Beatriz` somem do resultado:

```sql
SELECT c.chaveiro, p.nome, c.data
FROM caderno_chaveiros AS c
JOIN pessoas AS p ON p.nome = c.entregue_a
WHERE c.chaveiro = 17;
```

| chaveiro | nome | data |
|---|---|---|
| 17 | Valdir Rocha | 28/08/2026 |

Nenhum dos dois erros gera aviso, e os dois incriminam a mesma pessoa.

### Quem subiu mais pesado?

O Comendador pesa 14 kg, segundo `patrimonio`. O elevador registra o peso de cada viagem, e um mês de dados mostra o peso normal de cada pessoa. A média usa só as viagens anteriores à festa:

```sql
WITH entregas AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           chaveiro,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(entregue_a)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS nome
    FROM caderno_chaveiros
),
posses AS (
    SELECT chaveiro, nome, data AS inicio,
           LEAD(data) OVER (PARTITION BY chaveiro ORDER BY data) AS fim
    FROM entregas
),
viagens AS (
    SELECT e.horario, e.origem, e.destino, e.peso_kg, p.nome
    FROM elevador AS e
    JOIN posses AS p ON p.chaveiro = e.chaveiro
                    AND e.horario >= p.inicio
                    AND (p.fim IS NULL OR e.horario < p.fim)
),
normal AS (
    SELECT nome, AVG(peso_kg) AS media
    FROM viagens
    WHERE horario < '2026-10-17 20:00'
    GROUP BY nome
)
SELECT v.horario, v.nome, v.origem, v.destino, v.peso_kg,
       ROUND(v.peso_kg - n.media, 1) AS a_mais
FROM viagens AS v
JOIN normal AS n ON n.nome = v.nome
WHERE v.horario >= '2026-10-18 00:00'
ORDER BY v.horario;
```

| horario | nome | origem | destino | peso_kg | a_mais |
|---|---|---|---|---|---|
| 2026-10-18 00:19 | hugo bastos | 0 | 2 | 79 | -6.5 |
| 2026-10-18 00:26 | raquel nunes | 0 | 1 | 63 | 3.2 |
| 2026-10-18 00:37 | beatriz moura | 0 | 5 | 74 | 12.7 |
| 2026-10-18 00:53 | olga teles | 0 | 6 | 71 | -6.4 |
| 2026-10-18 01:36 | valdir rocha | 0 | 3 | 108 | 18.1 |
| 2026-10-18 06:20 | beatriz moura | 5 | -1 | 76 | 14.7 |
| 2026-10-18 06:59 | valdir rocha | 3 | 0 | 89 | -0.9 |
| 2026-10-18 07:14 | beatriz moura | -1 | 5 | 62 | 0.7 |
| 2026-10-18 07:29 | ingrid sales | 2 | 0 | 57 | -3.4 |
| 2026-10-18 07:44 | ingrid sales | 0 | 2 | 57 | -3.4 |
| 2026-10-18 08:02 | théo lacerda | 4 | 0 | 47 | -3.7 |
| 2026-10-18 08:20 | théo lacerda | 0 | 4 | 48 | -2.7 |
| 2026-10-18 08:40 | zulmira teles | 6 | 0 | 55 | -1.6 |
| 2026-10-18 08:44 | zulmira teles | 0 | 6 | 55 | -1.6 |
| 2026-10-18 08:46 | hugo bastos | 2 | -1 | 78 | -7.5 |
| 2026-10-18 08:48 | eunice carvalho | 2 | 0 | 66 | -4.7 |
| 2026-10-18 09:01 | hugo bastos | -1 | 2 | 79 | -6.5 |
| 2026-10-18 09:07 | valdir rocha | 0 | 3 | 88 | -1.9 |

Beatriz sai do jardim à 0h33 e, à 0h37, sobe ao 5º andar com cerca de 13 kg a mais. Como a balança varia 1 kg, isso combina com os 14 kg do Comendador. Os outros três não carregavam esse peso. Raquel tem uns 3 kg a mais pela média, ou 5 pela mediana, o que combina com o bolo e o suco. As diferenças negativas vêm da média, que inclui viagens com companhia.

**Média ou mediana?** Uma única viagem a dois já puxa a média para cima. A **mediana**, o valor do meio quando os pesos estão em ordem, quase não se abala:

```sql
WITH entregas AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           chaveiro,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(entregue_a)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS nome
    FROM caderno_chaveiros
),
posses AS (
    SELECT chaveiro, nome, data AS inicio,
           LEAD(data) OVER (PARTITION BY chaveiro ORDER BY data) AS fim
    FROM entregas
),
viagens AS (
    SELECT e.horario, e.origem, e.destino, e.peso_kg, p.nome
    FROM elevador AS e
    JOIN posses AS p ON p.chaveiro = e.chaveiro
                    AND e.horario >= p.inicio
                    AND (p.fim IS NULL OR e.horario < p.fim)
),
ordenadas AS (
    SELECT nome, peso_kg,
           ROW_NUMBER() OVER (PARTITION BY nome ORDER BY peso_kg) AS ordem,
           COUNT(*) OVER (PARTITION BY nome) AS total
    FROM viagens
    WHERE horario < '2026-10-17 20:00'
)
SELECT nome,
       ROUND(AVG(peso_kg), 1) AS media,
       MAX(CASE WHEN ordem = (total + 1) / 2 THEN peso_kg END) AS mediana,
       MAX(peso_kg) AS maior
FROM ordenadas
WHERE nome IN ('beatriz moura', 'hugo bastos', 'olga teles', 'raquel nunes',
               'valdir rocha', 'vicente amorim')
GROUP BY nome
ORDER BY nome;
```

| nome | media | mediana | maior |
|---|---|---|---|
| beatriz moura | 61.3 | 61 | 65 |
| hugo bastos | 85.5 | 78 | 149 |
| olga teles | 77.4 | 72 | 133 |
| raquel nunes | 59.8 | 58 | 128 |
| valdir rocha | 89.9 | 88 | 159 |
| vicente amorim | 76.3 | 76 | 83 |

A conclusão é a mesma com as duas medidas, mas a mediana é mais segura aqui.

**E o peso a mais de Valdir?** São 18 kg pela média e 20 pela mediana. A caixa de som pesa 20 kg, e ele contou que a levou. O chaveiro dele não passou pelo portão do jardim no domingo.

**A armadilha:** usar a média por chaveiro, e não por pessoa.

```sql
SELECT ROUND(AVG(peso_kg), 1) AS media_do_17
FROM elevador
WHERE chaveiro = 17
  AND horario < '2026-10-17 20:00';
```

| media_do_17 |
|---|
| 73.0 |

Essa média mistura Valdir, Murilo e Beatriz. Com ela, os 74 kg daquela noite parecem normais, e a melhor evidência do caso desaparece.

### O peso confirma o caderno

O andar e o peso também mostram as trocas de dono do 17, sem depender dos nomes escritos à mão:

```sql
SELECT CASE WHEN horario < '2026-09-26' THEN '1: até 25/09'
            WHEN horario < '2026-10-03' THEN '2: de 26/09 a 02/10'
            ELSE '3: desde 03/10' END AS periodo,
       MAX(origem, destino) AS andar,
       MIN(peso_kg) AS menor, MAX(peso_kg) AS maior, COUNT(*) AS viagens
FROM elevador
WHERE chaveiro = 17
  AND horario < '2026-10-17 20:00'
GROUP BY periodo, andar;
```

| periodo | andar | menor | maior | viagens |
|---|---|---|---|---|
| 1: até 25/09 | 3 | 87 | 91 | 8 |
| 2: de 26/09 a 02/10 | 3 | 81 | 153 | 12 |
| 3: desde 03/10 | 5 | 60 | 65 | 27 |

Com dois argumentos, `MAX` devolve o maior deles. Desde 03/10, o 17 vai ao 5º andar com o peso de Beatriz. Além disso, às 7h14, quem o usa pesa 62 kg, dentro do normal dela.

Isso responde à regra da casa: o caderno diz de quem era o chaveiro, o portão diz que ele esteve no jardim, e a balança do elevador apoia as duas coisas sem depender dos nomes nem do relógio do jardim.

### E se fosse o Vicente?

Vicente também mora no 5º andar e pesa cerca de 76 kg. Sozinho, com o chaveiro 17, ele explicaria as viagens de 74 e 76 kg **sem anão nenhum**. É a melhor explicação alternativa, e vale enfrentá-la:

- às 7h14, quem volta da oficina com o 17 pesa 62 kg. Vicente teria de ter passado o chaveiro a alguém com o peso de Beatriz;
- o chaveiro do próprio Vicente sobe às 22h56 de sábado e não aparece mais;
- a própria Beatriz conta que subiu por volta da meia-noite e meia.

Os dados tornam essa versão improvável, mas não impossível.

**E a Wanda?** Ela mora no mesmo andar e pesa cerca de 63 kg, quase o mesmo que Beatriz. O elevador, sozinho, não separa as duas. Quem separa é o caderno, que nunca entregou o 17 a Wanda. Além disso, o chaveiro dela, o 4, sobe às 23h17 de sábado e não aparece mais, e a própria Beatriz conta que subiu por volta da meia-noite e meia. Por isso uma fonte só não basta.

## Pergunta 3: onde ele está agora?

```sql
SELECT horario, 'elevador' AS fonte,
       origem || ' para ' || destino || ', ' || peso_kg || ' kg' AS registro
FROM elevador
WHERE chaveiro = 17
  AND horario >= '2026-10-18 00:00'
UNION ALL
SELECT horario, leitor, direcao
FROM acessos
WHERE chaveiro = 17
  AND leitor <> 'jardim'
  AND horario >= '2026-10-18 00:00'
ORDER BY horario;
```

| horario | fonte | registro |
|---|---|---|
| 2026-10-18 00:37 | elevador | 0 para 5, 74 kg |
| 2026-10-18 06:20 | elevador | 5 para -1, 76 kg |
| 2026-10-18 06:23 | oficina | entrada |
| 2026-10-18 07:10 | oficina | saida |
| 2026-10-18 07:14 | elevador | -1 para 5, 62 kg |

Às 6h20, Beatriz desce ao subsolo com 76 kg. Fica 47 minutos na oficina e volta com 62 kg. **O peso a mais ficou lá embaixo.**

Alguém o tirou da oficina depois?

```sql
SELECT horario, chaveiro, direcao
FROM acessos
WHERE leitor = 'oficina'
  AND horario > '2026-10-18 07:10';
```

| horario | chaveiro | direcao |
|---|---|---|
| 2026-10-18 08:48 | 16 | entrada |
| 2026-10-18 08:57 | 16 | saida |

Só Hugo (16) entrou, e subiu com o peso de sempre. Às 10h, o Comendador provavelmente está na **oficina**. Hugo ainda contou que havia algo coberto com um pano na bancada.

Fica uma ressalva: a escada também chega ao subsolo e não tem leitor. Se alguém tirou o Comendador dali por ela, com Hugo ou com Beatriz, os dados não mostram.

Quem parou na viagem de 0h37 procuraria no apartamento 504 e não acharia nada.

## Pergunta 4: quem imprimiu o bilhete?

O bilhete tem uma folha e foi achado às 8h40. Compare cada impressão com o chaveiro que estava no escritório naquele minuto:

```sql
WITH entregas AS (
    SELECT substr(data, 7, 4) || '-' || substr(data, 4, 2) || '-' || substr(data, 1, 2) AS data,
           chaveiro,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(entregue_a)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS nome
    FROM caderno_chaveiros
),
posses AS (
    SELECT chaveiro, nome, data AS inicio,
           LEAD(data) OVER (PARTITION BY chaveiro ORDER BY data) AS fim
    FROM entregas
),
visitas AS (
    SELECT chaveiro, direcao, horario AS entrada,
           LEAD(horario) OVER (PARTITION BY chaveiro ORDER BY horario) AS saida
    FROM acessos
    WHERE leitor = 'escritório'
)
SELECT i.horario, i.paginas, LOWER(TRIM(i.usuario)) AS usuario, p.nome AS no_escritorio
FROM impressoes AS i
JOIN visitas AS v ON v.direcao = 'entrada'
                 AND i.horario BETWEEN v.entrada AND v.saida
JOIN posses AS p ON p.chaveiro = v.chaveiro
                AND i.horario >= p.inicio
                AND (p.fim IS NULL OR i.horario < p.fim)
WHERE LOWER(TRIM(i.usuario)) <> p.nome;
```

| horario | paginas | usuario | no_escritorio |
|---|---|---|---|
| 2026-10-18 08:11 | 1 | valdir rocha | théo lacerda |

Das 47 impressões do período, 46 batem com quem estava no escritório. A do bilhete é a única exceção: usuário de Valdir, chaveiro de **Théo Lacerda**, de 13 anos.

E onde estava o chaveiro de Valdir às 8h11?

```sql
SELECT horario, direcao
FROM acessos
WHERE leitor = 'portaria'
  AND chaveiro = 30
  AND horario >= '2026-10-18 00:00';
```

| horario | direcao |
|---|---|
| 2026-10-18 07:02 | saida |
| 2026-10-18 09:05 | entrada |

Fora do prédio, das 7h02 às 9h05, como ele contou.

Há mais um sinal: Théo desceu pelo elevador às 8h02 e subiu às 8h20, e o bilhete foi achado ali às 8h40. No depoimento, ele conta que viu o pedestal vazio, mas não diz que desceu nem que esteve no escritório.

**Provavelmente não é a mesma pessoa.** O chaveiro de Théo não passou pelo jardim no domingo, e o de Beatriz não passou pelo escritório. Théo soube do sumiço pela janela.

**Os dois podem ter combinado?** Nenhuma tabela registra conversas, então os dados não excluem isso. Também não há nada que o sugira.

## Pergunta 5: o que resta contra Valdir?

| Contra ele | Depois da investigação |
|---|---|
| Reclamou do anão em três assembleias | **Continua verdade**, mas não mostra que ele fez algo |
| O bilhete saiu com o usuário dele | Não há senha, e o chaveiro dele estava fora do prédio |
| O chaveiro 17 já foi dele | Deixou de ser em 25/09 e estava com Beatriz desde 03/10 |
| Subiu à 1h36 com uns 20 kg a mais | É o peso da caixa de som, que ele mesmo citou |
| O 17 sai do jardim à 1h33, no relógio errado, 3 minutos antes de Valdir subir | A saída foi à 0h33 |

Nenhuma evidência liga Valdir ao sumiço. Três delas só existiam por causa de um relógio errado, uma data mal ordenada e um usuário sem senha.

## A linha do tempo

| Hora real | O que os dados mostram | Fonte |
|---|---|---|
| 0h10 | O Comendador está no jardim | Foto de Hugo |
| 0h24 | O chaveiro de Beatriz entra no jardim | Portão, corrigido |
| 0h33 | O chaveiro de Beatriz sai | Portão, corrigido |
| 0h37 | Sobe ao 5º andar com uns 13 kg a mais | Elevador |
| 0h41 | O pedestal está vazio | Foto de Olga |
| 6h20 | Desce ao subsolo com uns 15 kg a mais | Elevador |
| 6h23 a 7h10 | Fica na oficina | Leitor da oficina |
| 7h14 | Sobe com o peso de sempre | Elevador |
| 8h05 a 8h16 | O chaveiro de Théo está no escritório | Leitor do escritório |
| 8h11 | Uma folha é impressa no usuário de Valdir | Impressora |
| 8h40 | Zulmira acha o bilhete | Depoimento |

## Conclusão modelo

> **O que aconteceu:** entre 0h24 e 0h33, alguém com o chaveiro de Beatriz esteve no jardim e, em seguida, subiu ao 5º andar com um peso a mais compatível com o do Comendador. Às 6h20, esse peso desceu para a oficina e não voltou.
>
> **O portão:** o relógio do leitor do jardim adiantou uma hora à meia-noite de domingo. As passagens existem, mas aparecem entre 1h e 2h.
>
> **O bilhete:** foi provavelmente impresso por Théo, no usuário de Valdir. Nada o liga ao sumiço.
>
> **Valdir:** nenhuma evidência aponta para ele.
>
> **Confiança:** alta no horário e no chaveiro. Alta em que Beatriz levou o Comendador, porque caderno, portão e peso concordam. Média para alta em que ele está na oficina. Alta em que o bilhete não saiu das mãos de Valdir, e média para alta em que foi Théo.
>
> **O que os dados não mostram:** quem segurava cada chaveiro, se Beatriz e Théo combinaram algo, o que havia na cabine do elevador, o texto de cada impressão, se alguém entrou no jardim de carona no chaveiro de outra pessoa, se alguém usou a escada e, principalmente, **por que** Beatriz o levou. Peso parecido não prova que o objeto é o mesmo.
>
> **O que eu diria na reunião:** nada, por enquanto. Antes, eu desceria à oficina e conversaria em particular com Beatriz e com os responsáveis por Théo.
>
> **O que mudar:** acertar o relógio do jardim, registrar a troca de chaveiros no sistema e pôr senha na impressora.

## Epílogo

Às 10h20, Eunice abriu a oficina. Sobre a bancada, secando, estava o Comendador Alcides: gorro vermelho recém-pintado, bochechas rosadas e, no pescoço, uma plaquinha com "30 anos".

A pista estava em `patrimonio`. Ele chegou ao jardim em 18 de outubro de 1996. Beatriz queria devolvê-lo novinho no dia do aniversário, e a surpresa seria na reunião das 11h.

Théo confessou antes da segunda pergunta. Quando viu o pedestal vazio pela janela, achou que era uma oportunidade de negócio. Pediu desculpas a Valdir, que passou meia hora fingindo estar bravo.

E o relógio? O leitor do jardim é antigo e ainda seguia o **horário de verão**, que o Brasil deixou de adotar em 2019. Todo ano, no terceiro domingo de outubro, ele se adiantava uma hora, e ninguém tinha notado.

Às 18h, havia 30 brigadeiros na escada do térreo. Quem os deixou lá, ninguém sabe. Mas o elevador registrou uma viagem do 3º andar.

## O que levar deste caso

- **"Ninguém passou" pode significar "ninguém passou neste relógio".** Compare as fontes antes de aceitar um mistério impossível.
- **Pergunte de quem era, e não só de quem é.** Donos, preços e cargos mudam. Use o que valia na data do fato.
- **Médias podem esconder misturas.** Confira se o grupo contém uma coisa só e se poucos valores extremos não a distorcem.
- **Enfrente a melhor explicação alternativa.** Uma conclusão vale mais quando você diz por que as outras são menos prováveis.
- **Erros diferentes podem apontar para o mesmo inocente.** Duas consultas erradas que concordam não são duas evidências.
- **Um caso pode ter mais de um autor.** Não force todos os fatos em uma única história.
- **Os dados mostram o que aconteceu, e raramente o motivo.** O "sequestro" era um presente.

Parabéns: você concluiu os cinco casos de SQL. A próxima parada é o Python.
