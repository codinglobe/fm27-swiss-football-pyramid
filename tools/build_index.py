"""Build clubs.csv / players.csv for the SFV 2026/27 FM27 editor file.

Sources: OCR scrape of the final editor state (s26/ed4, s26/ed5 for corrected groups, s26/ed for top leagues),
clean club names from the build plans, players from players.tsv.
"""
import re, glob, os, csv, difflib, json
B = os.environ.get('FM27_WORK', './')  # working dir with the scrape and plan files
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data') + '/'
os.makedirs(OUT, exist_ok=True)

def rd(f):
    return open(B + f, encoding='utf8', errors='replace')

groups = {}
for l in rd('groups.tsv'):
    i, lv, code = l.split()
    groups[i] = (int(lv), code)
TOP = {}
for l in rd('top.tsv'):
    i, lv, code = l.split()
    TOP[i] = code
TOPNAME = {'SL': 'Super League', 'CL': 'Challenge League', 'PL': 'Promotion League',
           'L1G1': '1. Liga Classic Gruppe 1', 'L1G2': '1. Liga Classic Gruppe 2', 'L1G3': '1. Liga Classic Gruppe 3'}
for n in range(1, 6):
    TOPNAME['I%d' % n] = '2. Liga Interregional Gruppe %d' % n

names = {}
def add(i, n):
    if i.isdigit() and n and not n.startswith('NEW:'):
        names.setdefault(i, n.strip())
for f in ('allmains.tsv', 'newmains.tsv'):
    for l in rd(f):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 3:
            add(p[2], p[1])
for f in ('plan3.tsv', 'plan4.tsv', 'plan5.tsv'):
    for l in rd(f):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 4 and p[3] == 'first':   # for reserve rows column 3 is the parent club id
            add(p[2], p[1])
for f in ('clubs3.tsv', 'clubs4.tsv', 'clubs5.tsv'):
    for l in rd(f):
        p = l.rstrip('\n').split('|')
        if len(p) >= 4:
            add(p[3], p[0])

# plan names per group code and level (fallback for generated clubs)
plan_names = {}
for lv, f in ((3, 'plan3.tsv'), (4, 'plan4.tsv'), (5, 'plan5.tsv')):
    for l in rd(f):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 4:
            plan_names.setdefault((lv + 0, p[0]), []).append((p[1], p[3], p[2]))

CUT = re.compile(r'\s+(?:Stadion|Stade|Stades|Sportanlage|Sportanlagen|Sportplatz|Sportpark|Sportzentrum|Centre|Centro|Campo|Terrain|Arena|Gemeindesportplatz|Lintharena|Chrummen|Buchlern|Neudorf|Wartegg|Schützenmatte|Dornau|Werd|Peterswinkel|Spiegelfeld|Gründenmoos|Rankhof|Stampfi)\b')
rx = re.compile(r'^(@?)(\d{3,10})\s+(.+?)\s+Schweiz\s+(\d+)\s+(-?[\d,\.]+)\s*\(?6?€?\)?')
def load(gid):
    for d in ('s26/ed5', 's26/ed4', 's26/ed'):
        p = B + d + '/%s_m.txt' % gid
        if os.path.exists(p):
            return open(p, encoding='utf8', errors='replace').read()
    return ''

def stad(rest, name):
    s = rest[len(name):].strip() if rest.startswith(name) else ''
    return s

STAD = {}
rows = []
def norm(x):
    return re.sub(r'[^a-z0-9]', '', x.lower())
def group_label(lv, code):
    m = re.match(r'([A-Z]+)(\d*)$', code)
    assoc, num = m.group(1), m.group(2)
    assoc = 'AFF' if assoc == 'FFV' else assoc   # the game calls the Fribourg association AFF
    return assoc, (('%d. Liga %s Gruppe %s' % (lv, assoc, num)) if num else '%d. Liga %s' % (lv, assoc))

