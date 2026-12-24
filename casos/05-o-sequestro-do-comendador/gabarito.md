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
| 8 | 00:07 | 00:16 |
| 9 | 00:12 | 00:21 |
| 17 | 00:24 | 00:33 |
| 27 | 00:37 | 00:52 |

O chaveiro 1 é da ronda, antes da foto de 0h10. Restam quatro: 8, 9, 17 e 27.

### De quem é o 17?

O caderno tem duas armadilhas. As datas estão em `DD/MM/AAAA`, que não se ordena como texto, e os nomes foram escritos de vários jeitos. Esta consulta trata as duas e usa `LEAD` para achar o dia em que cada posse termina:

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
WHERE chaveiro IN (8, 9, 17, 27, 30)
ORDER BY chaveiro, inicio;
```

| chaveiro | nome | inicio | fim |
|---|---|---|---|
| 8 | hugo bastos | 2026-08-28 | NULL |
| 9 | ciro fontes | 2026-08-28 | 2026-10-10 |
| 9 | raquel nunes | 2026-10-10 | NULL |
| 17 | valdir rocha | 2026-08-28 | 2026-10-03 |
| 17 | beatriz moura | 2026-10-03 | NULL |
| 27 | olga teles | 2026-08-28 | NULL |
| 30 | valdir rocha | 2026-10-02 | NULL |

Na noite da festa, o 17 estava com **Beatriz Moura**, e não com Valdir, que usa o 30 desde 2 de outubro. Os quatro da lista são Hugo (8), Raquel (9), Beatriz (17) e Olga (27).

**A armadilha:** quem procura a entrega "mais recente" sem converter a data chega a Valdir, porque `'28/08/2026'` vem depois de `'03/10/2026'` na ordem dos textos. Quem une o caderno a `pessoas` sem limpar os nomes também chega a ele, porque a linha de `Moura, Beatriz` some do resultado:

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
| 2026-10-18 00:18 | hugo bastos | 0 | 2 | 79 | -2.3 |
| 2026-10-18 00:23 | raquel nunes | 0 | 1 | 63 | 4.7 |
| 2026-10-18 00:35 | beatriz moura | 0 | 5 | 75 | 13.9 |
| 2026-10-18 00:54 | olga teles | 0 | 6 | 72 | -2.1 |
| 2026-10-18 01:36 | valdir rocha | 0 | 3 | 108 | 20.1 |
| 2026-10-18 06:20 | beatriz moura | 5 | -1 | 75 | 13.9 |
| 2026-10-18 07:00 | valdir rocha | 3 | 0 | 88 | 0.1 |
| 2026-10-18 07:12 | beatriz moura | -1 | 5 | 61 | -0.1 |
| 2026-10-18 07:29 | ingrid sales | 2 | 0 | 57 | -4.2 |
| 2026-10-18 07:44 | ingrid sales | 0 | 2 | 57 | -4.2 |
| 2026-10-18 08:02 | théo lacerda | 4 | 0 | 47 | -3.4 |
| 2026-10-18 08:18 | théo lacerda | 0 | 4 | 47 | -3.4 |
| 2026-10-18 08:40 | zulmira teles | 6 | 0 | 55 | -3.3 |
| 2026-10-18 08:44 | zulmira teles | 0 | 6 | 55 | -3.3 |
| 2026-10-18 08:46 | hugo bastos | 2 | -1 | 78 | -3.3 |
| 2026-10-18 08:48 | eunice carvalho | 2 | 0 | 66 | -0.3 |
| 2026-10-18 08:59 | hugo bastos | -1 | 2 | 79 | -2.3 |
| 2026-10-18 09:07 | valdir rocha | 0 | 3 | 88 | 0.1 |

Beatriz sai do jardim à 0h33 e, à 0h35, sobe ao 5º andar com cerca de 14 kg a mais. Os outros três não carregavam esse peso. Raquel tem uns 5 kg a mais, o que combina com o bolo e o suco. Diferenças pequenas ou negativas vêm da média, que inclui viagens com compras ou companhia.

**E os 20 kg a mais de Valdir?** A caixa de som pesa 20 kg, e ele contou que a levou. O chaveiro dele não passou pelo portão do jardim no domingo.

**A armadilha:** usar a média por chaveiro, e não por pessoa.

```sql
SELECT ROUND(AVG(peso_kg), 1) AS media_do_17
FROM elevador
WHERE chaveiro = 17
  AND horario < '2026-10-17 20:00';
