"""Draws every live card as a dark and a light SVG from data/activity.json.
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
    open(f'{ROOT}/assets/{name}-{th}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">' + (f'<style>{css}{STILL}</style>' if css else '') + body + '</svg>')
def panel(c, x, y, w, h): return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="6" fill="{c["card"]}" stroke="{c["line"]}"/>'
def brick(cols, rows, u, col):
    w, h, r = cols * u, rows * u, u * .275; o = f'<path fill="{col}" d="M0 0h{w:.2f}v{h:.2f}H0z"/><path fill="#fff" opacity=".26" d="M0 0h{w:.2f}v{u*.12:.2f}H{u*.1:.2f}V{h:.2f}H0z"/><path opacity=".18" d="M0 {h:.2f}v{-u*.17:.2f}h{w-u*.13:.2f}V0h{u*.13:.2f}v{h:.2f}z"/>'
    for i in range(cols):
        for j in range(rows):
            x, y = (i + .5) * u, (j + .5) * u
            o += f'<circle cx="{x+u*.05:.2f}" cy="{y+u*.09:.2f}" r="{r*1.06:.2f}" opacity=".22"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}"/><path d="M{x-r*.82:.2f} {y-r*.15:.2f}a{r*.84:.2f} {r*.84:.2f} 0 0 1 {r*.97:.2f} {-r*.67:.2f}" stroke="#fff" stroke-opacity=".42" stroke-width="{u*.055:.2f}" fill="none" stroke-linecap="round"/>'
    return o
W, L = 846, 417
days = {dt.date.fromisoformat(k): v for k, v in A['days'].items()}
total = sum(days.values()); today = dt.date.fromisoformat(A['updated'])
lvl = lambda n: 0 if n < 5 else 1 if n < 10 else 2
nice = lambda d: f'{d.day} {d:%b}'
run = best = 0; prev = None
for d in sorted(days): run = run + 1 if prev and (d - prev).days == 1 else 1; best = max(best, run); prev = d
top = max(days, key=lambda d: days[d]); first = min(days)

for th, c in THEMES.items():
    # ------------------------------------------------ hero
    b = T('I’m Ishaan, a product designer', 0, 42, 44, c['t1'], 450, track=-1)
    d, x = path('who ', 0, 92, 44, 450, track=-1); b += f'<path fill="{c["t1"]}" d="{d}"/>' + T('engineers', x, 92, 44, c['t1'], 500, 'i', -1)
    b += T('.', path('engineers', x, 92, 44, 500, 'i', -1)[1] + 1, 92, 44, c['t1'], 450)
    b += T('I ship the object, the app and the code behind it.', 0, 130, 18, c['t2'])
    save('hero', th, W, 146, b, 'I’m Ishaan, a product designer who engineers.')

    # ------------------------------------------------ links
    for n, s, kind in [('site', 'ishaan-gupta.in', 'solid'), ('call', 'Book a call', 'pill'), ('resume', 'Resume', ''), ('email', 'Email', ''), ('linkedin', 'LinkedIn', '')]:
        px = 16 if kind else 10; d, e = path(s, px, 23.5, 15.5, 500 if kind else 400); w = round(e + px + (18 if n == 'site' else 0), 1)
        f = c['on'] if kind == 'solid' else c['t1'] if kind else c['t2']
        r = f'<rect x=".5" y=".5" width="{w-1}" height="35" rx="17.5" fill="{c[kind]}" stroke="{c["line"] if kind == "pill" else c["solid"]}"/>' if kind else ''
        if n == 'site': r += f'<path d="M{e+9:.1f} 22.5l7.500-7.500m-6 0h6v6" fill="none" stroke="{f}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        save(f'link-{n}', th, w, 36, r + f'<path fill="{f}" d="{d}"/>', s)

    # ------------------------------------------------ commits, built on a baseplate
    H, U, N, gx, gy = 306, 22, 26, 62, 92
    b = panel(c, 0, 0, W, H) + T(f'{total} commits, brick by brick', 24, 42, 23, c['t1'], 500, track=-.3) + T('Mostly ' + ', '.join(list(A['langs'])[:2]) + ' and ' + list(A['langs'])[2], 822, 41, 14.5, c['t3'], end=True)
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 7 * (N - 1))
    b += f'<rect x="{gx}" y="{gy}" width="{N*U}" height="{7*U}" rx="3" fill="{c["plate"]}"/>'
    b += '<g fill="%s">' % c['stud'] + ''.join(f'<circle cx="{gx+(i+.5)*U}" cy="{gy+(j+.5)*U}" r="6"/>' for i in range(N) for j in range(7)) + '</g>'
    for j, s in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')): b += T(s, 24, gy + j * U + 15.5, 13, c['t3'])
    last = None
    for i in range(N):
        d0 = start + dt.timedelta(days=7 * i)
        if d0.month != last and (d0.day <= 7 or i == 0) and not (i == 0 and d0.day > 21): b += T(f'{d0:%b}', gx + i * U + 2, gy - 9, 13, c['t3'])
        last = d0.month; j = 0
        while j < 7:
            n = days.get(d0 + dt.timedelta(days=j), 0)
            if not n: j += 1; continue
            k = j
            while k < 7 and days.get(d0 + dt.timedelta(days=k), 0) and lvl(days[d0 + dt.timedelta(days=k)]) == lvl(n): k += 1
            b += f'<g transform="translate({gx+i*U} {gy+j*U})"><g class="b" style="animation-delay:{.2+i*.055+(6-k)*.05:.2f}s">{brick(1, k-j, U, [BLU, YEL, RED][lvl(n)])}</g></g>'; j = k
    x = gx
    for col, s in ((BLU, '1–4 a day'), (YEL, '5–9'), (RED, '10 or more')):
        b += f'<g transform="translate({x} 264)">{brick(1, 1, 16, col)}</g>' + T(s, x + 23, 276.5, 14, c['t2']); x += 23 + width(s, 14) + 22
    for i, (v, s) in enumerate([(str(len(days)), f'days building since {first:%b}'), (str(days[top]), f'on the biggest day, {nice(top)}'), (str(best), 'days in a row, best run')]):
        y = 112 + i * 66; b += T(v, 662, y, 32, c['t1'], 500, track=-.5) + T(s, 662, y + 22, 13.5, c['t2'])
    save('commits', th, W, H, b, f'{total} commits on {len(days)} days since {first:%B}. Biggest day: {days[top]} commits on {nice(top)}. Longest run: {best} days.',
         '@keyframes d{0%{transform:translateY(-300px);opacity:0;animation-timing-function:cubic-bezier(.5,0,.9,.6)}12%{opacity:1}66%{transform:none;animation-timing-function:ease-out}80%{transform:translateY(-5px);animation-timing-function:ease-in}94%,100%{transform:none}}.b{animation:d .6s both}')

    # ------------------------------------------------ career as a git graph
    H = 364; b = panel(c, 0, 12, L, H - 12) + T('Career', 24, 47, 18, c['t1'], 500)
    rows = [('Cypherock', 'Product Designer, 2026 – now', 0, GRN), ('Onefinnet', 'UI/UX Designer, 2024 – 25', 0, c['t3']), ('24hr Design Hackathon', '2nd Runner Up, 2023', 1, c['t3']), ('CII Young Designer Awards', 'Winner, 2022', 1, c['t3']), ('IDC School of Design, IIT Bombay', 'Merit Award, 2022', 1, c['t3']), ('B.Des Interaction Design', 'UPES, 2020 – 24', 0, c['t3'])]
    Y = [80 + i * 49 for i in range(6)]; m, r = 32, 54
    b += f'<path d="M{m} {Y[0]}V{Y[5]}" stroke="{c["wire"]}" stroke-width="2"/><path d="M{m} {Y[5]-6}C{m} {Y[4]+20} {r} {Y[4]+28} {r} {Y[4]}V{Y[2]}C{r} {Y[2]-28} {m} {Y[1]+28} {m} {Y[1]+6}" stroke="{c["wire"]}" stroke-width="2" fill="none"/>'
    for (t, s, br, q), y in zip(rows, Y):
        b += f'<circle cx="{r if br else m}" cy="{y}" r="6.500" fill="{q}" stroke="{c["card"]}" stroke-width="3"/>' + T(t, 78, y + 1, 16, c['t1'], 500) + T(s, 78, y + 20, 14, c['t3'])
    x = 78 + width('Cypherock', 16, 500) + 10
    b += f'<rect x="{x:.1f}" y="{Y[0]-12}" width="46" height="18" rx="9" fill="{c["add"]}"/>' + T('HEAD', x + 8.5, Y[0] + 1.200, 11.5, c['addt'], 500, 'm')
    save('career', th, 423, H, b, 'Career: Cypherock, Product Designer, 2026 to now. Onefinnet, UI/UX Designer, 2024 to 25. 24hr Design Hackathon, 2nd Runner Up, 2023. CII Young Designer Awards, Winner, 2022. IDC School of Design, IIT Bombay, Merit Award, 2022. B.Des Interaction Design, UPES, 2020 to 24')

    # ------------------------------------------------ latest public commits
    b = panel(c, 6, 12, L, H - 12) + T('Latest commits', 30, 47, 18, c['t1'], 500)
    for i, (t, repo, sha, msg) in enumerate(A['log'][:5]):
        y = 80 + i * 58.8
        if i: b += f'<path d="M30 {y-22:.1f}H399" stroke="{c["line"]}"/>'
        b += T(fit(msg, 16, 369, 450), 30, y + 1, 16, c['t1'], 450); dd = dt.date.fromisoformat(t[:10])
        b += T(sha, 30, y + 21, 13.5, c['t3'], 400, 'm') + T(repo, 98, y + 21, 14, c['t3']) + T(nice(dd), 399, y + 21, 14, c['t3'], end=True)
    save('log', th, 423, H, b, 'Latest public commits: ' + '; '.join(f'{m} ({r})' for _, r, _, m in A['log'][:5]))
print('drawn')