for gid, (lv, code) in sorted(groups.items(), key=lambda x: x[0]):
    assoc, label = group_label(lv, code)
    used = set()
    cand = plan_names.get((lv, code), []) if lv >= 3 else []
    for l in load(gid).splitlines():
        m = rx.match(l.strip())
        if not m:
            continue
        at, cid, rest, rep, val = m.groups()
        nm = names.get(cid)
        if not nm and cand:
            best = max(cand, key=lambda c: difflib.SequenceMatcher(None, c[0].lower(), rest[:len(c[0]) + 2].lower()).ratio())
            r = difflib.SequenceMatcher(None, best[0].lower(), rest[:len(best[0]) + 2].lower()).ratio()
            if r >= 0.8:
                nm = best[0]
        src = 'plan' if nm else 'ocr'
        _sn = (nm or '')
        STAD[(cid, code)] = (rest[len(_sn):].strip() if _sn and rest.lower().startswith(_sn.lower()) else (rest[CUT.search(rest).start():].strip() if CUT.search(rest) else '')).replace('_', ' ').strip(' ...')
        rows.append(dict(liga=label, stufe=lv, verband=assoc, gruppe=code, id=cid, verein=nm or rest,
                         reserve='ja' if any(norm(c[0]) == norm(nm or '') and c[1] == 'res' for c in cand) else '', ansehen=rep, name_quelle=src))
        used.add(norm(nm or rest))
    # plan entries not found in the scrape (reserve lists / OCR gaps)
    have = {norm(r['verein']) for r in rows if r['gruppe'] == code and r['stufe'] == lv}
    for pn, role, pid in cand:
        grp = [r for r in rows if r['gruppe'] == code and r['stufe'] == lv]
        if pid.isdigit() and any(r['id'] == pid for r in grp):
            continue
        if norm(pn) in have or any(difflib.SequenceMatcher(None, norm(pn), norm(r['verein'])[:len(norm(pn)) + 2]).ratio() >= 0.85 for r in grp if r['name_quelle'] != 'plan-only'):
            continue
        rows.append(dict(liga=label, stufe=lv, verband=assoc, gruppe=code, id=pid if (pid.isdigit() and role != 'res') else '', verein=pn,
                         reserve='ja' if role == 'res' else '', ansehen='', name_quelle='plan-only', parent_id=pid if (pid.isdigit() and role == 'res') else ''))
        have.add(norm(pn))
for gid, code in TOP.items():
    for l in load(gid).splitlines():
        m = rx.match(l.strip())
        if not m:
            continue
        at, cid, rest, rep, val = m.groups()
        rows.append(dict(liga=TOPNAME[code], stufe=0, verband='SFV', gruppe=code, id=cid, verein=names.get(cid, rest),
                         reserve='', ansehen=rep, name_quelle='plan' if cid in names else 'ocr'))
# pair leftover OCR-named rows with plan-only entries of the same group (same club, name garbled by OCR)
drop = set()
for k in {(r['stufe'], r['gruppe']) for r in rows}:
    grp = [r for r in rows if (r['stufe'], r['gruppe']) == k]
    oc = [r for r in grp if r['name_quelle'] == 'ocr']
    po = [r for r in grp if r['name_quelle'] == 'plan-only']
    for o in oc:
        if not po:
            break
        sc = [(difflib.SequenceMatcher(None, norm(p['verein']), norm(o['verein'])[:len(norm(p['verein'])) + 2]).ratio(), p) for p in po]
        r, p = max(sc, key=lambda x: x[0])
        if r >= 0.55:
            o['verein'] = p['verein']
            o['name_quelle'] = 'plan'
            drop.add(id(p))
            po.remove(p)
rows = [r for r in rows if id(r) not in drop]
# the women's club was moved out of 4. Liga AFV Gruppe 1 after the first scrape
rows = [r for r in rows if not (r['verein'].startswith('Aarau Frauen'))]
# stray generated club removed from 5. Liga IFV Gruppe 1 in v1.0q (duplicate of the reserve generated for 4. Liga IFV Gruppe 1)
rows = [r for r in rows if r['id'] != '2000779096']
MAN = {'SC Obergeissens...': 'SC Obergeissenstein', 'FC Perlen-Buchr...': 'FC Perlen-Buchrain', 'FC Martigny-Spo...': 'FC Martigny-Sports',
       'Urania Geneve Sp...': 'Urania Genève Sport', 'FC Lachen/Alten...': 'FC Lachen/Altendorf', 'Dardania St. Gall...': 'Dardania St. Gallen',
       'Wettswil-Bonstet...': 'FC Wettswil-Bonstetten', 'Wil Sportpark Bergholz': 'FC Wil 1900', 'Cham 4c Stadion Eizmoos': 'SC Cham IV',
       'Oetwil-Geroldswil Werd': 'FC Oetwil-Geroldswil'}
