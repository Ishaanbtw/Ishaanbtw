"""Saves my latest public commits and daily activity to data/activity.json. Reads public repos only."""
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
# activity per day for the green graph: GitHub's own calendar, plus any linked commits it has not counted yet
end = (dt.datetime.now(dt.timezone.utc) + TZ).date(); start = end - dt.timedelta(days=364 + (end.weekday() + 1) % 7)
mine, theirs = {}, {}
for r in get(f'/users/{OWNER}/repos?per_page=100'):
    if r['fork'] or r['private']: continue
    for page in range(1, 11):
        try: commits = get(f'/repos/{OWNER}/{r["name"]}/commits?author={OWNER}&since={start - dt.timedelta(days=1)}T00:00:00Z&per_page=100&page={page}')
        except urllib.error.HTTPError as e:
            if e.code == 409: break
            raise
        for c in commits:
            d = str((dt.datetime.fromisoformat(c['commit']['author']['date'].replace('Z', '+00:00')) + TZ).date()); mine[d] = mine.get(d, 0) + 1
        if len(commits) < 100: break
if os.environ.get('GH_TOKEN'):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' % OWNER
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'User-Agent': 'profile-refresh'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: weeks = json.load(r)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
        theirs = {d['date']: d['contributionCount'] for w in weeks for d in w['contributionDays']}
    except (OSError, KeyError, TypeError) as e: print('Calendar not available, using commits only:', e)
days = {d: max(mine.get(d, 0), theirs.get(d, 0)) for d in sorted({*mine, *theirs}) if str(start) <= d <= str(end)}   # the larger of the two, so nothing counts twice
json.dump({'log': log[:5], 'from': str(start), 'to': str(end), 'days': {d: n for d, n in days.items() if n}}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/activity.json'), 'w'), indent=1, ensure_ascii=False)
