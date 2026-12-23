"""Saves my latest public commits to data/activity.json. Reads public repos only."""
import json, os, urllib.request, urllib.error, datetime as dt
OWNER = 'Ishaanbtw'
SKIP = {OWNER.lower()}   # this profile repo: its nightly refresh is not work
TZ = dt.timedelta(hours=5, minutes=30)
def get(path):
    h = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-refresh'}
    if os.environ.get('GH_TOKEN'): h['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com' + path, headers=h), timeout=30) as r: return json.load(r)
log = []
for r in get(f'/users/{OWNER}/repos?per_page=100&sort=pushed'):
    if r['fork'] or r['private'] or r['name'].lower() in SKIP: continue
    try: commits = get(f'/repos/{OWNER}/{r["name"]}/commits?author={OWNER}&per_page=5')
    except urllib.error.HTTPError as e:
        if e.code == 409: continue   # empty repository
        raise
    for c in commits:
        t = dt.datetime.fromisoformat(c['commit']['author']['date'].replace('Z', '+00:00')) + TZ
        log.append([t.isoformat()[:16], r['name'], c['sha'][:7], c['commit']['message'].split('\n')[0]])
log.sort(reverse=True)
if not log: raise SystemExit('No commits found; keeping the existing data.')
json.dump({'log': log[:5]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/activity.json'), 'w'), indent=1, ensure_ascii=False)
