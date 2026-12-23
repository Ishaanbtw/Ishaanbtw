"""Writes README.md. Run once after changing links, copy or layout."""
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S, G, MAIL = 'https://www.ishaan-gupta.in', 'https://github.com/Ishaanbtw', 'mailto:ishaangupta.888@gmail.com'
def pic(n, alt, size=''): return f'<picture><source media="(prefers-color-scheme: light)" srcset="img/{n}-light.svg"><img src="img/{n}-dark.svg" alt="{alt}" {size} align="top"></picture>'
src = lambda m, f: f'<source media="{m}" srcset="img/{f}.svg">'
wide = lambda n, alt: ('<picture>' + src('(max-width: 480px) and (prefers-color-scheme: light)', n + '-phone-light') + src('(max-width: 480px)', n + '-phone-dark') + src('(prefers-color-scheme: light)', n + '-wide-light')
 + f'<img src="img/{n}-wide-dark.svg" alt="{alt}" width="100%" align="top"></picture>')
STORY = wide('cards', 'Career: 3 awards, then Onefinnet, now Product Designer at Cypherock. Next to it, my latest public commits.')
a = lambda h, x: f'<a href="{h}">{x}</a>'
tile = lambda n, alt, h: a(h, f'<img src="img/work-{n}.webp" alt="{alt}" width="50%" align="top">')
PH, LT = '(max-width: 480px)', '(prefers-color-scheme: light)'
btn = lambda n, t, h, side='top': f'<a href="{h}" title="{t}"><picture>' + src(PH + ' and ' + LT, n + '-phone-light') + src(PH, n + '-phone-dark') + src(LT, n + '-light') + f'<img src="img/{n}-dark.svg" alt="{t}" align="{side}"></picture></a>'
links = '\n'.join(btn(*x) for x in [('cta-site', 'ishaan-gupta.in', S, 'left'), ('cta-call', 'Book a call', 'https://cal.com/ishaanbtw/15min', 'left'),
 ('icon-resume', 'Resume', S + '/assets/resume/ishaan-gupta-resume.pdf'), ('icon-email', 'Email', MAIL), ('icon-linkedin', 'LinkedIn', 'https://www.linkedin.com/in/ishaangupta24')])
open(ROOT + '/README.md', 'w').write('\n\n'.join([
 '<p>' + a(S, wide('banner', 'I’m Ishaan, a product designer who engineers.')) + '</p>', '<p align="right">' + links + '</p>',
 '<p>' + a(S + '/about', STORY)
 + tile('n45', 'N45 Design System: live Storybook, 751 icons', 'https://ishaanbtw.github.io/n45-storybook/') + tile('rive', 'Rive + Claude Setup: describe an animation, watch it play', G + '/Rive-Claude-Setup')
 + tile('site', 'Portfolio: the code behind ishaan-gupta.in', G + '/Portfolio') + tile('cards', 'Cypherock X0: cold wallet case study', S + '/cypherock-x0')
 + a(S + '/play', pic('bricks', 'A row of toy bricks', 'width="100%"')) + '</p>']) + '\n')