```

| media_do_17 |
|---|
| 74.1 |

Essa média mistura Valdir com Beatriz. Com ela, os 75 kg daquela noite parecem normais, e a melhor evidência do caso desaparece.

### O peso confirma o caderno

O peso também mostra a troca de dono do 17, sem depender do que foi escrito à mão:

```sql
SELECT CASE WHEN horario < '2026-10-03' THEN 'antes de 03/10' ELSE 'desde 03/10' END AS periodo,
       MIN(peso_kg) AS menor, MAX(peso_kg) AS maior, COUNT(*) AS viagens
FROM elevador
WHERE chaveiro = 17
  AND horario < '2026-10-17 20:00'
GROUP BY periodo;
```

| periodo | menor | maior | viagens |
|---|---|---|---|
| antes de 03/10 | 87 | 92 | 22 |
| desde 03/10 | 60 | 65 | 24 |

São duas pessoas diferentes. Além disso, às 7h12, quem usa o chaveiro 17 pesa 61 kg, o peso normal de Beatriz.

Isso responde à regra da casa: o caderno diz de quem era o chaveiro, o portão diz que ele esteve no jardim, e a balança do elevador apoia as duas coisas sem depender dos nomes nem do relógio do jardim.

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
| 2026-10-18 00:35 | elevador | 0 para 5, 75 kg |
| 2026-10-18 06:20 | elevador | 5 para -1, 75 kg |
| 2026-10-18 06:22 | oficina | entrada |
| 2026-10-18 07:10 | oficina | saida |
| 2026-10-18 07:12 | elevador | -1 para 5, 61 kg |

Às 6h20, Beatriz desce ao subsolo com os mesmos 75 kg. Fica 48 minutos na oficina e volta com 61 kg. **O peso a mais ficou lá embaixo.**

Alguém o tirou da oficina depois?

```sql
SELECT horario, chaveiro, direcao
FROM acessos
WHERE leitor = 'oficina'
  AND horario > '2026-10-18 07:10';
