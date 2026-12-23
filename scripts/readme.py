"""Writes README.md. Run once after changing links, copy or layout."""
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S, G, MAIL = 'https://www.ishaan-gupta.in', 'https://github.com/Ishaanbtw', 'mailto:ishaangupta.888@gmail.com'
def pic(n, alt, size=''): return f'<picture><source media="(prefers-color-scheme: light)" srcset="img/{n}-light.svg"><img src="img/{n}-dark.svg" alt="{alt}" {size} align="top"></picture>'
a = lambda h, x: f'<a href="{h}">{x}</a>'
tile = lambda n, alt, h: a(h, f'<img src="img/work-{n}.webp" alt="{alt}" width="50%" align="top">')
links = '\n'.join(a(h, pic('link-' + n, t, 'height="30"')) for n, t, h in [('site', 'ishaan-gupta.in', S), ('call', 'Book a call', 'https://cal.com/ishaanbtw/15min'), ('resume', 'Resume', S + '/assets/resume/ishaan-gupta-resume.pdf'), ('email', 'Email', MAIL), ('linkedin', 'LinkedIn', 'https://www.linkedin.com/in/ishaangupta24')])
open(ROOT + '/README.md', 'w').write('\n\n'.join([
 '<p>' + a(S, pic('hero', 'I’m Ishaan, a product designer who engineers.')) + '<br>\n' + links + '</p>',
 '<p>' + a(S + '/about', pic('career', 'Career. Cypherock, Product Designer, now. Onefinnet, UI/UX Designer, 2024 to 25. 3 design awards: CII, IIT Bombay, Doon University')) + a(G + '?tab=repositories', pic('commits', 'My latest public commits'))
 + tile('n45', 'N45 Design System: live Storybook, 751 icons', 'https://ishaanbtw.github.io/n45-storybook/') + tile('rive', 'Rive + Claude Setup: describe an animation, watch it play', G + '/Rive-Claude-Setup')
 + tile('site', 'Portfolio: the code behind ishaan-gupta.in', G + '/Portfolio') + tile('x0', 'Cypherock X0: case study, a cold wallet app', S + '/cypherock-x0')
 + a(S + '/play', pic('bricks', 'A row of toy bricks', 'width="100%"')) + '</p>']) + '\n')
