"""Paints the lamp light behind the headline into art/. Run by hand after changing the look (needs numpy and cwebp).
Three layers: a steady haze and two uneven sets of rays that draw.py fades in and out against each other."""
import numpy as np, os, subprocess, struct, zlib, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.makedirs(ROOT + '/art', exist_ok=True)
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
def noise1(x, seed):   # smooth noise along a line, 0..1
    r = np.random.default_rng(seed).random(4096); i = np.floor(x).astype(int); f = smooth(x - i)
    return r[i % 4096] * (1 - f) + r[(i + 1) % 4096] * f
def noise2(x, y, seed):   # soft smoke, 0..1
    g = np.random.default_rng(seed).random((256, 256)); out, amp = 0, 0
    for k in range(4):
        X, Y = x * 2 ** k + k * 17, y * 2 ** k + k * 31; i, j = np.floor(X).astype(int), np.floor(Y).astype(int); f, q = smooth(X - i), smooth(Y - j); a = .5 ** k
        at = lambda I, J: g[J % 256, I % 256]
        out = out + a * ((at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - q) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * q); amp += a
    return out / amp
def paint(w, h, seed, kind, power):
    x, y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); u, v = (x - w / 2) / w, y / h
    half = .31 + .24 * v ** 1.5                          # the edge curves outward as it falls
    a = u / half; side = np.exp(-np.abs(a) ** 2.4 * 1.15) * smooth((.5 - np.abs(u)) / .10)
    reach = v * (1 + 1.5 * u * u + .30 * (noise1(u * 7 + 50, seed + 5) - .5))     # and the foot is an uneven arc, not a line
    fall = .36 * np.exp(-reach * 6) + .64 * np.clip(1 - reach, 0, 1) ** 1.7
    smoke = noise2(u * 5 + v * .8 + 20, v * 1.6 + 9, seed)
    if kind == 'haze': body = .62 + .76 * (smoke - .5) * 1.5
    else:
        ray = .72 * noise1(a * 2.3 + 40, seed + 1) + .28 * noise1(a * 5.5 + 90, seed + 2)   # follows the curve of the edges
        body = smooth((ray - .28) / .6) * (.55 + .9 * smoke)
    r = np.random.default_rng(seed + 9); al = np.clip(side * fall * body, 0, None) * smooth((1 - v) / .25) * power * 255
    al = al * (1 + .16 * r.normal(size=al.shape)) + (r.random(al.shape) - .5) * np.clip(al * 2, 0, 1)   # film grain, which also hides banding
    return np.clip(np.round(al), 0, 255).astype(np.uint8)
from concurrent.futures import ThreadPoolExecutor
pool = ThreadPoolExecutor(4)
def save(name, al, rgb, how=('-lossless', '-z', '6')): jobs.append(pool.submit(write, name, al, rgb, how))
jobs = []
def write(name, al, rgb, how):
    h, w = al.shape; px = np.zeros((h, w, 4), np.uint8); px[..., :3] = rgb; px[..., 3] = al
    raw = b''.join(b'\0' + row.tobytes() for row in px); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    with tempfile.NamedTemporaryFile(suffix='.png') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')); f.flush()
        subprocess.run(['cwebp', '-quiet', *how, f.name, '-o', f'{ROOT}/art/{name}.webp'], check=True)
for th, rgb, k in (('dark', (241, 241, 238), 1), ('light', (42, 41, 39), .42)):
    for n, w, h in (('wide', 846, 184), ('phone', 411, 198)):
        save(f'light-{n}-{th}-0', paint(w, h, 3, 'haze', .20 * k), rgb)
        save(f'light-{n}-{th}-1', paint(w, h, 21, 'rays', .20 * k * (1 if th == 'dark' else .7)), rgb)
        save(f'light-{n}-{th}-2', paint(w, h, 58, 'rays', .20 * k * (1 if th == 'dark' else .7)), rgb)

# The lamp's light on the cards below. Every card catches it differently: its own spot, angle and size.
# Two states per card (shadow with light on top, in one image); draw.py lets them take turns.
import json
#         height, row, two spots each: centre x, centre y, half width, half length (px), lean in degrees
CARDS = {'career': (225, 0, (330, -10, 70, 230, 24), (235, -20, 95, 200, 14)),     # a slanted shaft from the right
         'commits': (225, 0, (20, 0, 190, 120, -50), (90, -20, 230, 95, -20)),      # a low wash from the left corner
         'n45': (216, 1, (150, 80, 62, 330, -58), (260, 70, 74, 330, -50)),         # a long band across the icons
         'rive': (216, 1, (258, 135, 92, 74, 0), (180, 70, 120, 78, 30)),           # a small pool that follows the brick
         'site': (216, 2, (395, 60, 105, 190, 12), (190, 80, 82, 130, -8)),         # from the side, then over the phone
         'cards': (216, 2, (225, 90, 48, 260, 14), (345, 80, 58, 260, 20))}         # a thin blade moving over the cards
SHADE = np.array([5, 7, 10.])   # the page's own colour in deep shadow, so the cards belong to it
rims = {}
for k, (n, (h, row, *spots)) in enumerate(CARDS.items()):
    x, y = np.meshgrid(np.arange(411) + .5, np.arange(h) + .5); v = y / h; pic = h == 216
    for i, (cx, cy, rw, rl, lean) in enumerate(spots):
        t = np.radians(lean); dx, dy = x - cx, y - cy; p, q = dx * np.cos(t) + dy * np.sin(t), -dx * np.sin(t) + dy * np.cos(t)
        smoke = noise2(p / 95 + 20 + 7 * k, q / 210 + 9 + 3 * i, 31 + k)
        L = np.clip(np.exp(-((p / rw) ** 2 + (q / rl) ** 2) * .9) * (.5 + 1.05 * smoke), 0, 1)
        calm = 1 - smooth((v - .55) / .12) * smooth((330 - x) / 110) if pic else 1   # keep the pictures' own fade under the titles
        r = np.random.default_rng(10 * k + i)
        sh = (.64 if pic else .32) * (1 - L) * calm
        l = np.clip((.10, .10, .07)[row] * L * (1 + .13 * r.normal(size=L.shape)), 0, 1)
        al = l + sh * (1 - l); g = np.where(al > 0, l / np.maximum(al, 1e-6), 0)[..., None]
        save(f'fall-{n}-{i+1}', np.round(al * 255).astype(np.uint8), np.round(g * np.array([241, 241, 238.]) + (1 - g) * SHADE).astype(np.uint8), ('-q', '72', '-alpha_q', '90', '-m', '6'))
        rims[f'{n}-{i+1}'] = [round(float(u) * (.34, .17, .06)[row], 3) for u in L[4, np.linspace(0, 410, 13).astype(int)]]   # the lit top edge, weaker further from the lamp
json.dump(rims, open(ROOT + '/art/rims.json', 'w'))
for j in jobs: j.result()
