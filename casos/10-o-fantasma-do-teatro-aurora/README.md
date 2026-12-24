# Caso 10: O fantasma do Teatro Aurora

**Nível:** difícil · **Ferramenta:** Python (pandas e matplotlib)

**Você vai praticar:** tudo o que aprendeu até aqui

**Antes deste caso:** resolva os Casos 06 a 09. Esta é a prova final de Python: não há comandos novos, dicas nem lista de missões. Se quiser se aquecer, comece pela [preparação](aula.ipynb).

## A história

Segunda-feira, 23 de novembro de 2026. O Teatro Aurora tem 102 anos, 180 lugares e um fantasma.

Desde outubro, o piano do palco toca sozinho de madrugada. O computador marca **6 graus negativos** no palco, em plena primavera. E dezenas de visitantes juram ter visto uma mulher de branco atrás da cortina. O teatro ia fechar por falta de público. Agora, as visitas noturnas têm fila na praça.

Otília Campos, presidente do conselho, não acredita em fantasmas. Acredita em Benício Rocha, porteiro da noite há 40 anos, que sempre disse que faria qualquer coisa para o teatro não fechar. Ela fez a conta: das 24 noites em que o piano tocou, ele estava de plantão em **18**. Quando lhe perguntaram o que sabia, Benício respondeu que algumas coisas não lhe cabia contar.

Na sexta-feira, o conselho vota a demissão dele. Otília é dura, mas é justa. Entregou a você todos os registros do teatro e pediu que alguém os lesse antes da votação.

**Sua tarefa:** descobrir quem, ou o quê, é o fantasma do Teatro Aurora.

## Como começar

**No navegador, sem instalar nada:** abra a [preparação no Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/casos/10-o-fantasma-do-teatro-aurora/aula.ipynb). Para guardar o seu trabalho, use **Arquivo > Salvar uma cópia no Drive**.

**No seu computador:** baixe a pasta do caso, instale as bibliotecas com `pip install pandas matplotlib` e abra o [aula.ipynb](aula.ipynb) no VS Code ou no JupyterLab.

A primeira célula prepara os arquivos. Se ela mostrar `Tudo pronto!`, pode começar.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final.

## Os dados

Os registros vão de 1º de setembro a 22 de novembro de 2026.

| Arquivo | O que contém |
|---|---|
| [som_setembro.csv](som_setembro.csv), [som_outubro.csv](som_outubro.csv), [som_novembro.csv](som_novembro.csv) | O que o microfone do palco captou: começo, duração ou fim, tipo de som e volume. O aparelho mudou de versão a cada mês |
| [clima.csv](clima.csv) | Temperatura (°C) e umidade (%) na plateia e no palco, de hora em hora, como o programa mostra |
| [portas.csv](portas.csv) | Cada vez que uma porta se abriu: `rua`, `palco` ou `ateliê` |
| [chaves.csv](chaves.csv) | O caderno de chaves, como foi escrito à mão |
| [plantoes.csv](plantoes.csv) | Quem ficou na portaria em cada noite |
| [relatos.csv](relatos.csv) | O que o público contou ao teatro: quando enviou, sobre qual noite e o texto |
| [bilheteria.csv](bilheteria.csv) | Ingressos vendidos por dia e por tipo de sessão |
| [manutencao.csv](manutencao.csv) | Os serviços feitos no prédio |
| [compras.csv](compras.csv) | O que o teatro comprou |
| [depoimentos.csv](depoimentos.csv) | O que as pessoas contaram |

Como funciona o teatro:

- **Um plantão** vai das 22h às 6h e leva a data em que **começa**. O que acontece às 2h do dia 11 é do plantão do dia 10. Os relatos usam a mesma regra.
- **O porteiro** fica na entrada, junto à rua.
- **Ao palco** só se chega pela porta `palco`, no corredor, ou pela porta `ateliê`, que dá para a escada interna da costura. O sensor registra que a porta se abriu, mas não diz quem passou.
- **As visitas noturnas** são às sextas e aos sábados, das 22h às 23h. O público fica na plateia.
- **O microfone** ouve o palco, mas não sabe de onde vem o som. A música de um ensaio e a de um fantasma são gravadas do mesmo jeito.
- **Os aparelhos** às vezes perdem a conexão e enviam a mesma linha de novo.

## O que Otília precisa saber

Responda na ordem que quiser:

1. Por que o piano toca sozinho? A mesma explicação serve para **todas** as noites?
2. De onde vem o frio do palco? Qual era a temperatura de verdade?
3. Quem é o vulto? Em quais relatos dá para confiar?
4. O que há contra Benício, e o que resta depois da sua investigação?
5. O que deve ser dito ao conselho na sexta-feira, e o que **não** precisa ser dito?

**A regra da casa:** nenhum nome vai para a reunião com base em uma única fonte. Para cada pessoa que você apontar, traga pelo menos duas evidências independentes, ou seja, em que um erro na primeira não causaria o mesmo erro na segunda. Duas contas sobre os mesmos registros valem como uma só. A regra vale para a pessoa, e não para cada noite, mas diga que noites cada evidência cobre: a sua confiança pode mudar de uma para outra.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Por que o piano toca, e como eu testei essa explicação:
As noites que essa explicação não cobre:
De onde vem o frio, e a temperatura real:
Quem é o vulto, com que evidências independentes:
Em quais relatos eu confio, e por quê:
O que eu diria sobre Benício, com números:
O que corrigi nos dados, e como sei que a correção está certa:
Minha confiança (baixa, média ou alta) em cada resposta, e por quê:
O que os dados não mostram:
O que o teatro deve fazer, e o que eu deixaria fora da reunião:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Os personagens, o teatro e os dados são fictícios.
