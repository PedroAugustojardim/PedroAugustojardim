"""Desenha o gráfico de contribuições do GitHub (as mesmas cores e quadrados
do original) com 5 mineradores andando por ele. Cada um para num quadrado
verde, dá alguns golpes e o quadrado apaga, como a cobrinha fazia.

Uso:
  python miners.py <usuario> <saida-dark.svg> <saida-light.svg> [contrib.html]

Sem o 4º argumento, baixa https://github.com/users/<usuario>/contributions.
Só usa a biblioteca padrão do Python.
"""
import math
import re
import sys
import urllib.request

# ---------------------------------------------------------------- dados

def fetch(user):
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "profile-readme-miners"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def parse(html):
    cells = []
    for tag in re.findall(r"<td\b[^>]*ContributionCalendar-day[^>]*>", html):
        pos = re.search(r'id="contribution-day-component-(\d+)-(\d+)"', tag)
        lvl = re.search(r'data-level="(\d)"', tag)
        if pos and lvl:
            cells.append((int(pos.group(2)), int(pos.group(1)), int(lvl.group(1))))
    return cells


# ---------------------------------------------------------------- mineradores

PX = 1.35  # tamanho do "pixel" dos bonecos

LEGS = [
    "....pppppP....",
    "....pppPpP....",
    "....ppP.pP....",
    "....ppP.pP....",
    "....ppP.pP....",
    "....kkk.kkk...",
    "...kkkk.kkkk..",
]

SKIN = {"s": "#D9A27A", "S": "#B9805A"}
SKIN_DARK = {"s": "#8D5A3B", "S": "#6E432B"}
SKIN_LIGHT = {"s": "#EBC2A0", "S": "#CF9F7C"}

SPRITES = [
    {   # capacete amarelo com lanterna, colete laranja refletivo, picareta
        "art": [
            ".....hhhh.....",
            "...hhhhhhhl...",
            "..HhhhhhhhhH..",
            "....bsssss....",
            "....sssses....",
            "....Ssssss....",
            ".....SsSS.....",
            "....cccccc....",
            "...cvvccvvc...",
            "...cvVccVvcg..",
            "...cvvccvvcg..",
            "...cVVVVVVc...",
            "...cvvvvvvc...",
        ] + LEGS,
        "colors": {"h": "#E8B931", "H": "#B88F1E", "l": "#F5F0D0", "b": "#3B2A20", **SKIN,
                   "e": "#1B1B1B", "c": "#3F5E8C", "v": "#E8742A", "V": "#C9CDD2", "g": "#8A6A3E",
                   "p": "#3A4F6E", "P": "#2C3C55", "k": "#4A3424"},
        "tool": "pickaxe", "swing": (30, -35, 105, 0.95), "hits": 2,
    },
    {   # capacete branco, barba, camisa xadrez vermelha, marreta
        "art": [
            ".....hhhh.....",
            "...hhhhhhhh...",
            "..HhhhhhhhhH..",
            "....bsssss....",
            "....sssses....",
            "....bbbbbb....",
            ".....bbbb.....",
            "....cCcCcc....",
            "...cCcCcCcc...",
            "...CcCcCcCcg..",
            "...cCcCcCccg..",
            "...CcCcCcCc...",
            "...cCcCcCcc...",
        ] + LEGS,
        "colors": {"h": "#E6E6E2", "H": "#B5B5B0", "b": "#4A3526", **SKIN_LIGHT, "e": "#1B1B1B",
                   "c": "#A5362F", "C": "#6E211D", "g": "#7A5A34", "p": "#34465F", "P": "#273548",
                   "k": "#3B2B1F"},
        "tool": "sledge", "swing": (25, -45, 100, 1.15), "hits": 2,
    },
    {   # capacete azul, rabo de cavalo, colete verde, enxadão
        "art": [
            ".....hhhh.....",
            "...hhhhhhhh...",
            "..HhhhhhhhhH..",
            "..bbbsssss....",
            "..b.sssses....",
            "..b.Ssssss....",
            ".....SsSS.....",
            "....cccccc....",
            "...cvvccvvc...",
            "...cvVccVvcg..",
            "...cvvccvvcg..",
            "...cVVVVVVc...",
            "...cvvvvvvc...",
        ] + LEGS,
        "colors": {"h": "#2F6DB5", "H": "#214F85", "b": "#5A3A22", **SKIN, "e": "#1B1B1B",
                   "c": "#6B6F75", "v": "#9BC53D", "V": "#D9DCDF", "g": "#8A6A3E",
                   "p": "#2E3238", "P": "#1F2226", "k": "#3B2B1F"},
        "tool": "mattock", "swing": (30, -30, 100, 1.0), "hits": 2,
    },
    {   # capacete laranja com lanterna, macacão cinza, martelete
        "art": [
            ".....hhhh.....",
            "...hhhhhhhl...",
            "..HhhhhhhhhH..",
            "....ssssss....",
            "....sssses....",
            "....Ssssss....",
            ".....SsSS.....",
            "....cccccc....",
            "...cCccccCc...",
            "...cCcwwcCcg..",
            "...cCccccCcg..",
            "...cccccccc...",
            "...cCccccCc...",
        ] + LEGS,
        "colors": {"h": "#E0702A", "H": "#A9521D", "l": "#F5F0D0", **SKIN_DARK, "e": "#141414",
                   "c": "#7D838A", "C": "#5E636A", "w": "#C9CDD2", "g": "#3A3A3A",
                   "p": "#5E636A", "P": "#474B51", "k": "#2B2B2B"},
        "tool": "jackhammer", "swing": (120, 118, 123, 0.18), "hits": 8,
    },
    {   # boné de couro, bigode grisalho, suspensório, pá
        "art": [
            "..............",
            "....hhhhh.....",
            "...hhhhhhhhH..",
            "....bsssss....",
            "....sssses....",
            "....swwwws....",
            ".....SsSS.....",
            "....cccccc....",
            "...cuccccuc...",
            "...cuccccucg..",
            "...cuccccucg..",
            "...cuccccuc...",
            "...cuccccuc...",
        ] + LEGS,
        "colors": {"h": "#6B4A2E", "H": "#4E3520", "b": "#9A9A9A", **SKIN, "e": "#1B1B1B",
                   "w": "#CFCFCF", "c": "#E4DED2", "u": "#6B4A2E", "g": "#8A6A3E",
                   "p": "#6E5A3E", "P": "#54442E", "k": "#3B2B1F"},
        "tool": "shovel", "swing": (40, 10, 110, 1.1), "hits": 2,
    },
]