```

| horario | chaveiro | direcao |
|---|---|---|
| 2026-10-18 08:48 | 8 | entrada |
| 2026-10-18 08:57 | 8 | saida |

Só Hugo (8) entrou, e subiu com o peso de sempre. Até as 10h, o Comendador provavelmente está na **oficina**. Hugo ainda contou que ela cheirava a tinta.

Quem parou na viagem de 0h35 procuraria no apartamento 504 e não acharia nada.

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

Das 48 impressões do período, 47 batem com quem estava no escritório. A do bilhete é a única exceção: usuário de Valdir, chaveiro de **Théo Lacerda**, de 13 anos.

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

Há mais um sinal: Théo desceu pelo elevador às 8h02 e subiu às 8h18, e o bilhete foi achado ali às 8h40. Ele disse que nem chegou perto do escritório, e o registro do chaveiro contradiz isso.

**Não é a mesma pessoa.** Quem levou o Comendador não pediu resgate, e quem pediu resgate não estava com ele. O chaveiro de Théo não passou pelo jardim no domingo, e o de Beatriz não passou pelo escritório.

## Pergunta 5: o que resta contra Valdir?

| Contra ele | Depois da investigação |
|---|---|
| Reclamou do anão em três assembleias | **Continua verdade**, mas não mostra que ele fez algo |
| O bilhete saiu com o usuário dele | Não há senha, e o chaveiro dele estava fora do prédio |
| O chaveiro 17 já foi dele | Estava com Beatriz desde 03/10 |
| Subiu à 1h36 com uns 20 kg a mais | É o peso da caixa de som, que ele mesmo citou |
| O 17 sai do jardim à 1h33, no relógio errado, 3 minutos antes de Valdir subir | A saída foi à 0h33 |

Nenhuma evidência liga Valdir ao sumiço. Três delas só existiam por causa de um relógio errado, uma data mal ordenada e um usuário sem senha.

## A linha do tempo

| Hora real | O que os dados mostram | Fonte |
|---|---|---|
| 0h10 | O Comendador está no jardim | Foto de Hugo |
| 0h24 | O chaveiro de Beatriz entra no jardim | Portão, corrigido |
| 0h33 | O chaveiro de Beatriz sai | Portão, corrigido |
| 0h35 | Sobe ao 5º andar com 14 kg a mais | Elevador |
| 0h41 | O pedestal está vazio | Foto de Olga |
| 6h20 | Desce ao subsolo com 14 kg a mais | Elevador |
| 6h22 a 7h10 | Fica na oficina | Leitor da oficina |
| 7h12 | Sobe com o peso de sempre | Elevador |
| 8h05 a 8h16 | O chaveiro de Théo está no escritório | Leitor do escritório |
| 8h11 | Uma folha é impressa no usuário de Valdir | Impressora |
| 8h40 | Zulmira acha o bilhete | Depoimento |

## Conclusão modelo

> **O que aconteceu:** entre 0h24 e 0h33, alguém com o chaveiro de Beatriz esteve no jardim e, em seguida, subiu ao 5º andar com um peso igual ao do Comendador. Às 6h20, esse peso desceu para a oficina e não voltou.
>
> **O portão:** o relógio do leitor do jardim adiantou uma hora à meia-noite de domingo. As passagens existem, mas aparecem entre 1h e 2h.
>
> **O bilhete:** foi provavelmente impresso por Théo, no usuário de Valdir. Nada o liga ao sumiço.
>
> **Valdir:** nenhuma evidência aponta para ele.
>
> **Confiança:** alta no horário e no chaveiro. Alta em que Beatriz levou o Comendador, porque caderno, portão e peso concordam. Média para alta em que ele está na oficina. Alta em que o bilhete não saiu das mãos de Valdir, e média para alta em que foi Théo.
>
> **O que os dados não mostram:** quem segurava cada chaveiro, o que havia na cabine do elevador, o texto de cada impressão, se alguém usou as escadas e, principalmente, **por que** Beatriz o levou. Peso igual não prova que o objeto é o mesmo.
>
> **O que eu diria na reunião:** nada, por enquanto. Antes, eu desceria à oficina e conversaria em particular com Beatriz e com os responsáveis por Théo.
>
> **O que mudar:** acertar o relógio do jardim, registrar a troca de chaveiros no sistema e pôr senha na impressora.

## Epílogo

Às 10h20, Eunice abriu a oficina. Sobre a bancada, secando, estava o Comendador Alcides: gorro vermelho recém-pintado, bochechas rosadas e, no pescoço, uma plaquinha com "30 anos".

A pista estava em `patrimonio`. Ele chegou ao jardim em 18 de outubro de 1996. Beatriz queria devolvê-lo novinho no dia do aniversário, e a surpresa seria na reunião das 11h.

Théo confessou antes da segunda pergunta. Tinha visto o pedestal vazio pela janela e achou que era uma oportunidade de negócio. Pediu desculpas a Valdir, que passou meia hora fingindo estar bravo.

E o relógio? O leitor do jardim é antigo e ainda seguia o **horário de verão**, que o Brasil deixou de adotar em 2019. Todo ano, no terceiro domingo de outubro, ele se adiantava uma hora, e ninguém tinha notado.

Às 18h, havia 30 brigadeiros na escada do térreo. Quem os deixou lá, ninguém sabe. Mas o elevador registrou uma viagem do 3º andar.

## O que levar deste caso

- **"Ninguém passou" pode significar "ninguém passou neste relógio".** Compare as fontes antes de aceitar um mistério impossível.
- **Pergunte de quem era, e não só de quem é.** Donos, preços e cargos mudam. Use o que valia na data do fato.
- **Médias podem esconder misturas.** Confira se o grupo contém uma coisa só.
- **Erros diferentes podem apontar para o mesmo inocente.** Duas consultas erradas que concordam não são duas evidências.
- **Um caso pode ter mais de um autor.** Não force todos os fatos em uma única história.
- **Os dados mostram o que aconteceu, e raramente o motivo.** O "sequestro" era um presente.

Parabéns: você concluiu os cinco casos de SQL. A próxima parada é o Python.
