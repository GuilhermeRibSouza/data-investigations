"""Generates the files for Case 06.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_data.py
You only need Python, nothing else to install. The result is always the same.
"""

import csv
from collections import Counter
from itertools import product
from pathlib import Path

FOLDER = Path(__file__).parent

# Who each person drew.
DRAW = {
    "Amália": "Jonas",
    "Benício": "Célia",
    "Caetano": "Heitor",
    "Célia": "Amália",
    "Davi": "Graça",
    "Dorinha": "Nilo",
    "Elza": "Davi",
    "Feliciano": "Teca",
    "Graça": "Caetano",
    "Heitor": "Dorinha",
    "Iara": "Benício",
    "Jonas": "Sílvio",
    "Lúcia": "Elza",
    "Nilo": "Lúcia",
    "Sílvio": "Iara",
    "Teca": "Feliciano",
}

# (recipient, description, wrapping), in the order they arrived at the table.
GIFTS = [
    ("Jonas", "Mug with musical notes", "plain blue"),
    ("Graça", "Potted African violets", "brown paper"),
    ("Dorinha", "Knitted blanket", "red with a bow"),
    ("Benício", "Domino set", "plain yellow"),
    ("Nilo", "Thermos", "green stripes"),
    ("Heitor", "Cookbook", "blue with stars"),
    ("Lúcia", "Box of chocolates", "gold"),
    ("Teca", "Watercolor set", "white with polka dots"),
    ("Amália", "2027 planner", "plain red"),
    ("Iara", "Pair of earrings", "silver"),
    ("Dorinha", "Music box", "blue with stars"),
    ("Célia", "Umbrella", "brown paper"),
    ("Sílvio", "Leather wallet", "plain black"),
    ("Davi", "Headlamp", "plain yellow"),
    ("Elza", "Beach hat", "white with polka dots"),
    ("Feliciano", "Spice kit", "gold"),
]

SYSTEM = None

