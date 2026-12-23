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
def button(name, th, w, body, label, top=0):   # plus a smaller one for phones, where the right group drops to a second row
    save(name, th, w, 30, body, label)
    open(f'{ROOT}/img/{name}-phone-{th}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*.9:.1f}" height="{27+top}" viewBox="0 {-top/.9:.2f} {w} {(27+top)/.9:.2f}" role="img" aria-label="{esc(label)}">{body}</svg>')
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
    for n, s, kind in [('site', 'ishaan-gupta.in', 'solid'), ('call', 'Book a call', 'pill')]:
        px = 14 if kind else 9; d, e = path(s, px, 20, 14, 500 if kind else 400); w = round(e + px + (16 if n == 'site' else 0), 1)
        f = c['on'] if kind == 'solid' else c['t1'] if kind else c['t2']
        r = f'<rect x=".5" y=".5" width="{w-1}" height="29" rx="14.5" fill="{c[kind]}" stroke="{c["line"] if kind == "pill" else c["solid"]}"/>' if kind else ''
        if n == 'site': r += f'<path d="M{e+8:.1f} 18.500l6.500-6.500m-5.200 0h5.200v5.200" fill="none" stroke="{f}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        button(f'cta-{n}', th, w, r + f'<path fill="{f}" d="{d}"/>', s)
    for n, label, g in [
        ('resume', 'Resume', '<path d="M11.5 8.5h5l3 3v9.5h-8zM16.5 8.5v3h3M13.5 15h4M13.5 18h4"/>'),
        ('email', 'Email', '<rect x="8.5" y="10" width="14" height="10.5" rx="2"/><path d="M9 11.5l6.5 4.8 6.5-4.8"/>'),
        ('linkedin', 'LinkedIn', f'<path d="M11 14v6.5M14.8 20.5V14M14.8 17c0-1.9 1.1-3 2.700-3s2.5 1.1 2.5 3v3.5"/><circle cx="11" cy="10.6" r="1.1" fill="{c["t1"]}" stroke="none"/>')]:
        d, e = path(label, 28, 20, 14, 500); w = round(e + 14, 1) if n == 'resume' else 31   # only the resume needs its name
        button(f'icon-{n}', th, w + (0 if n == 'linkedin' else 5), f'<rect x=".5" y=".5" width="{w-1}" height="29" rx="14.5" fill="{c["pill"]}" stroke="{c["line"]}"/><g fill="none" stroke="{c["t1"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{g}</g>' + (f'<path fill="{c["t1"]}" d="{d}"/>' if n == 'resume' else ''), label, 14)
    DIM, R = c['t3'], 367   # R: the width of each half of the panel
    drop = lambda x, y, i, b: f'<g transform="translate({x:.2f} {y})"><g class="b" style="animation-delay:{.15+i*.16:.2f}s">{b}</g></g>'
    # career: a brick timeline to scale. One stud is two months, from Jan 2022. The last brick grows with time
    now = dt.date.today(); DONE = -(-((now.year - 2022) * 12 + now.month) // 2); N2 = DONE + 3; V = R / N2
    left = T('Career', 0, 40, 14, DIM) + f'<rect y="70" width="{R}" height="{2*V:.2f}" fill="{DIM}" opacity=".13"/>'
    left += ''.join(f'<circle cx="{(i+.5)*V:.1f}" cy="{70+(j+.5)*V:.1f}" r="{V*.26:.1f}" fill="{DIM}" opacity=".2"/>' for i in range(N2) for j in (0, 1))
    #        start, studs: awards in 2022, 2022, 2023; Onefinnet Jan 2024 to Nov 2025; Cypherock Dec 2025 to now
    for i, (x, n, col) in enumerate([(1, 2, YEL), (4, 2, YEL), (8, 2, YEL), (12, 11, RED), (23, DONE - 23, BLU)]):
        if col == BLU: left += f'<g transform="translate({(DONE-2)*V:.2f} 70)"><g class="a"><g class="g" style="--d:{2*V:.2f}px">{brick(2, 2, V, col)}</g></g></g>'   # slides out from behind: still growing
        left += drop(x * V, 70, i, brick(n, 2, V, col) + (f'<rect class="k" x="{(n-2)*V:.2f}" width="{2*V:.2f}" height="{2*V:.2f}" fill="#bcd8ff" opacity="0"/>' if col == BLU else ''))
    left += ''.join(T(str(y), (y - 2022) * 6 * V, 114, 12.5, DIM) for y in range(2022, now.year + 2) if (y - 2022) * 6 * V < R - 29)
    car = [('3 awards', '2022 – 23', 0), ('Onefinnet', 'UI/UX Designer', 12), ('Cypherock', 'Product Designer', 23)]
    for p, q, x in car: left += T(p, x * V, 177, 15.5, c['t1'], 450) + T(q, x * V, 197, 13.5, DIM)
    hx = 23 * V + width('Cypherock', 15.5, 450) + 13   # a pulsing dot: here now
    left += f'<circle class="r" cx="{hx:.1f}" cy="172" r="4" fill="{BLU}" opacity="0" style="transform-origin:{hx:.1f}px 172px"/><circle cx="{hx:.1f}" cy="172" r="4" fill="{BLU}"/>'
    LIVE = f'@keyframes a{{from{{opacity:0}}to{{opacity:1}}}}@keyframes g{{0%,14%{{transform:none}}52%,62%{{transform:translateX(var(--d))}}100%{{transform:none}}}}@keyframes k{{0%,100%{{opacity:0}}50%{{opacity:.5}}}}@keyframes r{{0%{{transform:none;opacity:.55}}70%,100%{{transform:scale(2.8);opacity:0}}}}.a{{animation:a .01s 1.5s both}}.g{{animation:g 6s cubic-bezier(.45,0,.55,1) 1.6s infinite}}.k{{animation:k 2s ease-in-out 1.6s infinite}}.r{{animation:r 2s ease-out 1.6s infinite}}'
    # latest commits: a 1 by 1 brick each, coloured by project, moving like Cypherock's, one after another
    com, HUE = A['log'][:3], {'Portfolio': BLU, 'Rive-Claude-Setup': RED, 'n45-storybook': YEL}
    right = T('Latest commits', 0, 40, 14, DIM)
    for i, (t, r, _, m) in enumerate(com):
        y = 70 + i * 49
        b, w = brick(1, 1, 16, HUE.get(r, GRN)), 1.6 + i * .35
        right += f'<g transform="translate(0 {y+6})"><g class="a"><g class="g" style="--d:16px;animation-delay:{w:.2f}s">{b}</g></g></g>'
        right += drop(0, y + 6, i + 3, b + f'<rect class="k" width="16" height="16" fill="#fff" opacity="0" style="animation-delay:{w:.2f}s"/>') + T(fit(m, 15.5, R - 42, 450), 42, y + 9, 15.5, c['t1'], 450) + T(f'{r}, {nice(t)}', 42, y + 29, 13.5, DIM)
    say = 'Career: ' + '; '.join(f'{p}, {q}' for p, q, _ in car) + '. Latest commits: ' + '; '.join(f'{m}, {nice(t)}' for t, _, _, m in com)
    panel = lambda w, h, x: f'<g transform="translate(0 24)"><rect width="{w}" height="{h}" rx="8" fill="{c["t1"]}" opacity=".05"/>{x}</g>'
    cut = lambda p: f'<path d="{p}" stroke="{c["t1"]}" stroke-opacity=".1"/>'
    save('panel-wide', th, 846, 273, panel(846, 225, f'<g transform="translate(28 0)">{left}</g>' + cut('M423.5 28V197') + f'<g transform="translate(451 0)">{right}</g>'), say, DROP + LIVE)
    save('panel-phone', th, 423, 490, panel(423, 446, f'<g transform="translate(28 0)">{left}</g>' + cut('M28 221.5H395') + f'<g transform="translate(28 221)">{right}</g>'), say, DROP + LIVE)
    save('bricks', th, W, H + 22, f'<g transform="translate(0 16)">{pile}</g>', 'A row of toy bricks', DROP)
