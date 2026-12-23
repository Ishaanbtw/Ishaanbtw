"""Draws the page as dark and light SVGs. Latest commits come from data/activity.json.
Type is outlined because GitHub blocks web fonts inside images."""
import base64, io, json, os, random, datetime as dt
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A, RIMS = json.load(open(f'{ROOT}/data/activity.json')), json.load(open(f'{ROOT}/art/rims.json'))
b64 = lambda n: base64.b64encode(open(f'{ROOT}/art/{n}.webp', 'rb').read()).decode()
random.seed(24)
RED, YEL, BLU, GRN = '#e0392b', '#f6c417', '#1f74e0', '#24a148'
THEMES = {
 'dark': dict(t1='#f1f1ef', t2='#a9a8a5', t3='#8d8c89', card='#121211', line='#2b2b30', wire='#46464d', plate='#1a1a1e', stud='#232328', solid='#f1f1ef', on='#14100c', pill='#1b1b1f', add='#12261a', addt='#5fd38a', rem='#2b1614', remt='#ff8a7d'),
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
    open(f'{ROOT}/img/{name}-phone-{th}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{-int(-w*.9//1)}" height="{27+top}" viewBox="0 {-top/.9:.4f} {-int(-w*.9//1)/.9:.4f} {(27+top)/.9:.4f}" role="img" aria-label="{esc(label)}">{body}</svg>')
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
DROP = '@keyframes d{0%{opacity:0;transform:translateY(-62px);animation-timing-function:cubic-bezier(.5,0,.9,.6)}40%{opacity:1}66%{transform:none;animation-timing-function:ease-out}80%{transform:translateY(-3px);animation-timing-function:ease-in}94%,100%{transform:none}}.b{animation:d .5s both}'


for th, c in THEMES.items():
    # headline: a slim lamp under GitHub's own README line, a wide faint beam spilling from it, film grain and tiny stars
    def line(parts, x, y, size):
        o = ''
        for t, w, k in parts: p, x = path(t, x, y, size, w, k, track=-size * .02); o += f'<path fill="{c["t1"]}" d="{p}"/>'
        return o
    glow = '#f1f1ee' if th == 'dark' else '#e89a35'; BAR = 8
    def lit(n, w, h):   # the painted light (scripts/light.py): steady haze, plus two sets of rays taking turns
        img = lambda i, cl: f'<image class="{cl}" y="{BAR}" width="{w}" height="{h-BAR}" preserveAspectRatio="none" href="data:image/webp;base64,{base64.b64encode(open(f"{ROOT}/art/light-{n}-{th}-{i}.webp", "rb").read()).decode()}"/>'
        ends = ''.join(f'<stop offset="{t}" stop-color="{glow}" stop-opacity="{v*.9:.2f}"/>' for t, v in ((0, 0), (.1, .1), (.2, .55), (.31, .3), (.44, .95), (.52, 1), (.63, .45), (.76, .75), (.9, .12), (1, 0)))
        return (f'<defs><linearGradient id="u">{ends}</linearGradient></defs>' + img(0, 'h') + img(1, 'l1') + img(2, 'l2')
         + f'<rect x=".5" y=".5" width="{w-1}" height="{BAR-1}" rx="2.5" fill="{c["pill"]}" stroke="{c["line"]}"/><rect class="h" x="3" y="{BAR-1}" width="{w-6}" height="1" fill="url(#u)"/>')
    def stars(w, h, count, words):   # words: the box the text needs, kept clear
        ink, big = (c['t1'], 1) if th == 'dark' else ('#d07a10', 1.35)   # deep amber on white, a touch larger, or the twinkle is lost
        rnd, o, got = random.Random(7), '', []
        while len(got) < count:
            x, y = rnd.uniform(8, w - 8), 20 + (h - 32) * rnd.random() ** 1.4   # thicker towards the top
            if x < words[1] and words[0] < y < words[2] or any((x - p) ** 2 + (y - q) ** 2 < 320 for p, q in got): continue
            got.append((x, y)); i = len(got); t = f'animation-duration:{rnd.uniform(2.2, 5):.1f}s;animation-delay:-{rnd.uniform(0, 5):.1f}s'
            if i % 6 == 0:   # a few four-point sparkles that open and close
                r = rnd.uniform(2.6, 3.8) * big; q = r * .16
                o += f'<g transform="translate({x:.1f} {y:.1f})"><path class="p" style="{t}" d="M0 {-r:.1f}L{q:.2f} {-q:.2f}L{r:.1f} 0L{q:.2f} {q:.2f}L0 {r:.1f}L{-q:.2f} {q:.2f}L{-r:.1f} 0L{-q:.2f} {-q:.2f}z" fill="{ink}" opacity=".7"/></g>'
            else:
                a = rnd.uniform(.45, .95) * (1 - y / h * .4)
                o += f'<circle class="s" style="--o:{a:.2f};{t}" cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.45, .85)*big:.2f}" fill="{ink}" opacity="{a:.2f}"/>'
        return o
    def dust(w, h, count):   # specks floating through the light
        rnd, o = random.Random(4), ''
        for _ in range(count if th == 'dark' else count // 2):
            x, y, r = w * rnd.uniform(.2, .8), rnd.uniform(16, h * .42), rnd.uniform(.6, 1.15)
            o += f'<circle class="m" style="--x:{rnd.uniform(-26, 26):.0f}px;--y:{rnd.uniform(14, 40):.0f}px;--o:{.3/r:.2f};animation-duration:{rnd.uniform(8, 15):.1f}s;animation-delay:-{rnd.uniform(0, 15):.1f}s" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{glow}" opacity="0"/>'
        return o
    ALIVE = ('.l1{opacity:.75;animation:l 9s ease-in-out infinite}.l2{opacity:.45;animation:l 9s ease-in-out -4.5s infinite}.h{animation:h 7s ease-in-out infinite}@keyframes l{0%,100%{opacity:1}50%{opacity:.12}}@keyframes h{0%,100%{opacity:1}42%{opacity:.78}60%{opacity:.92}}'
     + '@keyframes s{0%,100%{opacity:var(--o)}50%{opacity:.06}}.s{animation:s 4s ease-in-out infinite}@keyframes p{0%,55%,100%{transform:scale(.25);opacity:.25}78%{transform:scale(1);opacity:1}}.p{animation:p 4s ease-in-out infinite}'
     + '@keyframes m{0%{transform:none;opacity:0}25%,70%{opacity:var(--o)}100%{transform:translate(var(--x),var(--y));opacity:0}}.m{animation:m 11s linear infinite}')
    end, said = [('engineers', 500, 'i'), ('.', 450, 's')], 'I’m Ishaan, a product designer who engineers.'
    save('head-wide', th, 846, 148, lit('wide', 846, 148) + dust(846, 148, 16) + stars(846, 148, 50, (84, 748, 142)) + line([('I’m Ishaan, a product designer who ', 450, 's')] + end, 0, 124, 36), said, ALIVE)
    save('head-phone', th, 411, 170, lit('phone', 411, 170) + dust(411, 170, 10) + stars(411, 170, 28, (68, 400, 164)) + line([('I’m Ishaan, a product', 450, 's')], 0, 104, 34) + line([('designer who ', 450, 's')] + end, 0, 146, 34), said, ALIVE)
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
    DIM, R = c['t3'], 411   # R: the width of a column
    drop = lambda x, y, i, b: f'<g transform="translate({x:.2f} {y})"><g class="b" style="animation-delay:{.15+i*.16:.2f}s">{b}</g></g>'
    # career: a brick timeline to scale. One stud is two months, from Jan 2022. The last brick grows with time
    now = dt.date.today(); DONE = -(-((now.year - 2022) * 12 + now.month) // 2); N2 = DONE + 3; V = R / N2
    words = T('Career', 0, 40, 14, DIM); left = f'<rect y="70" width="{R}" height="{2*V:.2f}" fill="{DIM}" opacity=".13"/>'
    left += ''.join(f'<circle cx="{(i+.5)*V:.1f}" cy="{70+(j+.5)*V:.1f}" r="{V*.26:.1f}" fill="{DIM}" opacity=".2"/>' for i in range(N2) for j in (0, 1))
    #        start, studs: awards in 2022, 2022, 2023; Onefinnet Jan 2024 to Nov 2025; Cypherock Dec 2025 to now
    for i, (x, n, col) in enumerate([(1, 2, YEL), (4, 2, YEL), (8, 2, YEL), (12, 11, RED), (23, DONE - 23, BLU)]):
        if col == BLU: left += f'<g transform="translate({(DONE-2)*V:.2f} 70)"><g class="a"><g class="g" style="--d:{2*V:.2f}px">{brick(2, 2, V, col)}</g></g></g>'   # slides out from behind: still growing
        left += drop(x * V, 70, i, brick(n, 2, V, col) + (f'<rect class="k" x="{(n-2)*V:.2f}" width="{2*V:.2f}" height="{2*V:.2f}" fill="#bcd8ff" opacity="0"/>' if col == BLU else ''))
    words += ''.join(T(str(y), (y - 2022) * 6 * V, 114, 12.5, DIM) for y in range(2022, now.year + 2) if (y - 2022) * 6 * V < R - 29)
    car = [('3 awards', '2022 – 23', 0), ('Onefinnet', 'UI/UX Designer', 12), ('Cypherock', 'Product Designer', 23)]
    for p, q, x in car: words += T(p, x * V, 177, 15.5, c['t1'], 450) + T(q, x * V, 197, 13.5, DIM)
    hx = 23 * V + width('Cypherock', 15.5, 450) + 13   # a pulsing dot: here now
    words += f'<circle class="r" cx="{hx:.1f}" cy="172" r="4" fill="{BLU}" opacity="0" style="transform-origin:{hx:.1f}px 172px"/><circle cx="{hx:.1f}" cy="172" r="4" fill="{BLU}"/>'
    LIVE = f'@keyframes a{{from{{opacity:0}}to{{opacity:1}}}}@keyframes g{{0%,14%{{transform:none}}52%,62%{{transform:translateX(var(--d))}}100%{{transform:none}}}}@keyframes k{{0%,100%{{opacity:0}}50%{{opacity:.5}}}}@keyframes r{{0%{{transform:none;opacity:.55}}70%,100%{{transform:scale(2.8);opacity:0}}}}.a{{animation:a .01s 1.5s both}}.g{{animation:g 6s cubic-bezier(.45,0,.55,1) 1.6s infinite}}.k{{animation:k 2s ease-in-out 1.6s infinite}}.r{{animation:r 2s ease-out 1.6s infinite}}'
    # latest commits: a 1 by 1 brick each, coloured by project, moving like Cypherock's, one after another
    com, HUE = A['log'][:3], {'Portfolio': BLU, 'Rive-Claude-Setup': RED, 'n45-storybook': YEL}
    # drawn like a git graph: every project has its own dotted line, branching off the one before it
    lanes = list(dict.fromkeys(r for _, r, _, _ in com)); X = lambda k: 8 + 28 * k; Y = lambda i: 84 + 49 * i; tx = max(44, X(len(lanes) - 1) + 22); used = []
    wire = f'M{X(0)} {Y(0)}V212'
    for k, r in enumerate(lanes[1:], 1): y = Y([q for _, q, _, _ in com].index(r)); wire += f'M{X(k-1)} {y-41}C{X(k-1)} {y-22} {X(k)} {y-34} {X(k)} {y-12}V212'
    says = T('Latest commits', 0, 40, 14, DIM)
    right = (f'<linearGradient id="dots" gradientUnits="userSpaceOnUse" x1="0" y1="{Y(2)}" x2="0" y2="208"><stop stop-color="{DIM}" stop-opacity=".75"/><stop offset="1" stop-color="{DIM}" stop-opacity="0"/></linearGradient>'
     + f'<path d="{wire}" fill="none" stroke="url(#dots)" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="0 6"/>')
    for i, (t, r, sha, m) in enumerate(com):
        x, y = X(lanes.index(r)) - 8, Y(i) - 14
        hue = next(q for q in (HUE.get(r, GRN), YEL, GRN, BLU, RED) if q not in used); used.append(hue); b = brick(1, 1, 16, hue)   # the project's colour, or a fresh one if a neighbour has it
        if i == 0: right += f'<g transform="translate({x} {y+6})"><g class="a"><g class="g" style="--d:16px">{b}</g></g></g>'   # only the newest commit keeps moving
        right += drop(x, y + 6, i + 3, b + ('<rect class="k" width="16" height="16" fill="#fff" opacity="0"/>' if i == 0 else ''))
        says += T(fit(m, 15.5, R - tx, 450), tx, y + 9, 15.5, c['t1'], 450) + T(f'{sha} · {r}, {nice(t)}', tx, y + 29, 13.5, DIM)
    say = 'Career: ' + '; '.join(f'{p}, {q}' for p, q, _ in car) + '. Latest commits: ' + '; '.join(f'{m}, {nice(t)}' for t, _, _, m in com)
    # two cards on the same grid as the project tiles; on phones they stack
    def fall(n, h):   # the lamp's light on one card: two states taking turns, each with a lit top edge
        o = ''
        for i in (1, 2):
            stops = ''.join(f'<stop offset="{k/12:.3f}" stop-color="#f1f1ee" stop-opacity="{v}"/>' for k, v in enumerate(RIMS[f'{n}-{i}']))
            o += (f'<g class="l{i}"><image width="411" height="{h}" preserveAspectRatio="none" href="data:image/webp;base64,{b64(f"fall-{n}-{i}")}"/>'
             + f'<linearGradient id="{n}{i}">{stops}</linearGradient><path d="M.5 9V8A7.500 7.500 0 0 1 8 .5H403A7.500 7.500 0 0 1 410.500 8V9" fill="none" stroke="url(#{n}{i})"/>' + '</g>')
        return f'<clipPath id="c{n}"><rect width="411" height="{h}" rx="8"/></clipPath><g clip-path="url(#c{n})">{o}</g>'
    # career and commits sit straight on the page; only the projects are cards. The lamp still shades the bricks
    shade = f'<clipPath id="bar"><rect y="70" width="{R}" height="{2*V:.2f}"/></clipPath><g clip-path="url(#bar)">{fall("career", 225)}</g>' if th == 'dark' else ''
    col = lambda x, y, things: f'<g transform="translate({x} {y})">{things}</g>'
    A1, A2 = left + shade + words, right + says
    save('now-wide', th, 846, 214, col(0, 11, A1) + col(435, 11, A2), say, DROP + LIVE + ALIVE)
    save('now-phone', th, 411, 432, col(0, 11, A1) + col(0, 229, A2), say, DROP + LIVE + ALIVE)
    # GitHub's green graph, its colours and layout, moved up. Phones show the last half year so the squares stay readable
    GREEN = ('#151b23', '#033a16', '#196c2e', '#2ea043', '#56d364') if th == 'dark' else ('#eff2f5', '#aceebb', '#4ac26b', '#2da44e', '#116329')
    day0, day1, busy = dt.date.fromisoformat(A['from']), dt.date.fromisoformat(A['to']), sorted(A['days'].values())
    level = lambda n: 0 if not n else 1 + sum(n > busy[len(busy) * q // 4] for q in (1, 2, 3))
    def graph(w, weeks, span):
        first = day0 + dt.timedelta(weeks=53 - weeks); pad, gut = 20, 34; u = (w - 2 * pad - gut + 3) / weeks; z = u * .78; top = 56 + 62
        o, total, last = '', 0, -9
        for i in range((day1 - first).days + 1):
            d = first + dt.timedelta(days=i); n = A['days'].get(str(d), 0); total += n; x = pad + gut + i // 7 * u
            o += f'<rect x="{x:.1f}" y="{top + i % 7 * u:.1f}" width="{z:.1f}" height="{z:.1f}" rx="{z*.2:.1f}" fill="{GREEN[level(n)]}"/>'
            if i % 7 == 0 and (d.day <= 7 or i == 0 and d.day <= 14) and i // 7 - last > 2 and i // 7 < weeks - 1: o += T(f'{d:%b}', x, top - 9, 12, c['t1']); last = i // 7
        for j, t in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')): o += T(t, pad, top + j * u + z * .5 + 4, 12, c['t1'])
        y = top + 7 * u + 18; x = w - pad - width('More', 12); o += T('More', x, y, 12, DIM)
        for g in GREEN[::-1]: x -= 15; o += f'<rect x="{x:.1f}" y="{y-10:.1f}" width="11" height="11" rx="2.2" fill="{g}"/>'
        o += T('Less', x - 6 - width('Less', 12), y, 12, DIM)
        h = y + 18; box = '#3d444d' if th == 'dark' else '#d1d9e0'
        text = f'{total} contributions in the last {span}'
        return f'<rect x=".5" y="{56+24.5}" width="{w-1}" height="{h-56-25:.1f}" rx="6" fill="none" stroke="{box}"/>' + T(text, 0, 56 + 11, 15.5, c['t1'], 450) + o, round(h), text
    for n, w, weeks, span in (('wide', 846, 53, 'year'), ('phone', 411, 27, 'six months')):
        o, h, text = graph(w, weeks, span); save('year-' + n, th, w, h, o, text)
    for n, w in (('wide', 846), ('phone', 411)): save('projects-' + n, th, w, 86, T('Projects', 0, 66, 14, DIM), 'Projects')
    if th == 'dark':   # the project pictures look the same in both themes, so one lit version each
        for n, x, p, q in (('n45', 0, 'N45 Design System', 'Live Storybook, 751 icons'), ('rive', 12, 'Rive + Claude Setup', 'Describe an animation, watch it play'),
                           ('site', 0, 'Portfolio', 'The code behind ishaan-gupta.in'), ('cards', 12, 'Cypherock X0', 'Cold wallet case study')):
            save('work-' + n, 'lit', 423, 240, f'<g transform="translate({x} 0)"><image width="411" height="216" href="data:image/webp;base64,{b64("tile-" + n)}"/>{fall(n, 216)}'
             + T(p, 24, 172, 15.5, '#f1f1ef', 450) + T(q, 24, 192, 13.5, '#a9a8a5') + '</g>', f'{p}: {q}', ALIVE)
    save('bricks', th, W, H + 22, f'<g transform="translate(0 16)">{pile}</g>', 'A row of toy bricks', DROP)