# (date, time, author, text). The author SYSTEM marks a notice from the app.
CHAT = [
    ("12/05", "10:00", SYSTEM, 'Amália created the group "Choir Secret Santa"'),
    ("12/05", "10:01", SYSTEM, "Amália added the other 15 participants"),
    ("12/05", "10:04", "Amália", "Good morning, choir! The draw is done, and everyone has already "
     "received a name in private. The party is on the 19th, at 19:00, at our hall."),
    ("12/05", "10:06", "Amália", "Want to swap names? Here is how:\n"
     '1. If you want to swap, write "SWAP with" and the person\'s name.\n'
     '2. The swap only counts when the other person replies "AGREED with" and your name.\n'
     '3. If you change your mind, write "CANCEL with" and the name.\n'
     "Tell each other in private which name you had. Here in the group, it's a secret!"),
    ("12/05", "10:09", "Feliciano", "What if I draw myself?"),
    ("12/05", "10:10", "Amália", "The website doesn't allow it, Feliciano."),
    ("12/05", "10:11", "Feliciano", "Pity. I know exactly what I like."),
    ("12/05", "15:32", "Jonas", "SWAP with Lúcia"),
    ("12/05", "15:47", "Lúcia", "AGREED with Jonas"),
    ("12/06", "08:20", SYSTEM, "Davi left the group"),
    ("12/06", "08:41", SYSTEM, "Amália added Davi"),
    ("12/06", "08:42", "Davi", "Sorry, my grandson pressed the button."),
    ("12/06", "11:15", "Heitor", "SWAP with Sílvio"),
    ("12/06", "11:15", "Heitor", "I drew the same person for the third year in a row!"),
    ("12/06", "12:03", "Sílvio", "AGREED with Heitor"),
    ("12/07", "09:30", "Teca", "SWAP with Graça"),
    ("12/07", "13:12", "Graça", "Let me think about it over lunch."),
    ("12/07", "14:05", "Graça", "I had lunch and I thought about it.\nAGREED with Teca"),
    ("12/07", "18:22", "Benício", "SWAP with Teca"),
    ("12/07", "21:40", "Benício", "Teca, never mind my request. I've come up with a gift idea."),
    ("12/08", "10:18", "Sílvio", "SWAP with Teca"),
    ("12/08", "10:55", "Teca", "AGREED with Sílvio"),
    ("12/08", "19:02", "Célia", "Is Thursday's rehearsal still on?"),
    ("12/08", "19:10", "Amália", "It is! At 20:00, rain or shine."),
    ("12/10", "08:05", "Teca", "My phone is out of space, and this group never stops. I'm leaving "
     "and I'll be back on Sunday. I already know what I'm giving!"),
    ("12/10", "08:06", SYSTEM, "Teca left the group"),
    ("12/10", "22:15", "Iara", "Lovely rehearsal today. If only the tenor had come in on time."),
    ("12/10", "22:17", "Heitor", "The tenor apologizes."),
    ("12/11", "21:14", "Sílvio", "CANCEL with Teca\n"
     "I found the perfect gift for the person I had before this swap."),
    ("12/11", "21:16", "Iara", "Serious question: does the party pavê have raisins?"),
    ("12/11", "21:17", "Feliciano", "It does."),
    ("12/11", "21:17", "Lúcia", "It does not!"),
    ("12/11", "21:25", "Jonas", "If there are raisins, I'll sing out of tune on purpose."),
    ("12/12", "09:00", "Amália", "The vote is closed. One pavê with raisins and one without."),
    ("12/13", "18:02", SYSTEM, "Amália added Teca"),
    ("12/13", "18:05", "Teca", "I'm back! Did I miss anything?"),
    ("12/13", "18:07", "Feliciano", "Only the pavê war."),
    ("12/14", "12:30", "Elza", "SWAP with Iara"),
    ("12/14", "12:48", "Iara", "AGREED with Elza"),
    ("12/15", "20:10", "Teca", "I've finished my gift! Knitting is hard work, but it keeps you warm."),
    ("12/15", "20:31", "Nilo", "Mine is something to eat. I just hope it makes it to Saturday."),
    ("12/16", "07:50", "Sílvio", "Mine plays a waltz when you open the lid."),
    ("12/16", "08:15", "Davi", "Mine needs water twice a week."),
    ("12/18", "17:00", "Amália", "It's tomorrow! Leave your gifts on the table by the entrance. "
     "I'll write down everything that arrives and who it is for."),
    ("12/19", "20:25", "Feliciano", "The gifts have barely been handed out, and Nilo has already "
     "left with a green striped package under his arm. Does anyone know what it is?"),
    ("12/19", "20:52", "Caetano", "Everyone, I think I was forgotten. There is nothing with my name."),
    ("12/19", "20:54", "Dorinha", "How strange! I got two."),
    ("12/19", "20:58", "Heitor", "What about Nilo's package?"),
    ("12/20", "08:12", "Nilo", "I woke up to find out I'm a thief. That package was mine! "
     "I left early because I get up at 5."),
    ("12/20", "08:30", "Sílvio", "I bought for the right person."),
    ("12/20", "08:33", "Teca", "So did I!"),
    ("12/20", "08:40", "Amália", "No more accusations. I'm going to ask someone who understands "
     "data for help."),
]


def group_messages():
    """Returns only the messages written by people, in order."""
    return [(author, text) for _, _, author, text in CHAT if author is not SYSTEM]


def apply_swaps(word="AGREED", first_line_only=False, order=1):
    """Applies the swaps to the draw. The arguments imitate an investigator's mistakes."""
    state = dict(DRAW)
    swaps = []
    for author, text in group_messages():
        lines = text.split("\n")
        for line in lines[:1] if first_line_only else lines:
            if line.startswith(word + " with "):
                swaps.append((author, line.removeprefix(word + " with ")))
    for a, b in swaps[::order]:
        state[a], state[b] = state[b], state[a]
    return state