HAND = (11.5 * PX, 9.6 * PX)
SPRITE_W, SPRITE_H = 14 * PX, 20 * PX

WOOD, WOOD_D, STEEL, STEEL_D = "#8A6238", "#6A4A2A", "#A7ADB3", "#7B8288"
TOOLS = {
    "pickaxe": f'<rect x="-.7" y="-14" width="1.4" height="15" fill="{WOOD}"/>'
               f'<path d="M-7,-12 Q0,-16.5 7,-12 L6.6,-11 Q0,-14.2 -6.6,-11Z" fill="{STEEL}"/>'
               f'<path d="M-6.6,-11 Q0,-14.2 6.6,-11 L6.4,-10.5 Q0,-13.4 -6.4,-10.5Z" fill="{STEEL_D}"/>',
    "sledge":  f'<rect x="-.8" y="-14" width="1.6" height="15" fill="{WOOD}"/>'
               f'<rect x="-3.6" y="-17.5" width="7.2" height="4.2" rx=".6" fill="{STEEL_D}"/>'
               f'<rect x="-3.6" y="-17.5" width="7.2" height="1.4" rx=".6" fill="{STEEL}"/>',
    "mattock": f'<rect x="-.75" y="-14" width="1.5" height="15" fill="{WOOD_D}"/>'
               f'<path d="M-6,-15 L0,-14 L0,-11.8 L-6,-11.2Z" fill="{STEEL}"/>'
               f'<path d="M0,-14 L6.5,-12.6 L0,-12Z" fill="{STEEL_D}"/>',
    "jackhammer": '<rect x="-4" y="-1.2" width="8" height="1.6" rx=".6" fill="#2B2B2B"/>'
                  '<rect x="-2" y="-11" width="4" height="10" rx=".8" fill="#C9A227"/>'
                  '<rect x="-2" y="-11" width="1.2" height="10" fill="#A6851E"/>'
                  f'<rect x="-.6" y="-17" width="1.2" height="6.2" fill="{STEEL}"/>',
    "shovel":  f'<rect x="-.65" y="-14" width="1.3" height="15" fill="{WOOD}"/>'
               f'<path d="M-3,-14 L3,-14 L3,-17.5 Q0,-20.5 -3,-17.5Z" fill="{STEEL}"/>'
               f'<path d="M-3,-14 L-1,-14 L-1,-19 Q-2.5,-18.6 -3,-17.5Z" fill="{STEEL_D}"/>',
}


