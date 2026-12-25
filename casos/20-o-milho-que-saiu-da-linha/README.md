# Caso 20: O milho que saiu da linha

**Nível:** difícil · **Ferramentas:** SQL, Python e Power BI ou Tableau

**Você vai praticar:** tudo o que aprendeu até aqui, com os dados e fora deles

**Antes deste caso:** resolva os Casos 16 a 19. Esta é a prova final das três ferramentas juntas: não há comandos novos, dicas nem lista de missões. Se quiser se aquecer, comece pela [preparação](aula.ipynb).

> **O que é real e o que não é:** a história é fictícia. A cooperativa, as pessoas e os campos foram inventados. Mas a **cidade existe**, e as datas são de verdade. Você pode, e deve, pesquisar sobre elas.

## A história

Segunda-feira, 17 de junho de 2024. Em Kearney, no estado de Nebraska, nos Estados Unidos, uma pequena cooperativa plantou milho para os vizinhos entre abril e maio. Agora as plantas estão altas o bastante para se ver do alto, e o drone trouxe más notícias: dos 72 campos, **16 têm fileiras tortas**.

Os donos pedem **9.060 dólares** de desconto. A gerente, **Ruth Hadley**, já sabe de quem cobrar. Ela pegou a hora em que cada campo ficou pronto, viu na escala quem trabalhava naquele turno, e o nome de **Cody Barnes**, o operador mais novo, apareceu em **10 dos 16** campos. Ele diz que plantou com cuidado. Mas, sobre um dos campos, não quer falar.

A reunião com os donos é na quinta-feira. Ruth é dura, mas é justa: entregou a você todos os registros e prometeu mudar de ideia, se alguém lhe der motivo.

**Sua tarefa:** descobrir o que entortou cada campo e quem deve pagar a conta.

## Como começar

**No navegador, sem instalar nada:** abra a [preparação no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/20-o-milho-que-saiu-da-linha/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib ipykernel` (se o Windows não achar o comando, use `py -m pip install pandas matplotlib ipykernel`) e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar. Reserve de nove a doze horas, em dois ou três dias.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. O `medicao-reserva.csv` é um plano B. Só abra se você **já descobriu** que medição procura e o site oficial não funcionou.

## Os dados

O banco [caso20.db](caso20.db) cobre o plantio, de 22 de abril a 18 de maio de 2024, e o voo do drone, em junho.

| Tabela | O que contém |
|---|---|
| `campos` | 72 linhas: `campo` (o código), `dono`, `acres` (o tamanho) e `desconto_pedido`, em dólares, vazio quando ninguém reclamou |
| `faixas` | 878 linhas, enviadas pelos tratores: `trator`, `campo`, `faixa`, `comeco_utc`, `fim_utc` e `piloto` (`automático`, ou `manual` se o operador pegou o volante em algum trecho) |
| `medicoes` | 7.776 linhas, do drone: `campo`, `faixa`, `ponto_m` (a distância desde o começo da fileira, em metros) e `desvio_cm` |
| `escala` | 72 linhas, escritas à mão, na hora local: `dia`, `turno`, `trator` e `operador` |
| `oficina` | 3 linhas: `dia`, `trator` e `servico` |
| `tempo` | 27 linhas: `dia`, `chuva_mm` e `vento_kmh` |
| `depoimentos` | 8 linhas: `pessoa`, `papel` e `depoimento` |

Como funciona o plantio:

- **Um campo** é um quadrado de uns 400 metros de lado. Ele é dividido em 12 **faixas**, plantadas uma depois da outra. Cada faixa leva uns 25 minutos, porque o trator vai e volta várias vezes dentro dela. O drone mediu uma fileira por faixa. Um único operador planta o campo inteiro, com o mesmo trator, dentro do turno.
- **Os turnos** são `manhã`, das 7h às 13h, `tarde`, das 13h às 19h, e `noite`, das 19h à 1h. A noite leva a data em que **começa**.
- **Os tratores 1, 2 e 3** têm piloto automático. O GPS calcula a posição com sinais de satélites, recebidos por uma antena em cima da cabine, e o trator segue a linha planejada quase sem ninguém tocar no volante. O operador acompanha por uma tela.
- **O trator 4** é antigo, não tem GPS e anda sempre no volante.
- **Os tratores** gravam a hora em UTC, a hora universal. Às vezes, enviam a mesma linha de novo.
- **O desvio** é a distância entre onde a fileira nasceu e onde deveria estar. Ele é **positivo** quando a fileira saiu à direita do trator, no sentido em que ele andava, e **negativo** quando saiu à esquerda.
- **O normal** é errar até uns 3 centímetros no piloto automático e um pouco mais no volante.

O contrato com os donos diz:

- **Campo torto** é aquele em que o desvio médio, **sem contar o sinal**, passa de 10 centímetros. O dono dele pode pedir desconto.
- **Falha de máquina depois de um serviço:** paga a oficina, que dá garantia de 90 dias.
- **Erro de operação:** sai do bônus do operador.
- **O que a equipe não tinha como evitar:** paga o fundo de emergência da cooperativa.
- **Duas causas no mesmo campo:** metade para cada uma, mesmo que uma só já bastasse para entortar.
- **Mudança de plano decidida pelo operador:** não é erro, se ele avisar a gerência no mesmo dia. Sem o aviso, a gerência decide quem paga. Nesse caso, ponha o valor como "a decidir" e diga o que você recomenda.

## O que Ruth precisa saber

Responda na ordem que quiser:

1. O que entortou os campos? Mostre como você sabe, campo por campo.
2. A conta de Ruth está certa? Quantos campos tortos Cody plantou, e o que esse número prova?
3. O que aconteceu **fora** da cooperativa? Traga duas fontes e uma medição oficial. O que essa medição mostra, e o que ela não mostra?
4. O que houve no campo de que Cody não quer falar?
5. Quem paga cada dólar dos 9.060? O que vai para a parede na quinta-feira, e o que deve ser conversado antes, em particular?

**A regra da casa:** nenhum nome vai para a reunião com base em uma única fonte. Para cada pessoa, máquina ou acontecimento que você apontar, traga pelo menos duas evidências independentes, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Duas contas sobre os mesmos registros valem como uma só.

## O seu painel

Além da conclusão, faça no Power BI ou no Tableau **um painel de uma página** para a reunião. Os donos dos campos vão vê-lo na parede do galpão:

- alguém deve entender a mensagem principal em **um minuto**;
- use no máximo três gráficos;
- o título deve dizer o que você descobriu, e não só o assunto;
- as partes da conta devem somar 9.060 dólares;
- cite a fonte externa.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
As causas, e quantos campos em cada uma:
Como eu separei uma causa da outra:
A conta de Ruth, e o que havia de errado nela:
O que aconteceu fora da cooperativa, com as fontes:
O que a medição oficial mostra, e o que ela não mostra:
O campo de que Cody não quis falar, com que evidências independentes:
Uma explicação que testei e descartei:
Quem paga quanto, somando 9.060 dólares:
O que corrigi nos dados, e como sei que a correção está certa:
Minha confiança (baixa, média ou alta) em cada resposta, e por quê:
O que os dados não mostram:
O que a cooperativa deve mudar, e o que eu deixaria fora da parede:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Os personagens, a cooperativa e os campos são fictícios. Kearney é uma cidade real, e nada aqui descreve moradores ou empresas de lá.
