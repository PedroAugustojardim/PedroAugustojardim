"""Gera um SVG animado em que 5 mineradores quebram as gemas do gráfico de
contribuições do GitHub. Cada dia com contribuição vira uma gema verde.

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
    m = re.search(r"([\d,.]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    total = m.group(1) if m else str(sum(1 for c in cells if c[2]))
    return cells, total


# ---------------------------------------------------------------- arte

PX = 2.0  # tamanho do "pixel" dos sprites

SPRITES = [
    {  # 1 · Gus — mineiro clássico, picareta
        "name": "Gus",
        "art": [
            "..HHHHHH....",
            ".HHHHHHHL...",
            ".HHHHHHHH...",
            "..SSSSES....",
            "..SSSSSS....",
            "...SSSS.....",
            "..BBBBBB....",
            ".BBBBBBBS...",
            ".BBBBBBBS...",
            "..PPPPPP....",
            "..PPPPPP....",
            "..PP..PP....",
            "..KK..KK....",
            ".KKK.KKK....",
        ],
        "colors": {"H": "#FACC15", "L": "#FEF9C3", "S": "#F2C29B", "E": "#111827",
                   "B": "#2563EB", "P": "#1E3A8A", "K": "#3F2A1D"},
        "lamp": (8.5, 1.5),
        "tool": "pickaxe",
        "swing": (25, -60, 70, 0.30),
    },
    {  # 2 · Brokk — anão barbudo, enxadão
        "name": "Brokk",
        "art": [
            "...MMMMM....",
            "..MMMMMMM...",
            ".MMMMMMMMM..",
            "..SSSSES....",
            "..DSSSSD....",
            "..DDDDDD....",
            "..DDDDDDS...",
            ".BBDDDDBS...",
            ".BBBBBBB....",
            "..BBBBBB....",
            "..PPPPPP....",
            "..PP..PP....",
            "..KK..KK....",
            ".KKK.KKK....",
        ],
        "colors": {"M": "#94A3B8", "S": "#E8B48A", "E": "#111827", "D": "#C2410C",
                   "B": "#15803D", "P": "#4B5563", "K": "#292524"},
        "lamp": None,
        "tool": "mattock",
        "swing": (30, -80, 75, 0.36),
    },
    {  # 3 · Unit-07 — robô, furadeira
        "name": "Unit-07",
        "art": [
            ".....A......",
            "..MMMMMMM...",
            "..MVVVVVM...",
            "..MVVVVVM...",
            "..MMMMMMM...",
            "....MM......",
            ".BBBBBBBB...",
            ".BXBBBBBBG..",
            ".BBBBBBBBG..",
            ".BBBBBBBB...",
            "..PP..PP....",
            "..PP..PP....",
            "..PP..PP....",
            ".KKK.KKK....",
        ],
        "colors": {"A": "#F43F5E", "M": "#475569", "V": "#22D3A6", "B": "#64748B",
                   "X": "#FDE047", "G": "#94A3B8", "P": "#334155", "K": "#1E293B"},
        "lamp": None,
        "tool": "drill",
        "swing": (80, 74, 90, 0.08),
    },
    {  # 4 · Rubi — mineira de capacete rosa, marreta
        "name": "Rubi",
        "art": [
            "..HHHHHH....",
            ".HHHHHHHL...",
            "RHHHHHHHH...",
            "RRSSSSES....",
            "R.SSSSSS....",
            "...SSSS.....",
            "..BBBBBB....",
            ".BBBBBBBS...",
            ".BBBBBBBS...",
            "..PPPPPP....",
            "..PPPPPP....",
            "..PP..PP....",
            "..KK..KK....",
            ".KKK.KKK....",
        ],
        "colors": {"H": "#EC4899", "L": "#FEF9C3", "R": "#7C2D12", "S": "#C68642",
                   "E": "#111827", "B": "#7C3AED", "P": "#312E81", "K": "#3F2A1D"},
        "lamp": (8.5, 1.5),
        "tool": "hammer",
        "swing": (20, -45, 60, 0.22),
    },
    {  # 5 · Old Joe — garimpeiro de chapéu, pá
        "name": "Old Joe",
        "art": [
            "...HHHH.....",
            "...HHHH.....",
            "HHHHHHHHH...",
            "..SSSSES....",
            "..SWWWWS....",
            "...SSSS.....",
            "..BBBBBB....",
            ".BBBBBBBS...",
            ".BBBBBBBS...",
            "..PPPPPP....",
            "..PPPPPP....",
            "..PP..PP....",
            "..KK..KK....",
            ".KKK.KKK....",
        ],
        "colors": {"H": "#92400E", "S": "#F2C29B", "E": "#111827", "W": "#F1F5F9",
                   "B": "#DC2626", "P": "#78350F", "K": "#1C1917"},
        "lamp": None,
        "tool": "shovel",
        "swing": (35, -10, 95, 0.40),
    },
]

HAND = (8.5 * PX, 8.0 * PX)          # pivô da ferramenta no sprite
SPRITE_W, SPRITE_H = 12 * PX, 14 * PX

TOOLS = {
    "pickaxe": '<rect x="-0.8" y="-12" width="1.6" height="13" fill="#8B5A2B"/>'
               '<path d="M-6.5,-10.5 Q0,-15.5 6.5,-10.5 L6.5,-9.3 Q0,-13 -6.5,-9.3 Z" fill="#CBD5E1"/>',
    "mattock": '<rect x="-0.9" y="-13" width="1.8" height="14" fill="#6B4423"/>'
               '<path d="M-5.5,-14 L0,-12.6 L0,-9.6 L-5.5,-8.4 Z" fill="#94A3B8"/>'
               '<path d="M0,-12.6 L7.5,-10.6 L0,-9.9 Z" fill="#CBD5E1"/>',
    "drill":   '<rect x="-2.4" y="-9" width="4.8" height="8" rx="1" fill="#F59E0B"/>'
               '<rect x="-1.6" y="-11" width="3.2" height="2.2" fill="#475569"/>'
               '<path d="M-1.6,-11 L1.6,-11 L0,-17 Z" fill="#E2E8F0"/>'
               '<path d="M-1.1,-12.6 L1.1,-13.4 M-0.8,-14.6 L0.8,-15.2" stroke="#64748B" stroke-width=".6"/>',
    "hammer":  '<rect x="-0.8" y="-11" width="1.6" height="12" fill="#A16207"/>'
               '<rect x="-4.5" y="-14.5" width="9" height="4.2" rx=".8" fill="#9CA3AF"/>'
               '<rect x="-4.5" y="-14.5" width="9" height="1.2" fill="#D1D5DB"/>',
    "shovel":  '<rect x="-0.7" y="-12" width="1.4" height="13" fill="#8B5A2B"/>'
               '<path d="M-3.3,-12 L3.3,-12 L3.3,-16 Q0,-19.5 -3.3,-16 Z" fill="#CBD5E1"/>'
               '<rect x="-2" y="1" width="4" height="1.3" fill="#8B5A2B"/>',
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
            out.append(f'<rect x="{c * PX:.2f}" y="{r * PX:.2f}" width="{(run - c) * PX + .05:.2f}" '
                       f'height="{PX + .05:.2f}" fill="{sprite["colors"][ch]}"/>')
            c = run
    return "".join(out)


# ---------------------------------------------------------------- layout e tempo

W = 1200
PITCH, CELL = 18, 14
GY = 100
SPEED = 75.0           # px por segundo andando
FADE = 0.4

THEMES = {
    "dark": dict(bg1="#0B0F17", bg2="#111827", grid="#1F2937", rock="#151B24", rock_edge="#1E2633",
                 text="#9CA3AF", muted="#6B7280", accent="#22D3A6", border="#1F2937",
                 gems=["#0F5C4A", "#14806A", "#1CB98F", "#2EE6B6"], shine="#D1FAE5", beam=0.22),
    "light": dict(bg1="#FFFFFF", bg2="#F6F8FA", grid="#E5E7EB", rock="#EBEDF0", rock_edge="#DDE1E6",
                  text="#4B5563", muted="#9CA3AF", accent="#0F9F7C", border="#D0D7DE",
                  gems=["#7EDCC0", "#34C59B", "#14A37F", "#0B7A5F"], shine="#FFFFFF", beam=0.0),
}


def pct(t, total):
    return f"{max(0.0, min(100.0, t / total * 100)):.3f}%"


def plan(cells, cols):
    gems = [c for c in cells if c[2] > 0]
    gx = (W - cols * PITCH) / 2 + 12

    def cell_xy(col, row):
        return gx + col * PITCH, GY + row * PITCH

    def stand(col, row):
        x, y = cell_xy(col, row)
        return x - SPRITE_W + 2, y + CELL - SPRITE_H + 2

    # divide as colunas em 5 faixas com a mesma quantidade de gemas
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
    while len(bounds) < 5:  # poucas gemas: completa com faixas iguais
        span = max(1, cols // 5)
        i = len(bounds)
        bounds.append((min(cols - 1, i * span), min(cols - 1, (i + 1) * span - 1)))

    miners = []
    for i, (c0, c1) in enumerate(bounds[:5]):
        mine = [g for g in gems if c0 <= g[0] <= c1]
        mine.sort(key=lambda g: (g[0], g[1] if (g[0] - c0) % 2 == 0 else -g[1]))
        rest, back, strike, period = SPRITES[i]["swing"]
        first_row = mine[0][1] if mine else 3
        pos = stand(c0, first_row)
        pos = (pos[0] - PITCH, pos[1])
        t = 0.3 + i * 0.25
        moves = [(0.0, pos), (t, pos)]
        swings = [(0.0, rest)]
        breaks = []
        for col, row, lvl in mine:
            tgt = stand(col, row)
            t += math.dist(pos, tgt) / SPEED
            moves.append((t, tgt))
            pos = tgt
            n = max(2, round((0.5 + 0.2 * lvl) / period))
            for k in range(n):
                t0 = t + k * period
                swings += [(t0, rest), (t0 + period * 0.4, back), (t0 + period * 0.75, strike),
                           (t0 + period, rest)]
            t += n * period
            breaks.append((col, row, t - period * 0.25))
            t += 0.08
        exit_pos = (cell_xy(c1, 0)[0] + PITCH * 1.2, pos[1])
        t += math.dist(pos, exit_pos) / SPEED
        moves.append((t, exit_pos))
        miners.append(dict(moves=moves, swings=swings, breaks=breaks, appear=0.3 + i * 0.25 - FADE,
                           leave=t))
    total = max(m["leave"] for m in miners) + 4.0
    return gx, cell_xy, miners, total


def render(cells, total_contrib, theme_name):
    th = THEMES[theme_name]
    cols = max(c[0] for c in cells) + 1
    gx, cell_xy, miners, T = plan(cells, cols)
    ms = int(T * 1000)
    grid_bottom = GY + 7 * PITCH - (PITCH - CELL)
    H = grid_bottom + 104

    css = [f".a{{animation-duration:{ms}ms;animation-timing-function:linear;animation-iteration-count:infinite}}",
           ".gm{transform-box:fill-box;transform-origin:center}",
           "@keyframes tw{0%,100%{opacity:0}50%{opacity:1}}",
           ".tw{animation:tw 2.4s ease-in-out infinite}"]
    body = []

    # rocha
    rock = []
    for col, row, _ in cells:
        x, y = cell_xy(col, row)
        rock.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{th["rock"]}" '
                    f'stroke="{th["rock_edge"]}"/>')
    body.append("".join(rock))

    # gemas
    break_at = {}
    for m in miners:
        for col, row, tb in m["breaks"]:
            break_at[(col, row)] = tb
    gems_svg = []
    for idx, (col, row, lvl) in enumerate(c for c in cells if c[2] > 0):
        x, y = cell_xy(col, row)
        cx, cy = x + CELL / 2, y + CELL / 2
        color = th["gems"][lvl - 1]
        r = 4.6 + lvl * 0.65
        tb = break_at.get((col, row), T - 3)
        regrow = T - 2.6 + col * 0.025
        name = f"g{idx}"
        css.append(f"@keyframes {name}{{0%,{pct(tb, T)}{{opacity:1;transform:scale(1)}}"
                   f"{pct(tb + 0.22, T)},{pct(regrow, T)}{{opacity:0;transform:scale(.15)}}"
                   f"{pct(regrow + 0.5, T)},100%{{opacity:1;transform:scale(1)}}}}"
                   f".{name}{{animation-name:{name}}}")
        bname = f"b{idx}"
        css.append(f"@keyframes {bname}{{0%,{pct(tb - 0.01, T)}{{opacity:0;transform:scale(.3) rotate(0deg)}}"
                   f"{pct(tb, T)}{{opacity:1;transform:scale(.5) rotate(0deg)}}"
                   f"{pct(tb + 0.45, T)},100%{{opacity:0;transform:scale(2.1) rotate(70deg)}}}}"
                   f".{bname}{{animation-name:{bname}}}")
        sparkle = ""
        if lvl >= 3:
            d = f"{(idx * 0.37) % 2.4:.2f}"
            sparkle = (f'<path class="tw" style="animation-delay:{d}s" d="M{cx + r * .55:.1f},{cy - r - 1.5:.1f} '
                       f'l.8,1.8 1.8,.8 -1.8,.8 -.8,1.8 -.8,-1.8 -1.8,-.8 1.8,-.8z" fill="{th["shine"]}"/>')
        gems_svg.append(
            f'<g class="a gm {name}">'
            f'<path d="M{cx:.1f},{cy - r:.1f} L{cx + r:.1f},{cy:.1f} L{cx:.1f},{cy + r:.1f} L{cx - r:.1f},{cy:.1f}Z" fill="{color}"/>'
            f'<path d="M{cx:.1f},{cy - r:.1f} L{cx + r:.1f},{cy:.1f} L{cx:.1f},{cy:.1f}Z" fill="{th["shine"]}" opacity=".35"/>'
            f'<path d="M{cx - r:.1f},{cy:.1f} L{cx:.1f},{cy + r:.1f} L{cx:.1f},{cy:.1f}Z" fill="#000" opacity=".18"/>'
            f'{sparkle}</g>'
            f'<g class="a gm {bname}" opacity="0">'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="none" stroke="{th["gems"][3]}" stroke-width="1"/>'
            f'<rect x="{cx - 7:.1f}" y="{cy - 1:.1f}" width="2" height="2" fill="{color}"/>'
            f'<rect x="{cx + 5:.1f}" y="{cy - 1:.1f}" width="2" height="2" fill="{color}"/>'
            f'<rect x="{cx - 1:.1f}" y="{cy - 7:.1f}" width="2" height="2" fill="{th["gems"][3]}"/>'
            f'<rect x="{cx - 1:.1f}" y="{cy + 5:.1f}" width="2" height="2" fill="{th["gems"][3]}"/>'
            f'</g>')
    body.append("".join(gems_svg))

    # mineradores
    for i, m in enumerate(miners):
        mv, mo, sw = f"mv{i}", f"mo{i}", f"sw{i}"
        kf = "".join(f"{pct(t, T)}{{transform:translate({x:.1f}px,{y:.1f}px)}}" for t, (x, y) in m["moves"])
        last = m["moves"][-1][1]
        kf += f"100%{{transform:translate({last[0]:.1f}px,{last[1]:.1f}px)}}"
        css.append(f"@keyframes {mv}{{{kf}}}.{mv}{{animation-name:{mv}}}")
        a0, a1 = m["appear"], m["appear"] + FADE
        l0, l1 = m["leave"], m["leave"] + FADE
        css.append(f"@keyframes {mo}{{0%,{pct(max(a0, 0), T)}{{opacity:0}}{pct(a1, T)},{pct(l0, T)}{{opacity:1}}"
                   f"{pct(l1, T)},100%{{opacity:0}}}}.{mo}{{animation-name:{mo}}}")
        rest = SPRITES[i]["swing"][0]
        skf = "".join(f"{pct(t, T)}{{transform:rotate({a}deg)}}" for t, a in m["swings"])
        skf += f"100%{{transform:rotate({rest}deg)}}"
        css.append(f"@keyframes {sw}{{{skf}}}.{sw}{{animation-name:{sw};transform-origin:0 0}}")

        beam = ""
        if SPRITES[i]["lamp"] and th["beam"] > 0:
            lx, ly = SPRITES[i]["lamp"][0] * PX, SPRITES[i]["lamp"][1] * PX
            beam = (f'<path d="M{lx:.1f},{ly:.1f} L{lx + 46:.1f},{ly - 9:.1f} L{lx + 46:.1f},{ly + 16:.1f}Z" '
                    f'fill="url(#beam)" opacity="{th["beam"]}"/>')
        body.append(
            f'<g class="a {mo}" opacity="0"><g class="a {mv}">{beam}<use href="#spr{i}"/>'
            f'<g transform="translate({HAND[0]:.2f},{HAND[1]:.2f})"><g class="a {sw}"><use href="#tool{i}"/></g></g>'
            f'</g></g>')

    # legenda com os 5 mineradores
    legend = []
    lx0 = W / 2 - 5 * 150 / 2
    ly = grid_bottom + 30
    for i, s in enumerate(SPRITES):
        x = lx0 + i * 150
        legend.append(f'<g transform="translate({x:.1f},{ly})"><use href="#spr{i}"/>'
                      f'<g transform="translate({HAND[0]:.2f},{HAND[1]:.2f}) rotate({s["swing"][0]})"><use href="#tool{i}"/></g>'
                      f'<text x="40" y="18" font-size="12" fill="{th["text"]}">{s["name"]}</text></g>')
    body.append("".join(legend))

    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
    defs = [
        f'<linearGradient id="fbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{th["bg1"]}"/>'
        f'<stop offset="1" stop-color="{th["bg2"]}"/></linearGradient>',
        f'<pattern id="fdots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="{th["grid"]}"/></pattern>',
        f'<radialGradient id="fglow" cx="0.5" cy="0.45" r="0.6"><stop offset="0" stop-color="{th["accent"]}" '
        f'stop-opacity="0.09"/><stop offset="1" stop-color="{th["accent"]}" stop-opacity="0"/></radialGradient>',
        '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FEF08A"/>'
        '<stop offset="1" stop-color="#FEF08A" stop-opacity="0"/></linearGradient>',
    ]
    for i, s in enumerate(SPRITES):
        defs.append(f'<g id="spr{i}" shape-rendering="crispEdges">{sprite_rects(s)}</g>')
        defs.append(f'<g id="tool{i}">{TOOLS[s["tool"]]}</g>')

    n_gems = sum(1 for c in cells if c[2] > 0)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{mono}">
<defs>{"".join(defs)}</defs>
<style>{"".join(css)}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#fbg)" stroke="{th["border"]}"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#fdots)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#fglow)"/>
<circle cx="34" cy="32" r="6" fill="#EF4444" opacity=".85"/>
<circle cx="54" cy="32" r="6" fill="#F59E0B" opacity=".85"/>
<circle cx="74" cy="32" r="6" fill="#22C55E" opacity=".85"/>
<text x="100" y="37" font-size="12" letter-spacing="1" fill="{th["text"]}">~/contributions — mine.ts</text>
<text x="{W - 32}" y="37" font-size="12" letter-spacing="1" fill="{th["muted"]}" text-anchor="end">{total_contrib} contribuições no último ano</text>
{"".join(body)}
<text x="32" y="{H - 18}" font-size="12" fill="{th["muted"]}"><tspan fill="{th["accent"]}">$</tspan> mine --crew 5 --gems {n_gems}</text>
<text x="{W - 32}" y="{H - 18}" font-size="12" fill="{th["muted"]}" text-anchor="end">atualizado diariamente</text>
</svg>
'''


def main():
    user, out_dark, out_light = sys.argv[1:4]
    html = open(sys.argv[4], encoding="utf-8").read() if len(sys.argv) > 4 else fetch(user)
    cells, total = parse(html)
    if not cells:
        sys.exit("Nenhuma célula de contribuição encontrada.")
    for path, theme in ((out_dark, "dark"), (out_light, "light")):
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(cells, total, theme))


if __name__ == "__main__":
    main()