def verify():
    """Makes sure that the case has a single solution and that the traps work."""
    names = set(DRAW)
    party = Counter(recipient for recipient, _, _ in GIFTS)
    assert len(names) == len(GIFTS) == 16
    assert set(DRAW.values()) == names
    assert all(person != drew for person, drew in DRAW.items())
    assert party["Dorinha"] == 2 and names - set(party) == {"Caetano"}

    swapped = apply_swaps()
    assert set(swapped.values()) == names
    assert all(person != drew for person, drew in swapped.items())
    assert swapped["Sílvio"] == "Caetano" and swapped["Teca"] == "Dorinha"

    # Only one of the four scenarios for the cancellation reproduces the party.
    matches = []
    for undone_by in [(), ("Sílvio",), ("Teca",), ("Sílvio", "Teca")]:
        scenario = dict(swapped)
        for person in undone_by:
            scenario[person] = {"Sílvio": "Dorinha", "Teca": "Caetano"}[person]
        if Counter(scenario.values()) == party:
            matches.append(undone_by)
    assert matches == [("Sílvio",)]

    # If anyone could have ignored any swap, two versions would remain:
    # Teca with Sílvio or Teca with Heitor. The music box rules out the second.
    names_held = {person: [drew] for person, drew in DRAW.items()}
    state = dict(DRAW)
    for author, text in group_messages():
        for line in text.split("\n"):
            if line.startswith("AGREED with "):
                other = line.removeprefix("AGREED with ")
                state[author], state[other] = state[other], state[author]
                names_held[author].append(state[author])
                names_held[other].append(state[other])
    versions = set()
    for choices in product(*names_held.values()):
        if Counter(choices) == party:
            purchases = dict(zip(names_held, choices))
            versions.add((tuple(sorted(p for p in purchases if purchases[p] == "Dorinha")),
                          purchases["Sílvio"]))
    assert versions == {(("Sílvio", "Teca"), "Dorinha"), (("Heitor", "Teca"), "Iara")}
    assert [g[0] for g in GIFTS if "Music" in g[1]] == ["Dorinha"]
    assert [g[0] for g in GIFTS if "Knitted" in g[1]] == ["Dorinha"]

    # Each common mistake leads to a result that doesn't match the party.
    for mistake in [{"word": "SWAP"}, {"first_line_only": True}, {"order": -1}]:
        wrong = apply_swaps(**mistake)
        wrong["Sílvio"] = "Dorinha"
        assert Counter(wrong.values()) != party, mistake

    # Teca was away when Sílvio cancelled; Davi was already back.
    texts = [text for *_, text in CHAT]
    cancelled = next(i for i, t in enumerate(texts) if t.startswith("CANCEL with Teca"))
    assert texts.index("Teca left the group") < cancelled < texts.index("Amália added Teca")
    assert texts.index("Amália added Davi") < cancelled

    # The dates are in order, and the text doesn't confuse whoever splits the parts.
    moments = [(day, time) for day, time, *_ in CHAT]
    assert moments == sorted(moments)
    assert all(": " not in text for _, _, author, text in CHAT if author is SYSTEM)
    assert [g[0] for g in GIFTS if g[2] == "green stripes"] == ["Nilo"]


def write_csv(name, header, rows):
    with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    verify()
    write_csv("draw.csv", ["person", "drew"], DRAW.items())
    write_csv("gifts.csv", ["number", "recipient", "description", "wrapping"],
              [(i, *gift) for i, gift in enumerate(GIFTS, 1)])
    with open(FOLDER / "chat.txt", "w", encoding="utf-8", newline="\n") as file:
        for day, time, author, text in CHAT:
            start = f"{day}/2026 {time} - "
            file.write(start + (text if author is SYSTEM else f"{author}: {text}") + "\n")
    print("Files created: draw.csv, gifts.csv and chat.txt")


if __name__ == "__main__":
    main()
