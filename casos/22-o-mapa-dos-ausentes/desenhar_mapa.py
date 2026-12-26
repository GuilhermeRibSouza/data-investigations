"""Desenha o mapa-fundo.png do Caso 22 a partir de base_mapa.json.

Uso: py desenhar_mapa.py        (precisa de matplotlib)

As ruas, trilhas e águas vêm do OpenStreetMap:
© OpenStreetMap contributors, licença ODbL 1.0, https://www.openstreetmap.org/copyright
A imagem não tem margem nenhuma: as bordas são exatamente o "quadro" do arquivo.
"""

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.path import Path as Contorno

PASTA = Path(__file__).parent
LARGURA = 1600                      # pixels

NOMES = [                           # texto, latitude, longitude, inclinação, tamanho
    ("Rio Tennessee", 35.0405, -85.3452, 84, 9),
    ("Lookout Mountain", 35.0005, -85.3575, 62, 10),
    ("Centro", 35.0465, -85.3058, 0, 9),
    ("St. Elmo", 35.0022, -85.3262, 0, 9),
    ("Lookout Valley", 35.0135, -85.3745, 0, 9),
    ("Northshore", 35.0665, -85.3035, 0, 9),
    ("Highland Park", 35.0338, -85.2822, 0, 9),
    ("Alton Park", 34.9990, -85.3085, 0, 9),
    ("Brainerd", 35.0165, -85.2445, 0, 9),
    ("I-24", 35.0302, -85.3560, 0, 8),
]
TRACO = {"rodovia": ("#d9a78f", 3.0), "acesso": ("#d9a78f", 1.2), "avenida": ("#c9c4b8", 1.9),
         "rua larga": ("#d3cfc5", 1.3), "rua": ("#dedbd3", 0.8)}


def vira(linha):
    return [(lon, lat) for lat, lon in linha]


def main():
    base = json.loads((PASTA / "base_mapa.json").read_text(encoding="utf-8"))
    la0, la1, lo0, lo1 = base["quadro"]
    meio = math.radians((la0 + la1) / 2)
    altura = round(LARGURA * (la1 - la0) * 110.95 / ((lo1 - lo0) * 111.32 * math.cos(meio)))

    fig = plt.figure(figsize=(LARGURA / 100, altura / 100), dpi=100, facecolor="#f7f5f0")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()

    aguas = []
    for corpo in base["agua"]:
        pontos, codigos = [], []
        for anel in corpo:
            anel = vira(anel)
            pontos += anel
            codigos += [Contorno.MOVETO] + [Contorno.LINETO] * (len(anel) - 2) + [Contorno.CLOSEPOLY]
        aguas.append(Contorno(pontos, codigos))
    ax.add_collection(PathCollection(aguas, facecolor="#cfe0ea", edgecolor="none", zorder=1))

    ax.add_collection(LineCollection([vira(t) for t in base["trilhos"]],
                                     colors="#c4c0b6", linewidths=0.6, linestyles=":", zorder=2))
    ax.add_collection(LineCollection([vira(t) for _, t in base["trilhas"]],
                                     colors="#a9bf9d", linewidths=1.0, zorder=2))
    for classe in ("rua", "rua larga", "avenida", "acesso", "rodovia"):
        cor, grossura = TRACO[classe]
        ax.add_collection(LineCollection([vira(v) for c, v in base["vias"] if c == classe],
                                         colors=cor, linewidths=grossura, zorder=3))

    for texto, lat, lon, giro, corpo in NOMES:
        ax.text(lon, lat, texto, fontsize=corpo, rotation=giro, color="#77736a",
                ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#f7f5f0", edgecolor="none", alpha=0.75))
    ax.text(lo1 - 0.0008, la0 + 0.0008, "© OpenStreetMap contributors", fontsize=8,
            color="#55524b", ha="right", va="bottom", zorder=6)

    ax.set_xlim(lo0, lo1)
    ax.set_ylim(la0, la1)
    fig.savefig(PASTA / "mapa-fundo.png", metadata={"Software": None})
    print(f"mapa-fundo.png: {LARGURA} x {altura}")


if __name__ == "__main__":
    main()
