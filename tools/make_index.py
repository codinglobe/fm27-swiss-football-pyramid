"""Generate INDEX.md and docs/promotion_relegation.csv from data/*.csv and promo_table.json."""
import csv, json, collections, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
clubs = list(csv.DictReader(open(R + '/data/clubs.csv', encoding='utf-8')))
players = list(csv.DictReader(open(R + '/data/players.csv', encoding='utf-8')))
by_club = collections.defaultdict(list)
for p in players:
    by_club[p['verein_id']].append(p)

ASSOC = {'SFV': 'Schweizerischer Fussballverband', 'AFV': 'Aargauischer Fussballverband', 'AFF': 'Association Fribourgeoise de Football',
         'ANF': 'Association Neuchâteloise de Football', 'ACGF': 'Association Cantonale Genevoise de Football',
         'ACVF': 'Association Cantonale Vaudoise de Football', 'FTC': 'Federazione Ticinese di Calcio',
         'FVBJ': 'Fussballverband Bern/Jura', 'FVNWS': 'Fussballverband Nordwestschweiz', 'FVRZ': 'Fussballverband Region Zürich',
         'IFV': 'Innerschweizerischer Fussballverband', 'OFV': 'Ostschweizer Fussballverband', 'SOFV': 'Solothurner Fussballverband',
         'WFV': 'Walliser Fussballverband'}
PRSTR = {}
ORDER = ['Super League', 'Challenge League', 'Promotion League']
def lkey(r):
    return (int(r['stufe']) if r['stufe'] != '0' else -1, r['liga'])
leagues = collections.OrderedDict()
for r in sorted(clubs, key=lambda r: (lkey(r)[0], lkey(r)[1])):
    leagues.setdefault(r['liga'], []).append(r)
top = [k for k in leagues if leagues[k][0]['stufe'] == '0']
top.sort(key=lambda k: (ORDER.index(k) if k in ORDER else 3, k))
rest = [k for k in leagues if k not in top]
_promo = json.load(open(os.path.join(os.path.dirname(R), 'promo_table.json')))
for r in clubs:
    k = r['liga']
    if k in PRSTR or r['stufe'] == '0':
        continue
    pr = _promo.get('%s|%s|%s' % (r['stufe'], r['verband'], ''.join(c for c in r['gruppe'] if c.isdigit()) or '1'))
    PRSTR[k] = ('%s up, %s down' % tuple(pr)) if pr else 'no group-specific value (parent rules apply)'
PRSTR.update({'Super League': '12th down, 11th plays a barrage against the 2nd of the Challenge League (barrage not modelled)',
              'Challenge League': '1 up (barrage not modelled), 1 down', 'Promotion League': '1 up, 2 down'})
out = ['# Index: leagues, clubs and players', '', '> Created with AI assistance (Claude by Anthropic); may contain errors. Please report problems as GitHub issues.', '',
       'Generated from `data/clubs.csv` and `data/players.csv`. `*` = reserve team (second/third team of a club, per build plan); '
       '`ID` = editor database ID (empty if the club was not visible in the scrape). Reputation = "Ansehen" (0-10000).', '',
       '## Contents', '']
for k in top + rest:
    out.append('- [%s](#%s) (%d)' % (k, k.lower().replace(' ', '-').replace('.', '').replace('ä', 'ä'), len(leagues[k])))
out.append('')
for k in top + rest:
    g0 = leagues[k][0]
    out += ['## ' + k, '', '%s, %d teams. Promotion/relegation: %s' % (ASSOC.get(g0['verband'], g0['verband']), len(leagues[k]), PRSTR.get(k, 'n/a')), '',
            '| Club | ID | Rep. | Stadium | Notes | Players (name, pos, CA/PA) |', '|---|---|---|---|---|---|']
    for r in sorted(leagues[k], key=lambda r: r['verein']):
        pl = '; '.join('%s %s (%s, %s/%s)' % (p['vorname'], p['nachname'], p['position'], p['ca'], p['pa'])
                       for p in by_club.get(r['id'], [])) if r['id'] else ''
        note = ('reserve team of ' + r['parent']) if r['reserve'] and r['parent'] else ('reserve team' if r['reserve'] else ('new club' if r['neu'] else ''))
        out.append('| %s | %s | %s | %s | %s | %s |' % (r['verein'], r['id'], r['ansehen'], r['stadion'], note, pl))
    out.append('')
open(R + '/INDEX.md', 'w', encoding='utf-8').write('\n'.join(out))

promo = json.load(open(os.path.join(os.path.dirname(R), 'promo_table.json')))
with open(R + '/docs/promotion_relegation.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['level', 'association', 'group', 'promotion_places', 'relegation_places'])
    for k, (u, d) in sorted(promo.items(), key=lambda x: (int(x[0].split('|')[0]), x[0])):
        lv, a, g = k.split('|')
        w.writerow([lv, a, g, u, d])
print('ok', len(out))

import html
data = {'clubs': [[r['liga'], r['verein'], r['id'], r['ansehen'], 'R' if r['reserve'] else ''] for r in clubs],
        'players': [[p['vorname'] + ' ' + p['nachname'], p['verein'], p['liga'], p['position'], p['ca'], p['pa'], p['tore_saison_25_26']] for p in players]}
tpl = open(R + '/tools/index_template.html', encoding='utf-8').read()
open(R + '/docs/index.html', 'w', encoding='utf-8').write(tpl.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':'))))

# league overview with promotion/relegation places
lines = ['# League overview', '', '| League | Clubs/teams in index | Promotion places | Relegation places |', '|---|---|---|---|']
for k in top + rest:
    g = leagues[k][0]
    pr = promo.get('%s|%s|%s' % (g['stufe'], g['verband'], ''.join(c for c in g['gruppe'] if c.isdigit()) or '1'))
    TOPPR = {'Super League': ('-', '1 direct + barrage vs. 2nd of Challenge League (barrage not modelled)'),
             'Challenge League': ('1 (+ barrage not modelled)', '1'), 'Promotion League': ('1', '2'),
             '2. Liga Interregional Gruppe 1': ('1', '4'), '2. Liga Interregional Gruppe 2': ('1', '4'),
             '2. Liga Interregional Gruppe 3': ('1', '3'), '2. Liga Interregional Gruppe 4': ('1', '3'), '2. Liga Interregional Gruppe 5': ('1', '3')}
    if k in TOPPR:
        pr = list(TOPPR[k])
    elif k.startswith('1. Liga Classic'):
        pr = ['promotion play-off (6 clubs, 2 up)', '3 (to 2. Liga Interregional)'] if False else ['promotion play-off, 2 up in total', 'see 2. Liga Interregional rules']
    lines.append('| %s | %d | %s | %s |' % (k, len(leagues[k]), pr[0] if pr else 'n/a', pr[1] if pr else 'n/a'))
open(R + '/docs/LEAGUES.md', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
