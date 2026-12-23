"""Writes README.md. Run once after changing links, copy or layout."""
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S, G, MAIL = 'https://www.ishaan-gupta.in', 'https://github.com/ishaaanbtw', 'mailto:ishaangupta.888@gmail.com'
def pic(n, alt, w): return f'<picture><source media="(prefers-color-scheme: light)" srcset="assets/{n}-light.svg"><img src="assets/{n}-dark.svg" alt="{alt}" {w} align="top"></picture>'
a = lambda h, x: f'<a href="{h}">{x}</a>'
tile = lambda n, alt, h, w: a(h, f'<img src="assets/tile-{n}.webp" alt="{alt}" width="{w}%" align="top">')
full = 'width="100%"'; half = 'width="50%"'
links = '\n'.join(a(h, pic('link-' + n, t, 'height="36"')) for n, t, h in [('site', 'ishaan-gupta.in', S), ('call', 'Book a call', 'https://cal.com/ishaanbtw/15min'), ('resume', 'Resume', S + '/assets/resume/ishaan-gupta-resume.pdf'), ('email', 'Email', MAIL), ('linkedin', 'LinkedIn', 'https://www.linkedin.com/in/ishaangupta24')])
open(ROOT + '/README.md', 'w').write('\n\n'.join([
 a(S, pic('hero', 'I’m Ishaan, a product designer who engineers. I ship the object, the app and the code behind it.', full)),
 '<p>\n' + links + '\n</p>',
 '<p>' + a(G + '?tab=repositories', pic('commits', 'My commits as toy bricks on a baseplate, one column per week for the last half year', full))
 + a(S + '/about', pic('career', 'Career. Cypherock, Product Designer, 2026 to now. Onefinnet, UI/UX Designer, 2024 to 25. 24hr Design Hackathon, 2nd Runner Up, 2023. CII Young Designer Awards, Winner, 2022. IDC School of Design, IIT Bombay, Merit Award, 2022. B.Des Interaction Design, UPES, 2020 to 24', half)) + a(G + '/Portfolio/commits', pic('log', 'My latest public commits', half))
 + tile('n45', 'N45 Design System: live Storybook, React Native, 751 icons', 'https://ishaaanbtw.github.io/n45-storybook/', 50) + tile('rive', 'Rive + Claude Setup: describe an animation, watch it play', G + '/Rive-Claude-Setup', 50)
 + '</p>']) + '\n')