def sprite_rects(sprite):
    out = []
    for r, row in enumerate(sprite["art"]):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == ".":
                c += 1
                continue
            run = c
            while run < len(row) and row[run] == ch:
                run += 1
            out.append(f'<rect x="{c * PX:.2f}" y="{r * PX:.2f}" width="{(run - c) * PX + .04:.2f}" '
                       f'height="{PX + .04:.2f}" fill="{sprite["colors"][ch]}"/>')
            c = run
    return "".join(out)


# ---------------------------------------------------------------- layout e tempo

PITCH, CELL = 16, 12
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 28, 26, 8
SPEED = 26.0     # px/s: passo de quem anda carregando ferramenta
FADE = 0.8

PALETTES = {  # mesmas cores do gráfico do GitHub
    "dark": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    "light": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
}
BORDER = {"dark": "#1b1f230a", "light": "#1b1f230f"}


def pct(t, total):
    return f"{max(0.0, min(100.0, t / total * 100)):.3f}%"


def plan(cells, cols):
    gems = [c for c in cells if c[2] > 0]

    def cell_xy(col, row):
        return MARGIN_X + col * PITCH, MARGIN_TOP + row * PITCH

    def stand(col, row):
        x, y = cell_xy(col, row)
        return x - SPRITE_W + 3, y + CELL - SPRITE_H + 1

    per_col = [0] * cols
    for c, _, _ in gems:
        per_col[c] += 1
    target = max(1, len(gems)) / 5
    bounds, acc, start = [], 0, 0
    for col in range(cols):
        acc += per_col[col]
        if len(bounds) < 4 and acc >= target * (len(bounds) + 1) and col + 1 < cols:
            bounds.append((start, col))
            start = col + 1
    bounds.append((start, cols - 1))
    while len(bounds) < 5:
        span = max(1, cols // 5)
        i = len(bounds)
        bounds.append((min(cols - 1, i * span), min(cols - 1, (i + 1) * span - 1)))

    miners = []
    for i, (c0, c1) in enumerate(bounds[:5]):
        mine = [g for g in gems if c0 <= g[0] <= c1]
        mine.sort(key=lambda g: (g[0], g[1] if (g[0] - c0) % 2 == 0 else -g[1]))
        rest, back, strike, period = SPRITES[i]["swing"]
        hits = SPRITES[i]["hits"]
        first_row = mine[0][1] if mine else 3
        pos = stand(c0, first_row)
        pos = (pos[0] - PITCH, pos[1])
        t = 0.5 + i * 0.6
        appear = t - FADE
        moves = [(0.0, pos), (t, pos)]
        swings = [(0.0, rest)]
        breaks = []
        for col, row, lvl in mine:
            tgt = stand(col, row)
            t += math.dist(pos, tgt) / SPEED
            moves.append((t, tgt))
            pos = tgt
            t += 0.35  # ajeita a postura antes do golpe
            for k in range(hits):
                t0 = t + k * period
                swings += [(t0, rest), (t0 + period * 0.55, back), (t0 + period * 0.8, strike),
                           (t0 + period, rest)]
            t += hits * period
            breaks.append((col, row, t - period * 0.2))
            t += 0.35
        exit_pos = (cell_xy(c1, 0)[0] + PITCH, pos[1])
        t += math.dist(pos, exit_pos) / SPEED
        moves.append((t, exit_pos))
        miners.append(dict(moves=moves, swings=swings, breaks=breaks, appear=appear, leave=t))
    total = max(m["leave"] for m in miners) + 5.0
    return cell_xy, miners, total


def render(cells, theme):
    colors = PALETTES[theme]
    cols = max(c[0] for c in cells) + 1
    cell_xy, miners, T = plan(cells, cols)
    W = MARGIN_X * 2 + cols * PITCH - (PITCH - CELL)
    H = MARGIN_TOP + 7 * PITCH - (PITCH - CELL) + MARGIN_BOTTOM

    css = [f".a{{animation-duration:{int(T * 1000)}ms;animation-timing-function:linear;"
           f"animation-iteration-count:infinite}}"]
    body = []

    break_at = {(c, r): tb for m in miners for c, r, tb in m["breaks"]}
    idx = 0
    for col, row, lvl in cells:
        x, y = cell_xy(col, row)
        attrs = f'x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" stroke="{BORDER[theme]}"'
        if lvl == 0:
            body.append(f'<rect {attrs} fill="{colors[0]}"/>')
            continue
        tb = break_at.get((col, row), T - 4)
        regrow = T - 3.5 + col * 0.03
        name = f"c{idx}"
        idx += 1
        css.append(f"@keyframes {name}{{0%,{pct(tb, T)}{{fill:{colors[lvl]}}}"
                   f"{pct(tb + 0.6, T)},{pct(regrow, T)}{{fill:{colors[0]}}}"
                   f"{pct(regrow + 1.2, T)},100%{{fill:{colors[lvl]}}}}}.{name}{{animation-name:{name}}}")
        body.append(f'<rect class="a {name}" {attrs} fill="{colors[lvl]}"/>')

    for i, m in enumerate(miners):
        mv, mo, sw = f"mv{i}", f"mo{i}", f"sw{i}"
        kf = "".join(f"{pct(t, T)}{{transform:translate({x:.1f}px,{y:.1f}px)}}" for t, (x, y) in m["moves"])
        lx, ly = m["moves"][-1][1]
        kf += f"100%{{transform:translate({lx:.1f}px,{ly:.1f}px)}}"
        css.append(f"@keyframes {mv}{{{kf}}}.{mv}{{animation-name:{mv}}}")
        a0, a1 = m["appear"], m["appear"] + FADE
        l0, l1 = m["leave"], m["leave"] + FADE
        css.append(f"@keyframes {mo}{{0%,{pct(max(a0, 0), T)}{{opacity:0}}{pct(a1, T)},{pct(l0, T)}{{opacity:1}}"
                   f"{pct(l1, T)},100%{{opacity:0}}}}.{mo}{{animation-name:{mo}}}")
        rest = SPRITES[i]["swing"][0]
        skf = "".join(f"{pct(t, T)}{{transform:rotate({a}deg)}}" for t, a in m["swings"])
        skf += f"100%{{transform:rotate({rest}deg)}}"
        css.append(f"@keyframes {sw}{{{skf}}}.{sw}{{animation-name:{sw};transform-origin:0 0;"
                   f"animation-timing-function:ease-in-out}}")
        body.append(
            f'<g class="a {mo}" opacity="0"><g class="a {mv}">'
            f'<ellipse cx="{SPRITE_W * .5:.1f}" cy="{SPRITE_H - .4:.1f}" rx="{SPRITE_W * .38:.1f}" ry="1.3" '
            f'fill="#000" opacity=".22"/>'
            f'<use href="#spr{i}"/>'
            f'<g transform="translate({HAND[0]:.2f},{HAND[1]:.2f})"><g class="a {sw}"><use href="#tool{i}"/></g></g>'
            f'</g></g>')

    defs = []
    for i, s in enumerate(SPRITES):
        defs.append(f'<g id="spr{i}" shape-rendering="crispEdges">{sprite_rects(s)}</g>')
        defs.append(f'<g id="tool{i}">{TOOLS[s["tool"]]}</g>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<desc>Contribuições de GitHub com 5 mineradores</desc>'
            f'<defs>{"".join(defs)}</defs><style>{"".join(css)}</style>{"".join(body)}</svg>\n')


def main():
    user, out_dark, out_light = sys.argv[1:4]
    html = open(sys.argv[4], encoding="utf-8").read() if len(sys.argv) > 4 else fetch(user)
    cells = parse(html)
    if not cells:
        sys.exit("Nenhuma célula de contribuição encontrada.")
    for path, theme in ((out_dark, "dark"), (out_light, "light")):
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(cells, theme))


if __name__ == "__main__":
    main()
