"""Collects commit activity across every repo I own into data/activity.json.
Private repos only ever contribute totals (counts per day and hour, language bytes);
their names, messages and code are never written to the file.
Needs GH_TOKEN with read-only access to contents and metadata."""
import json, os, urllib.request, urllib.error, collections, datetime as dt
OWNER = 'ishaaanbtw'
BUILT = {'n45-storybook'}          # published build output, not hand-written code
SKIP = {'ishaaanbtw'}              # this profile repo: daily refreshes are not work
TZ = dt.timedelta(hours=5, minutes=30)
tok = os.environ['GH_TOKEN']
def get(path):
    q = urllib.request.Request('https://api.github.com' + path, headers={'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-refresh'})
    with urllib.request.urlopen(q, timeout=30) as r: return json.load(r)
def pages(path):
    n = 1
    while True:
        try: b = get(f'{path}{"&" if "?" in path else "?"}per_page=100&page={n}')
        except urllib.error.HTTPError as e:
            if e.code == 409: return   # empty repository
            raise
        yield from b
        if len(b) < 100: return
        n += 1
days, hours, langs, log, seen = collections.Counter(), [0] * 24, collections.Counter(), [], set()
repos = [r for r in pages('/user/repos?affiliation=owner') if r['owner']['login'] == OWNER and not r['fork'] and r['name'] not in SKIP]
if not any(r['private'] for r in repos): raise SystemExit('Token cannot see private repos; keeping the existing data.')
for r in repos:
    if r['name'] not in BUILT:
        for k, v in get(f'/repos/{OWNER}/{r["name"]}/languages').items(): langs[k] += v
    for c in pages(f'/repos/{OWNER}/{r["name"]}/commits'):
        who = ((c.get('author') or {}).get('login') or '').lower(), c['commit']['author']['name'].lower()
        if 'claude' in who or any('[bot]' in w for w in who) or c['sha'] in seen: continue
        seen.add(c['sha'])
        t = dt.datetime.fromisoformat(c['commit']['author']['date'].replace('Z', '+00:00')) + TZ
        days[t.strftime('%Y-%m-%d')] += 1; hours[t.hour] += 1
        if not r['private']: log.append([t.isoformat()[:16], r['name'], c['sha'][:7], c['commit']['message'].split('\n')[0]])
log.sort(reverse=True)
json.dump({'updated': (dt.datetime.now(dt.timezone.utc) + TZ).strftime('%Y-%m-%d'), 'repos': len(repos), 'days': dict(sorted(days.items())), 'hours': hours, 'langs': dict(langs.most_common()), 'log': log[:8]},
          open(os.path.join(os.path.dirname(__file__), '../data/activity.json'), 'w'), indent=1, ensure_ascii=False)
print(sum(days.values()), 'commits,', len(days), 'days')
