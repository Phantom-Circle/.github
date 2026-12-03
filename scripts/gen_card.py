"""Generate profile/assets/card.svg: a code file that types itself, plus a git graph."""
import random
import sys
from html import escape

random.seed(7)

W, H = 860, 360
X0, Y0, LH = 72, 96, 26          # code origin and line height
CW = 8.4                          # monospace advance at 14px (0.6em)

# palette, pulled from the logo: black, white glow, electric blue, violet, the duck's green beak
BG, BORDER = "#050507", "#16161d"
WHITE, BLUE, VIOLET, GREEN = "#f4f4fa", "#5b7bff", "#a48cff", "#3fe08a"
PUNC, DIM, LN = "#5d5d72", "#45455a", "#2e2e3c"

K, P, S, B, C, T = "kw", "key", "str", "p", "cm", "txt"
code = [
    [("const", K), (" ", T), ("phantomCircle", P), (" = {", B)],
    [("  ", T), ("who", P), (":   ", B), ('"a few uni students"', S), (",", B)],
    [("  ", T), ("when", P), (":  [", B), ('"after lectures"', S), (", ", B), ('"after midnight"', S), ("],", B)],
    [("  ", T), ("build", P), (": ", B), ("\"whatever we can't stop thinking about\"", S), (",", B)],
    [("  ", T), ("rule", P), (":  ", B), ('"figured it out? teach it."', S), (",", B)],
    [("};", B)],
    [],
    [("export default", K), (" ", T), ("phantomCircle", P), (";", B)],
    [("// pull up a chair", C)],
]
TYPO = (2, "midnight", "midnite")  # line, real word, what gets typed first

glyphs = []   # (line, col, ch, cls, t_on, t_off)
cursor = []   # (t, line, col)
t = 0.6


def key_delay(ch, prev):
    d = random.uniform(0.018, 0.05)
    if prev == " ":
        d += random.uniform(0.0, 0.03)
    if ch in "\"[]{}();:,":
        d += random.uniform(0.01, 0.04)
    if random.random() < 0.03:
        d += random.uniform(0.18, 0.35)   # little hesitation
    return d


for li, toks in enumerate(code):
    col = 0
    cursor.append((t, li, 0))
    flat = [(ch, cls) for txt, cls in toks for ch in txt]
    # auto-indent: leading spaces appear instantly
    while col < len(flat) and flat[col][0] == " ":
        col += 1
    cursor.append((t, li, col))
    prev = " "
    i = col
    while i < len(flat):
        ch, cls = flat[i]
        # typo on line 3: type "midnite", notice, delete, retype
        if li == TYPO[0] and "".join(c for c, _ in flat[i:i + len(TYPO[1])]) == TYPO[1]:
            wrong = TYPO[2]
            start = i
            for j, wc in enumerate(wrong):
                t += key_delay(wc, prev)
                glyphs.append([li, start + j, wc, cls, t, None])
                cursor.append((t, li, start + j + 1))
                prev = wc
            typo_glyphs = glyphs[-len(wrong):]
            t += random.uniform(0.45, 0.7)                 # "wait..."
            common = 5  # "midni" is right
            for j in range(len(wrong) - 1, common - 1, -1):
                typo_glyphs[j][5] = t
                cursor.append((t, li, start + j))
                t += random.uniform(0.06, 0.09)
            for j in range(common, len(TYPO[1])):
                t += key_delay(TYPO[1][j], prev)
                glyphs.append([li, start + j, TYPO[1][j], cls, t, None])
                cursor.append((t, li, start + j + 1))
                prev = TYPO[1][j]
            i = start + len(TYPO[1])
            continue
        t += key_delay(ch, prev)
        if ch != " ":
            glyphs.append([li, i, ch, cls, t, None])
        cursor.append((t, li, i + 1))
        prev = ch
        i += 1
    t += random.uniform(0.12, 0.25)   # enter
END = t

