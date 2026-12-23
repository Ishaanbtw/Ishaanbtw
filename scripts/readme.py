"""Writes README.md. Run once after changing links, copy or layout."""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S, G, MAIL = 'https://www.ishaan-gupta.in', 'https://github.com/Ishaanbtw', 'mailto:ishaangupta.888@gmail.com'
def pic(n, alt, size=''): return f'<picture><source media="(prefers-color-scheme: light)" srcset="img/{n}-light.svg"><img src="img/{n}-dark.svg" alt="{alt}" {size} align="top"></picture>'
src = lambda m, f: f'<source media="{m}" srcset="img/{f}.svg">'
wide = lambda n, alt: ('<picture>' + src('(max-width: 480px) and (prefers-color-scheme: light)', n + '-phone-light') + src('(max-width: 480px)', n + '-phone-dark') + src('(prefers-color-scheme: light)', n + '-wide-light')
 + f'<img src="img/{n}-wide-dark.svg" alt="{alt}" width="100%" align="top"></picture>')
STORY = wide('now', 'Career: 3 awards, then Onefinnet, now Product Designer at Cypherock. Next to it, my latest public commits.')
a = lambda h, x: f'<a href="{h}">{x}</a>'
tile = lambda n, alt, h: a(h, f'<img src="img/work-{n}-lit.svg" alt="{alt}" width="50%" align="top">')
PH, LT = '(max-width: 480px)', '(prefers-color-scheme: light)'
def btn(n, t, h, side='top'):   # sized as a share of the page, so buttons shrink and grow with the cards; phones get fixed sizes
    size = lambda f: float(re.search(r'width="([\d.]+)"', open(f'{ROOT}/img/{f}-dark.svg').read())[1])
    ph = lambda m, th: f'<source media="{m}" srcset="img/{n}-phone-{th}.svg" width="{round(size(n + "-phone"))}">'
    return (f'<a href="{h}" title="{t}"><picture>' + ph(PH + ' and ' + LT, 'light') + ph(PH, 'dark') + src(LT, n + '-light')
     + f'<img src="img/{n}-dark.svg" alt="{t}" width="{size(n) * 15.5 / 14 / 8.46:.2f}%" align="{side}"></picture></a>')   # 14 is the type size in the file, 15.5 the card titles
links = '\n'.join(btn(*x) for x in [('cta-site', 'ishaan-gupta.in', S, 'left'), ('cta-call', 'Book a call', 'https://cal.com/ishaanbtw/15min', 'left'),
 ('icon-resume', 'Resume', S + '/assets/resume/ishaan-gupta-resume.pdf'), ('icon-email', 'Email', MAIL), ('icon-linkedin', 'LinkedIn', 'https://www.linkedin.com/in/ishaangupta24')])
open(ROOT + '/README.md', 'w').write('\n\n'.join([
 '<p>' + a(S, wide('head', 'I’m Ishaan, a product designer who engineers.')) + '</p>', '<p align="right">' + links + '</p>',
 '<p>' + a(S + '/about', STORY)
 + a(G + '?tab=overview', wide('year', 'My GitHub contributions over the last year, as a green graph')) + a(S, wide('projects', 'Projects')) + tile('n45', 'N45 Design System: live Storybook, 751 icons', 'https://ishaanbtw.github.io/n45-storybook/') + tile('rive', 'Rive + Claude Setup: describe an animation, watch it play', G + '/Rive-Claude-Setup')
 + tile('site', 'Portfolio: the code behind ishaan-gupta.in', G + '/Portfolio') + tile('cards', 'Cypherock X0: cold wallet case study', S + '/cypherock-x0')
 + a(S + '/play', pic('bricks', 'A row of toy bricks', 'width="100%"')) + '</p>']) + '\n')
