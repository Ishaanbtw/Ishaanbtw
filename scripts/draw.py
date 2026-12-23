"""Draws the page as dark and light SVGs. Latest commits come from data/activity.json.
Type is outlined because GitHub blocks web fonts inside images."""
import io, json, os, random, datetime as dt
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A = json.load(open(f'{ROOT}/data/activity.json'))
random.seed(24)
RED, YEL, BLU, GRN = '#e0392b', '#f6c417', '#1f74e0', '#24a148'
THEMES = {
 'dark': dict(t1='#f1f1ef', t2='#a9a9ae', t3='#8b8b92', card='#121215', line='#2b2b30', wire='#46464d', plate='#1a1a1e', stud='#232328', solid='#f1f1ef', on='#14100c', pill='#1b1b1f', add='#12261a', addt='#5fd38a', rem='#2b1614', remt='#ff8a7d'),
 'light': dict(t1='#14100c', t2='#57524a', t3='#716e63', card='#fdfcf9', line='#e0dcd3', wire='#c9c4b9', plate='#f1eee7', stud='#e6e2d8', solid='#14100c', on='#fdfcf9', pill='#f8f7f3', add='#e3f4e8', addt='#146c2e', rem='#fbe7e4', remt='#a82318')}
SRC = {'s': 'Geist-Variable', 'i': 'Geist-Italic-Variable', 'm': 'GeistMono-Variable'}
_f = {}
def font(w, k):
    if (w, k) not in _f:
        f = instantiateVariableFont(TTFont(f'{ROOT}/fonts/{SRC[k]}.woff2'), {'wght': w}); f.flavor = None
        b = io.BytesIO(); f.save(b); _f[w, k] = f, f.getGlyphSet(), hb.Font(hb.Face(b.getvalue()))
    return _f[w, k]
