# Solution to Case 06

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The code below is one possible path. If yours reaches the same answers, it is also right. Run it in order, because each mission uses what came before.

## Mission 1: read the chat

```python
with open("chat.txt", encoding="utf-8") as file:
    lines = file.read().splitlines()

print(len(lines))
```

```text
58
```

To read everything:

```python
for line in lines:
    print(line)
```

The fact: Nilo had left by 20:25 with a green striped package. The accusation: that the package was Caetano's. Nobody said they had seen that.

## Mission 2: count what arrived

```python
import csv

with open("draw.csv", encoding="utf-8") as file:
    draw = list(csv.DictReader(file))

with open("gifts.csv", encoding="utf-8") as file:
    gifts = list(csv.DictReader(file))

print(len(draw), len(gifts))
```

```text
16 16
```

There are 16 participants and 16 gifts. This **suggests** that nobody forgot to buy one and that the problem is where one of the gifts went. On its own, the count doesn't prove it: someone could have brought two, and someone else none. It also doesn't show who each gift was for. That comes in the next mission.

## Mission 3: who got how many?

```python
received = {}
for row in draw:
    received[row["person"]] = 0

for gift in gifts:
    received[gift["recipient"]] += 1

for person, total in received.items():
    if total != 1:
        print(person, total)
```

```text
Caetano 0
Dorinha 2
```

**The trap:** anyone who counts only from `gifts` never sees Caetano, because his name doesn't appear there.

And Nilo's package?

```python
for gift in gifts:
    if gift["wrapping"] == "green stripes":
        print(gift["recipient"], "-", gift["description"])
```

```text
Nilo - Thermos
```

Only one wrapping matches Feliciano's description, and the gift was **for Nilo himself**. The list confirms what he said the next day.

The list also shows that **no gift arrived with Caetano's name on it**. Nilo couldn't have taken from the table a gift that was never there, unless Amália failed to write it down.

## Mission 4: was the draw right?

```python
participants = set()
drawn = []
for row in draw:
    participants.add(row["person"])
    drawn.append(row["drew"])
    if row["person"] == row["drew"]:
        print("Drew themselves:", row["person"])

print(participants == set(drawn))
print(len(drawn) == len(set(drawn)))
```

```text
True
True
```

Everyone was drawn, nobody was drawn twice and nobody drew themselves. **The draw was right.** The problem came later. `add` does for a set what `append` does for a list.

## Mission 5: organize the chat

```python
messages = []
for line in lines:
    if line[16:19] == " - ":
        when, rest = line.split(" - ", 1)
        if ": " in rest:
            author, text = rest.split(": ", 1)
        else:
            author, text = "system", rest
        messages.append({"when": when, "author": author, "text": text})
    else:
        messages[-1]["text"] += "\n" + line

print(len(messages))
```

```text
52
```

The file's 58 lines make up 52 messages. The other six lines are continuations.

## Mission 6: replay the swaps

```python
drew = {}
for row in draw:
    drew[row["person"]] = row["drew"]

def swap(state, a, b):
    state[a], state[b] = state[b], state[a]

state = drew.copy()
for message in messages:
    for part in message["text"].split("\n"):
        if part.startswith("AGREED with "):
            a = message["author"]
            b = part.split(" with ", 1)[1]
            swap(state, a, b)
            print(f"{message['when']}  {a} now has {state[a]}, and {b} has {state[b]}")
```

```text
12/05/2026 15:47  Lúcia now has Sílvio, and Jonas has Elza
12/06/2026 12:03  Sílvio now has Dorinha, and Heitor has Iara
12/07/2026 14:05  Graça now has Feliciano, and Teca has Caetano
12/08/2026 10:55  Teca now has Dorinha, and Sílvio has Caetano
12/14/2026 12:48  Iara now has Davi, and Elza has Benício
```

According to the swaps, who should have bought for the two of them?

```python
for person, target in state.items():
    if target in ["Dorinha", "Caetano"]:
        print(person, "->", target)

print(set(state.values()) == participants)
```

```text
Sílvio -> Caetano
Teca -> Dorinha
True
```

**Teca** would buy for Dorinha, and **Sílvio** for Caetano. Each person would still get one gift: a swap never leaves anyone out, as long as **both sides** agree about it.

**The traps:**

| Mistake | What happens |
|---|---|
| Looking only at the original draw | Heitor and Graça seem responsible, but both had already passed the name on |
| Applying the `SWAP` messages | Benício's request to Teca gets in, although it was never accepted |
| Looking only at the first line of each message | The swap between Graça and Teca disappears, because the `AGREED` is on the second line |
| Applying the swaps out of order | Several people end up with the wrong name |

## Mission 7: the story of a cancellation

```python
for position, message in enumerate(messages):
    text = message["text"]
    if "CANCEL with " in text:
        print(position, message["when"], message["author"], "-", text)
    if message["author"] == "system":
        print(position, message["when"], text)
```

```text
0 12/05/2026 10:00 Amália created the group "Choir Secret Santa"
1 12/05/2026 10:01 Amália added the other 15 participants
9 12/06/2026 08:20 Davi left the group
10 12/06/2026 08:41 Amália added Davi
25 12/10/2026 08:06 Teca left the group
28 12/11/2026 21:14 Sílvio - CANCEL with Teca
I found the perfect gift for the person I had before this swap.
34 12/13/2026 18:02 Amália added Teca
```

Sílvio cancelled the swap with Teca on Friday, December 11, at 21:14. Teca had left the group on the 10th and only came back on the 13th. **She didn't get the message.** Davi also left, but he was back five days before the cancellation.

When she came back, Teca asked whether she had missed anything:

```python
for message in messages[35:37]:
    print(message["author"], "-", message["text"])
```