# ---------- build svg ----------
out = []
o = out.append
o(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
o(f'''<defs>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="3.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>
  text {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; font-size: 14px; white-space: pre; }}
  .kw {{ fill: {VIOLET}; }} .key {{ fill: {BLUE}; }} .str {{ fill: {GREEN}; }}
  .p {{ fill: {PUNC}; }} .cm {{ fill: {DIM}; font-style: italic; }} .txt {{ fill: {WHITE}; }}
  .ln {{ fill: {LN}; text-anchor: end; }}
  .lbl {{ fill: {DIM}; font-size: 12px; }}
  .k {{ animation: k .01s linear backwards; }}
  .gone {{ opacity: 0; animation-name: v; animation-timing-function: linear; animation-fill-mode: none; }}
  .draw {{ stroke-dasharray: 1; animation: draw 1s ease-out backwards; }}
  .pop {{ transform-box: fill-box; transform-origin: center; animation: pop .35s ease-out backwards; }}
  .live {{ animation: live 1.6s ease-in-out infinite; }}
  @keyframes k {{ from {{ opacity: 0; }} }}
  @keyframes v {{ from, to {{ opacity: 1; }} }}
  @keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes pop {{ from {{ opacity: 0; transform: scale(0); }} }}
  @keyframes live {{ 50% {{ opacity: .25; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>''')
o(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{BG}" stroke="{BORDER}"/>')

# file label
o(f'<text x="40" y="42" class="lbl">phantom-circle.ts</text>')

# line numbers appear when the cursor first reaches the line
first_on_line = {}
for tt, li, _ in cursor:
    first_on_line.setdefault(li, tt)
for li in range(len(code)):
    o(f'<text x="52" y="{Y0 + li*LH}" class="ln k" style="animation-delay:{first_on_line[li]:.3f}s">{li+1}</text>')

# glyphs
for li, col, ch, cls, on, off in glyphs:
    x = X0 + col * CW
    y = Y0 + li * LH
    e = escape(ch, quote=False)
    if off is None:
        o(f'<text x="{x:.1f}" y="{y}" class="{cls} k" style="animation-delay:{on:.3f}s">{e}</text>')
    else:
        o(f'<text x="{x:.1f}" y="{y}" class="{cls} gone" style="animation-delay:{on:.3f}s;animation-duration:{off-on:.3f}s">{e}</text>')

# cursor: one copy per keystroke, each visible only until the next key lands
for (t1, li, col), (t2, _, _) in zip(cursor, cursor[1:]):
    if t2 - t1 < 0.001:
        continue
    o(f'<rect x="{X0 + col*CW:.1f}" y="{Y0 + li*LH - 13}" width="2" height="17" fill="{WHITE}" class="gone" '
      f'style="animation-delay:{t1:.3f}s;animation-duration:{t2-t1:.3f}s"/>')
lt, ll, lc = cursor[-1]
o(f'<rect x="{X0 + lc*CW + 4:.1f}" y="{Y0 + ll*LH - 13}" width="2" height="17" fill="{WHITE}" filter="url(#glow)" class="k" '
  f'style="animation: k .01s linear {lt:.3f}s backwards, blink 1.05s step-end {lt:.3f}s infinite"/>')

# ---------- git graph: the team's branches ----------
GX = {"main": 620, "a": 680, "b": 740, "c": 800}
o(f'<text x="600" y="42" class="lbl">git log --graph --all</text>')


def path(d, color, delay, dur=1.2, w=2):
    o(f'<path d="{d}" pathLength="1" class="draw" fill="none" stroke="{color}" stroke-width="{w}" '
      f'stroke-linecap="round" style="animation-delay:{delay:.2f}s;animation-duration:{dur:.2f}s"/>')


def curve(x1, y1, x2, y2):
    m = (y1 + y2) / 2
    return f"M{x1} {y1} C{x1} {m} {x2} {m} {x2} {y2}"


m, a, b, c = GX["main"], GX["a"], GX["b"], GX["c"]
# drawn bottom (oldest) to top (newest)
path(f"M{m} 318 L{m} 80", "#3a3a4d", 0.4, 3.0)
path(curve(m, 292, a, 266) + f" L{a} 176", BLUE, 1.0, 1.6)
path(curve(a, 176, m, 150), BLUE, 2.6, 0.5)
path(curve(a, 248, b, 222) + f" L{b} 206", GREEN, 1.6, 1.0)
path(curve(b, 206, a, 184), GREEN, 2.6, 0.4)
path(curve(m, 132, c, 106) + f" L{c} 82", VIOLET, 3.2, 1.0)


def node(x, y, color, delay, r=4.5, hollow=False):
    fill = BG if hollow else color
    o(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="2" class="pop" '
      f'style="animation-delay:{delay:.2f}s"/>')


for y, d in [(318, .4), (292, .9), (224, 1.8), (150, 3.0), (110, 3.4)]:
    node(m, y, "#8a8aa0", d)
node(a, 266, BLUE, 1.4); node(a, 226, BLUE, 1.9); node(a, 184, BLUE, 2.9)
node(b, 222, GREEN, 1.9); node(b, 206, GREEN, 2.3)
node(c, 106, VIOLET, 3.6)
# HEAD on main: white, glowing like the logo
o(f'<circle cx="{m}" cy="80" r="6" fill="{WHITE}" filter="url(#glow)" class="pop" style="animation-delay:3.6s"/>')
# someone's still pushing
o(f'<g class="pop" style="animation-delay:4.2s"><circle cx="{c}" cy="82" r="5" fill="{VIOLET}" class="live"/></g>')

o('</svg>')
open(sys.argv[1], "w").write("\n".join(out))
print(f"typing ends at {END:.1f}s, {len(glyphs)} glyphs")