def path(s, x, y, size, w=400, k='s', track=0):
    f, gs, h = font(w, k); q = size / f['head'].unitsPerEm
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(h, b, {'liga': k != 'm'})
    pen = SVGPathPen(gs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        gs[f.getGlyphName(i.codepoint)].draw(TransformPen(pen, (q, 0, 0, -q, x, y))); x += p.x_advance * q + track
    return pen.getCommands(), x
def width(s, size, w=400, k='s'): return path(s, 0, 0, size, w, k)[1]
def T(s, x, y, size, fill, w=400, k='s', track=0, end=False):
    if end: x -= width(s, size, w, k)
    return f'<path fill="{fill}" d="{path(s, x, y, size, w, k, track)[0]}"/>'
def fit(s, size, room, w=400, k='s'):
    if width(s, size, w, k) <= room: return s
    while width(s + '…', size, w, k) > room: s = s[:-1].rstrip(' ,.:')
    return s + '…'
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
def save(name, th, w, h, body, label, css=''):
    open(f'{ROOT}/img/{name}-{th}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">' + (f'<style>{css}{STILL}</style>' if css else '') + body + '</svg>')
def brick(cols, rows, u, col):
    w, h, r = cols * u, rows * u, u * .275; o = f'<path fill="{col}" d="M0 0h{w:.2f}v{h:.2f}H0z"/><path fill="#fff" opacity=".26" d="M0 0h{w:.2f}v{u*.12:.2f}H{u*.1:.2f}V{h:.2f}H0z"/><path opacity=".18" d="M0 {h:.2f}v{-u*.17:.2f}h{w-u*.13:.2f}V0h{u*.13:.2f}v{h:.2f}z"/>'
    for i in range(cols):
        for j in range(rows):
            x, y = (i + .5) * u, (j + .5) * u
            o += f'<circle cx="{x+u*.05:.2f}" cy="{y+u*.09:.2f}" r="{r*1.06:.2f}" opacity=".22"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}"/><path d="M{x-r*.82:.2f} {y-r*.15:.2f}a{r*.84:.2f} {r*.84:.2f} 0 0 1 {r*.97:.2f} {-r*.67:.2f}" stroke="#fff" stroke-opacity=".42" stroke-width="{u*.055:.2f}" fill="none" stroke-linecap="round"/>'
    return o
W = 846
nice = lambda t: (lambda d: f'{d.day} {d:%b}')(dt.date.fromisoformat(t[:10]))
# a thin pile of bricks, the same colours as the foot of my portfolio
U, N = 11.75, 72; rows, below = [], [True] * N
for keep in (1, .6, .34):
    row, x, last = [], 0, None
    while x < N:
        n = min(random.choice([1, 2, 2, 3, 3, 4, 4, 5]), N - x)
        if random.random() < keep and sum(below[x:x + n]) * 2 >= n: last = random.choice([q for q in (BLU, YEL, RED) if q != last]); row.append((x, n, last))
        x += n
    rows.append(row); below = [any(p <= i < p + n for p, n, _ in row) for i in range(N)]
H = 58; pile = ''
for l, row in enumerate(rows):
    for x, n, q in row: pile += f'<g transform="translate({x*U:.2f} {H-(l+1)*U:.2f})"><g class="b" style="animation-delay:{.2+l*.3+random.random()*.4:.2f}s">{brick(n, 1, U, q)}</g></g>'
DROP = '@keyframes d{0%{transform:translateY(-62px);animation-timing-function:cubic-bezier(.5,0,.9,.6)}66%{transform:none;animation-timing-function:ease-out}80%{transform:translateY(-3px);animation-timing-function:ease-in}94%,100%{transform:none}}.b{animation:d .5s both}'

for th, c in THEMES.items():
    d, x = path('I’m Ishaan, a product designer who ', 0, 28, 30, 450, track=-.6)
    d2, x2 = path('engineers', x, 28, 30, 500, 'i', -.6); d3, x3 = path('.', x2 + .6, 28, 30, 450)
    save('hero', th, round(x3 + 2), 60, f'<path fill="{c["t1"]}" d="{d}{d2}{d3}"/>', 'I’m Ishaan, a product designer who engineers.')
    for n, s, kind in [('site', 'ishaan-gupta.in', 'solid'), ('call', 'Book a call', 'pill'), ('resume', 'Resume', ''), ('email', 'Email', ''), ('linkedin', 'LinkedIn', '')]:
        px = 14 if kind else 9; d, e = path(s, px, 20, 14, 500 if kind else 400); w = round(e + px + (16 if n == 'site' else 0), 1)
        f = c['on'] if kind == 'solid' else c['t1'] if kind else c['t2']
        r = f'<rect x=".5" y=".5" width="{w-1}" height="29" rx="14.5" fill="{c[kind]}" stroke="{c["line"] if kind == "pill" else c["solid"]}"/>' if kind else ''
        if n == 'site': r += f'<path d="M{e+8:.1f} 18.500l6.500-6.500m-5.200 0h5.200v5.200" fill="none" stroke="{f}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        save(f'link-{n}', th, w + (8 if kind else 6), 30, r + f'<path fill="{f}" d="{d}"/>', s)
    def lines(title, items, w, room):
        b = T(title, 0, 23, 14, c['t3'])
        for i, (p, q) in enumerate(items):
            y = 57 + i * 32; p = fit(p, 15, room - width(q, 14) - 10, 450)
            b += T(p, 0, y, 15, c['t1'], 450) + T(q, width(p, 15, 450) + 10, y, 14, c['t3'])
        return w, 169, b
    car = [('Cypherock', 'Product Designer, now'), ('Onefinnet', 'UI/UX Designer, 2024 – 25'), ('3 design awards', 'CII, IIT Bombay, Doon University')]
    w, h, b = lines('Career', car, 423, 405); save('career', th, w, h, b, 'Career: ' + '; '.join(f'{p}, {q}' for p, q in car))
    com = [(m, nice(t)) for t, _, _, m in A['log'][:3]]
    w, h, b = lines('Latest commits', com, 423, 415); save('commits', th, w, h, b, 'Latest commits: ' + '; '.join(f'{p}, {q}' for p, q in com))
    save('bricks', th, W, H + 22, f'<g transform="translate(0 16)">{pile}</g>', 'A row of toy bricks', DROP)