ALIAS = {'98008797': 'FC Eschenbach', '98008321': 'FC Wohlen U23', '98042456': 'FC Vaduz II', '2000175951': 'FC Rapperswil-Jona II',
         '98003428': 'FC Wil 1900 II', '2000459443': 'FC Breitenrain II', '2000186447': 'FC Red Star ZH II',
         '2000376045': 'FC Stade-Lausanne-Ouchy', '137904': 'FC Stade Lausanne-Ouchy', '5725722': 'FC Stade Lausanne-Ouchy II',
         '1847': 'BSC Young Boys', '1849': 'FC Basel 1893', '1850': 'FC Lugano', '1853': 'FC St. Gallen 1879', '1854': 'FC Zürich',
         '1856': 'FC Lausanne-Sport', '1858': 'Servette FC', '1857': 'Neuchâtel Xamax FCS', '105898': 'FC Yverdon Sport',
         '106371': 'Etoile Carouge FC', '1200101': 'FC Winterthur', '2000778922': 'FC Stade Nyonnais', '105613': 'FC Bulle',
         '137917': 'FC Schaffhausen', '137924': 'FC Biel-Bienne', '1101431': 'AC Bellinzona', '5723683': 'FC Basel 1893 U21',
         '5727277': 'SC Brühl St. Gallen', '98000654': 'FC Luzern U21', '98000662': 'BSC Young Boys U21', '98000664': 'FC Zürich U21',
         '98010104': 'FC Grand-Saconnex', '2000059791': 'FC Lugano U21', '137909': 'FC La Chaux-de-Fonds', '5723700': 'Lausanne-Sport U21',
         '5725063': 'Stade-Payerne', '98000660': 'FC Sion U21', '98008376': 'Servette FC U21', '98010008': 'FC Coffrane',
         '106190': 'FC Solothurn', '98000289': 'FC Black Stars Basel', '98000666': 'Grasshopper Club Zürich U21', '98003433': 'FC Thun U21',
         '2000779023': 'FC Concordia Basel', '137937': 'FC Mendrisio', '137938': 'FC Tuggen', '1101921': 'FC Locarno',
         '98000668': 'FC Winterthur U21', '98000670': 'FC St. Gallen 1879 U21', '2000064936': 'AC Collina d\'Oro', '137936': 'FC Chiasso',
         '5727252': 'FC Malcantone', '98048895': 'FC Gambarogno-Contone', '98005908': 'FC Schaffhausen II', '1852': 'FC Sion',
         '1855': 'Grasshopper Club Zürich', '1851': 'FC Luzern', '514173': 'FC Thun', '5720002': 'FC Vaduz'}
for r in rows:
    if r['id'] in ALIAS and (r['name_quelle'] == 'ocr' or r['stufe'] in (0, '0', 2, '2')):
        r['verein'] = ALIAS[r['id']]
        r['name_quelle'] = 'manual'
for r in rows:
    if r['name_quelle'] == 'ocr':
        v = r['verein'].replace('_', ' ').strip()
        v = MAN.get(v, v)
        if v not in MAN.values():
            v = CUT.split(v)[0].strip()
            v = MAN.get(v, v)
        r['verein'] = v
        r['name_quelle'] = 'ocr-cleaned'
for r in rows:
    r['stadion'] = STAD.get((r['id'], r['gruppe']), '')
for r in rows:
    r.setdefault('parent_id', '')
    r['neu'] = 'ja' if r['id'].isdigit() and int(r['id']) >= 2000778200 and not r['reserve'] else ''
    r['parent'] = names.get(r['parent_id'], '') if r['parent_id'] else ''
for r in rows:
    r['gruppe'] = r['gruppe'].replace('FFV', 'AFF')
    r.setdefault('parent_id', '')
with open(OUT + 'clubs.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['liga','stufe','verband','gruppe','id','verein','reserve','parent','parent_id','ansehen','stadion','neu','name_quelle'])
    w.writeheader()
    w.writerows(rows)
print('clubs', len(rows), 'ocr-names', sum(r['name_quelle'] == 'ocr' for r in rows))

# players
club_by_id = {r['id']: r for r in rows}
pl = []
for l in open(B + 'players.tsv', encoding='utf8'):
    p = l.rstrip('\n').split('\t')
    lvflag, vn, nn, yr, mo, cid, ca, pa, pos, cname, goals = p[:11]
    c = club_by_id.get(cid, {})
    pl.append(dict(vorname=vn, nachname=nn, verein=cname, verein_id=cid, liga=c.get('liga', ''),
                   position=pos, ca=ca, pa=pa, tore_saison_25_26=goals,
                   nation='Schweiz', vertrag='Amateur bis 2029'))
# Justin Wüthrich (row 2) and Lars Lutz (row 1) are in players.tsv already; Lars was hand-made with other values
for r in pl:
    if (r['vorname'], r['nachname']) == ('Lars', 'Lutz'):
        r.update(ca='44', pa='49', position='ST')
with open(OUT + 'players.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(pl[0].keys()))
    w.writeheader()
    w.writerows(pl)
print('players', len(pl), 'without club match', sum(1 for r in pl if not r['liga']))