```text
Teca - I'm back! Did I miss anything?
Feliciano - Only the pavê war.
```

Nobody mentioned the cancellation.

## Mission 8: test your explanation

Before their swap, Sílvio had Dorinha and Teca had Caetano. Anyone who considers the swap undone goes back to buying for the person they had before.

```python
def count(simulation):
    total = {}
    for person in simulation:
        total[person] = 0
    for target in simulation.values():
        total[target] += 1
    return total

for silvio in ["Caetano", "Dorinha"]:
    for teca in ["Dorinha", "Caetano"]:
        simulation = state.copy()
        simulation["Sílvio"] = silvio
        simulation["Teca"] = teca
        result = count(simulation)
        print(f"Sílvio buys for {silvio}, and Teca for {teca}:",
              "Dorinha", result["Dorinha"], "| Caetano", result["Caetano"],
              "| same as the party?", result == received)
```

```text
Sílvio buys for Caetano, and Teca for Dorinha: Dorinha 1 | Caetano 1 | same as the party? False
Sílvio buys for Caetano, and Teca for Caetano: Dorinha 0 | Caetano 2 | same as the party? False
Sílvio buys for Dorinha, and Teca for Dorinha: Dorinha 2 | Caetano 0 | same as the party? True
Sílvio buys for Dorinha, and Teca for Caetano: Dorinha 1 | Caetano 1 | same as the party? False
```

| Sílvio thought the swap... | Teca thought the swap... | Result |
|---|---|---|
| still stood | still stood | one gift for each person |
| still stood | was undone | two for Caetano, none for Dorinha |
| was undone | still stood | **two for Dorinha, none for Caetano** |
| was undone | was undone | one gift for each person |

Of the four scenarios, only one reproduces the party: **Sílvio went back on the swap, and Teca didn't know.** It is the same scenario that Mission 7 pointed to, reached by another path.

### Extra challenge: what if another swap also failed?

The simulation assumes that all the other swaps were followed. Without that assumption, another version also reproduces the party: **Heitor and Sílvio ignored the swap between them.**

```python
simulation = state.copy()
simulation["Heitor"] = "Dorinha"
simulation["Sílvio"] = "Iara"
print(count(simulation) == received)
```

```text
True
```

In this version, Dorinha's gifts would have come from Heitor and Teca, and Sílvio would have bought for Iara. If other pairs had also both ignored their own swap, the count wouldn't change, but the people who gave Dorinha's gifts would still be either Teca and Sílvio or Teca and Heitor. The counts can't separate the two stories. That is why the second piece of evidence is **essential**.

### The second piece of evidence

The list doesn't say who gave each gift, but four people talked about theirs in the group:

| Who | What they said | Matching gift | Who it was for |
|---|---|---|---|
| Teca | "Knitting is hard work, but it keeps you warm" | Knitted blanket | **Dorinha** |
| Sílvio | "Mine plays a waltz when you open the lid" | Music box | **Dorinha** |
| Nilo | "Mine is something to eat" | Box of chocolates | Lúcia |
| Davi | "Mine needs water twice a week" | Potted African violets | Graça |

**The music box rules out the Heitor version.** The gift that plays a waltz is Sílvio's, and it went to Dorinha. Iara got a pair of earrings.

Dorinha's two gifts match Teca and Sílvio. Nilo's and Davi's clues work as a test: neither of them swapped with anyone, and their gifts did go to the people they had drawn. This shows that the clues in the group are reliable.

Nilo's gift could also be the Spice kit, which went to Feliciano. But "something to eat" fits the chocolates better, and the draw says he had Lúcia.

## Model conclusion

> **What probably happened:** on December 8, Sílvio passed Dorinha to Teca and took Caetano. On the 11th, he changed his mind and said so in the group, but Teca was away. Sílvio and Teca both bought for Dorinha, and nobody bought for Caetano.
>
> **Evidence:** the accepted swaps, Teca's departure before the cancellation, the simulation and the clues both of them gave about their own gifts. The simulation alone would still allow the second gift to be Heitor's; the music box shows that it was Sílvio's.
>
> **About Nilo:** he didn't take anything from anyone. No gift on the list was for Caetano, and the green striped package was his own.
>
> **Other possible explanations:** someone may have switched the labels, or Amália may have written down a wrong name. Teca's and Sílvio's clues make that less likely.
>
> **What the data does not show:** private conversations, who put each gift on the table and whether anyone told Teca about the cancellation.
>
> **Confidence:** high that both of them bought for Dorinha and that Nilo is not to blame. Medium to high on the reason, because nobody confirmed that Teca didn't know.
>
> **What to change:** a cancellation should also count only after the other person replies.

## Epilogue

At Monday's meeting, Amália read the chat out loud. Sílvio and Teca looked at each other, put two and two together and blushed at the same time.

They had both told the truth: each of them really had bought for the person they thought was the right one.

Caetano left the meeting with a gift from Sílvio, another from Teca and Nilo's thermos, which Nilo insisted on lending him "for the 5 a.m. coffee". Caetano thanked him and said that, at 5 a.m., he would rather be asleep.

The pavê without raisins was the first to go. Feliciano took the other one home.

## What to take from this case

- **Count before you accuse.** The list already showed that no gift had arrived for Caetano.
- **What is missing doesn't show up on its own.** Start the count with the list of who should be there.
- **Order matters.** When one event depends on the previous one, replay them in sequence.
- **Sent is not the same as received.** A message only works when it reaches the person who needs it.
- **Simulate your explanation.** If it doesn't reproduce what happened, something is missing. If another one does too, look for evidence that separates the two.
- **Two people can both tell the truth and still disagree.** Each one tells what they knew.
