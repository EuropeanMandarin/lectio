#!/usr/bin/env python3
"""Erzeugt data/ aus den Quellen. Aufruf: python3 baue_daten.py QUELLENORDNER
Erwartet im Quellenordner die Klone, die in QUELLEN.md genannt sind.
Es wird nichts geraten: Fehlt eine Angabe oder passt etwas nicht, bricht das Skript ab."""
import gzip, html, json, os, re, sys, unicodedata, zlib
import xml.etree.ElementTree as ET
from urllib.parse import quote

Q = os.path.abspath(sys.argv[1]); HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'data')
MAX = 2400
def lies(p): return open(os.path.join(Q, p), encoding='utf-8').read()
def schreibe(p, o):
    p = os.path.join(ZIEL, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(p, os.path.getsize(p))
def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t).lower() if c.isalpha()).replace('j', 'i')
def klar(x):
    x = html.unescape(re.sub('<[^>]+>', '', re.sub(r'<br\s*/?>|</div>|</p>', ' ', x)))
    return re.sub(r' ([,.;:)])', r'\1', re.sub(r'\s+', ' ', x)).strip()
def kurz(t):
    if len(t) <= MAX: return t, False
    return t[:t.rfind(' ', 0, MAX)] + ' …', True
def tabelle(name): return [z.rstrip('\n').split('\t') for z in open(os.path.join(HIER, name), encoding='utf-8') if z.strip() and z[0] != '#']

# ---------------------------------------------------------------- Latein
KAS = dict(n='Nominativ', g='Genitiv', d='Dativ', a='Akkusativ', b='Ablativ', v='Vokativ', l='Lokativ')
NUM = dict(s='Singular', p='Plural'); GEN = dict(m='maskulin', f='feminin', n='neutrum')
TEM = dict(p='Präsens', i='Imperfekt', r='Perfekt', l='Plusquamperfekt', f='Futur', t='Futur II')
MOD = dict(i='Indikativ', s='Konjunktiv', m='Imperativ'); DIA = dict(a='Aktiv', p='Passiv')
ART = dict(n='Substantiv', a='Adjektiv', p='Pronomen', d='Adverb', r='Präposition', c='Konjunktion')
DEPONENS = {'tueor', 'complector'}
def form_la(tag, lem):
    a, per, num, tem, mod, dia, gen, kas, grad = tag
    d = 'Deponens' if lem in DEPONENS else DIA.get(dia, '')
    nom = [KAS.get(kas, ''), NUM.get(num, ''), GEN.get(gen, '')]
    if a == 'v':
        if mod == 'p': t = ['Partizip ' + TEM[tem], d] + nom
        elif mod == 'g': t = ['Gerundium'] + nom[:1]
        elif mod == 'n': t = ['Infinitiv ' + TEM[tem], d]
        else: t = [per + '. Person ' + NUM[num], ' '.join([MOD[mod], TEM[tem], d])]
    elif a in 'nap': t = ['Possessivpronomen' if lem in ('meus', 'noster', 'suus') else ART[a]] + nom + (['Superlativ'] if grad == 's' else [])
    else: t = [ART[a]]
    return ', '.join(x for x in t if x)

# Berichtigungen der Baumbank: (Vers, Form) -> (Grundform, Tag, Begründung)
KORR = {
 (553, 'stipite'): ('stipes', 'n-s---mb-', 'stipes ist maskulin (Georges); die Baumbank nennt feminin.'),
 (554, 'pectus'): ('pectus', 'n-s---na-', 'Subjekt des AcI (sentit … trepidare pectus), daher Akkusativ; die Baumbank nennt Nominativ.'),
 (556, 'refugit'): ('refugio', 'v3spia---', 'Der Vers verlangt kurzes u (refŭgit), also Präsens; das Perfekt hieße refūgit. Die Baumbank nennt Perfekt.'),
 (562, 'augustis'): ('Augustus', 'a-p---md-', 'Hier Adjektiv zu postibus; die Baumbank nennt ein Substantiv.'),
 (562, 'eadem'): ('idem', 'p-s---fn-', 'Nominativ feminin von idem, bezogen auf laurus; die Baumbank nennt ein Adverb.'),
 (564, 'intonsis'): ('intonsus', 'a-p---mb-', 'Adjektiv intonsus (Georges); die Baumbank leitet es als Partizip von intondeo ab.'),
 (565, 'tu'): ('tu', 'p-s---fn-', 'Angeredet ist der Lorbeer (laurus, feminin); die Baumbank nennt maskulin.'),
 (567, 'ut'): ('ut', 'd--------', 'Vergleichendes ut (wie), von der Baumbank in V. 555 und 564 als Adverb, hier aber als Konjunktion geführt.'),
}
HINWEIS = {
 (551, 'radicibus'): 'Der Form nach auch Dativ möglich.',
 (567, 'visa'): 'visa est gehört zusammen: 3. Person Singular, Indikativ Perfekt Passiv.',
 (567, 'est'): 'visa est gehört zusammen: 3. Person Singular, Indikativ Perfekt Passiv.',
 (567, 'adnuit'): 'Der Form nach auch Präsens möglich.',
}
# Schlüssel im Georges, wo die Form allein nicht eindeutig ist; Zahl = Nummer des gleichlautenden Artikels
GEORGES = {'in': 'in(1)', 'cum': 'cum(1)', 'os': 'os(1)', 'frons': 'frons(1)', 'liber': 'liber(2)', 'dico': 'dico(2)', 'do': 'do(2)', 'foris': 'foris(1)',
 'fidus': 'fidus(1)', 'artus': 'artus(2)', 'laetus': 'laetus(1)', 'lacertus': 'lacertus(1)', 'nitor': 'nitor(2)', 'sum': 'sum(1)', 'qui': 'qui(1)', 'hic': 'hic(1)',
 'at': 'at(1)', 'iuvenalis': 'iuvenalis(1)', 'gero': 'gero(1)', 'occupo': 'occupo(1)', 'assum': 'assum(1)', 'Augustus': 'Augustus(3)', 'dextera': 'dexter',
 'Latius': 'Latium', 'honor': 'honos', 'laurea': 'laureus'}
LS = {'in': 'in1', 'cum': 'cum2', 'os': 'os1', 'frons': 'frons1', 'liber': 'liber4', 'dico': 'dico2', 'do': 'do1', 'foris': 'foris1', 'fidus': 'fidus1', 'artus': 'artus2',
 'laetus': 'laetus1', 'lacertus': 'lacertus1', 'nitor': 'nitor2', 'sum': 'sum1', 'qui': 'qui1', 'medius': 'medius1', 'quoque': 'quoque1', 'iuvenalis': 'juvenalis1',
 'gero': 'gero1', 'arbor': 'arbor1', 'intonsus': 'intonsus2', 'brachium': 'bracchium', 'assum': 'adsum', 'Latius': 'Latium', 'Augustus': 'Augustus2'}
KOPF = {}  # Grundform mit Flexionsangabe, aus dem Georges gelesen; Ausnahmen unten
KOPF_FEST = {'tamen': 'tamen', 'dextera': 'dextera (dextra), ae, f.', 'Latius': 'Latius, a, um', 'honor': 'honōs (honor), ōris, m.', 'laurea': 'laurea, ae, f.', 'que': '-que',
 'Augustus': 'Augustus, a, um', 'Capitolium': 'Capitōlium, ī, n.', 'praecordia': 'praecordia, ōrum, n.', 'sum': 'sum, fuī, esse', 'prex': 'prex, precis, f.',
 'finio': 'fīnio, īvī, ītum, īre', 'ramus': 'rāmus, ī, m.', 'brachium': 'brachium (bracchium), ī, n.', 'velox': 'vēlōx, ōcis', 'piger': 'piger, gra, grum', 'radix': 'rādīx, īcis, f.',
 'unus': 'ūnus, a, um', 'ille': 'ille, illa, illud', 'hic': 'hic, haec, hoc', 'Phoebus': 'Phoebus, ī, m.', 'membrum': 'membrum, ī, n.', 'lacertus': 'lacertus, ī, m.', 'osculum': 'ōsculum, ī, n.',
 'lignum': 'līgnum, ī, n.', 'qui': 'quī, quae, quod', 'deus': 'deus, ī, m.', 'coniunx': 'coniūnx, iugis, f. (m.)', 'possum': 'possum, potuī, posse', 'arbor': 'arbor, oris, f.', 'noster': 'noster, nostra, nostrum',
 'laurus': 'laurus, ī, f.', 'dux': 'dux, ducis, m.', 'assum': 'assum (adsum), affuī, adesse', 'triumphus': 'triumphus, ī, m.', 'idem': 'īdem, eadem, idem', 'custos': 'cūstōs, ōdis, m. (f.)',
 'complector': 'complector, plexus sum, plectī', 'caput': 'caput, pitis, n.', 'capillus': 'capillus, ī, m.', 'Paean': 'Paeān, ānis, m.', 'annuo': 'annuo (adnuo), uī, ere', 'cacumen': 'cacūmen, minis, n.'}

def lade_georges():
    d = open(os.path.join(Q, 'wb/georges_lat-de.dictionary/Contents/Body.data'), 'rb').read(); i = 0; aus = []
    while True:
        i = d.find(b'\x78', i)
        if i < 0: break
        try:
            o = zlib.decompressobj(); stueck = d[i:i + 4000000]; x = o.decompress(stueck)
            if o.eof: aus.append(x); i += len(stueck) - len(o.unused_data)
            else: i += 1
        except zlib.error: i += 1
    g = {}
    for m in re.finditer(r'<d:entry[^>]*d:title="([^"]*)"[^>]*>(.*?)</d:entry>', b''.join(aus).decode('utf-8', 'replace'), re.S):
        g[html.unescape(m.group(1))] = klar(m.group(2))
    return g

def latein():
    georges = lade_georges(); ls = {}
    s = lies('perseus-lexica/CTS_XML_TEI/perseus/pdllex/lat/ls/lat.ls.perseus-eng2.xml')
    for m in re.finditer(r'<entryFree\b[^>]*?key="([^"]*)"[^>]*>(.*?)</entryFree>', s, re.S): ls.setdefault(m.group(1), klar(m.group(2)))
    gl = {z[0]: (z[1], z[2]) for z in tabelle('latein_probe.tsv')}
    # Text: Ausgabe Magnus nach Perseus
    t = lies('latlit/data/phi0959/phi006/phi0959.phi006.perseus-lat2.xml'); t = t[t.index('torpor gravis') - 200:]
    verse = {int(n): klar(x) for n, x in re.findall(r'<l n="(\d+)">(.*?)</l>', t[:4000], re.S) if 548 <= int(n) <= 567}
    assert len(verse) == 20
    # Annotation: Baumbank zählt ab hier einen Vers weniger
    r = ET.parse(os.path.join(Q, 'agldt/v2.1/Latin/texts/phi0959.phi006.perseus-lat1.tb.xml')).getroot(); tb = []
    for satz in r.iter('sentence'):
        if 205 <= int(satz.get('id')) <= 215:
            for w in satz.findall('word'):
                if not w.get('postag') or w.get('postag')[0] == 'u': continue
                tb.append([w.get('form').lower(), re.sub(r'\d+$', '', w.get('lemma')), w.get('postag')])
    lex, folge, sek = {}, 0, []
    def teil(v, f, lemtb, tag):
        k = f.lower(); st, note = 'a', HINWEIS.get((v, k))
        lem, bed = gl.get(f'{k}@{v}') or gl[k]
        if (v, k) in KORR: l2, tag, note = KORR[(v, k)]; assert l2 == lem; st = 'b'
        p = {'f': f, 'l': lem, 'm': [form_la(tag, lem)], 'g': bed, 's': st}
        if note: p['n'] = note
        lex.setdefault(lem, None); return p
    zeilen = {}
    offen = tb[:]
    def nimm(form):
        for i in range(min(8, len(offen))):   # die Baumbank stellt einzelne Wörter um
            if offen[i][0] == form: return offen.pop(i)
        raise SystemExit('Kein Treffer in der Baumbank: ' + form + ' ' + str(offen[:8]))
    for v, z in sorted(verse.items()):
        ws = []
        for m in re.finditer(r'([^A-Za-z]*)([A-Za-z]+)([^A-Za-z]*)', z):
            vor, w, nach = m.groups(); k = w.lower(); wort = {'v': vor, 'n': nach}
            if k.endswith('que') and k not in ('quoque',) and len(k) > 3:
                host = w[:-3]
                if any(o[0] == k for o in offen[:8]): a = nimm(k); q = ['que', 'que', 'c--------']
                else: q = nimm('que'); a = nimm(host.lower())
                wort['p'] = [teil(v, host, a[1], a[2]), teil(v, 'que', 'que', q[2])]
            else: a = nimm(k); wort['p'] = [teil(v, w, a[1], a[2])]
            ws.append(wort)
        zeilen[v] = ws
    assert not offen, offen
    voss = open(os.path.join(HIER, 'voss_met_1_548.txt'), encoding='utf-8').read().splitlines(); assert len(voss) == 20
    for a, b in [(548, 552), (553, 556), (557, 565), (566, 567)]:
        sek.append({'ref': f'1,{a}–{b}', 'ue': voss[a - 548:b - 547], 'z': [{'nr': str(v), 'w': zeilen[v]} for v in range(a, b + 1)]})
    for lem in lex:
        ti = GEORGES.get(lem)
        if not ti: ti = lem if lem in georges else next((x for x in georges if norm(x) == norm(lem)), None)
        d = []
        if lem == 'tamen': d.append({'q': 'georges', 'u': 'http://www.zeno.org/Georges-1913/A/tame+%5B2%5D', 't': ''})
        else:
            assert ti in georges, (lem, ti, len(georges))
            tx = georges[ti]; tx = re.sub(r'^' + re.escape(ti) + r'\s*', '', tx); tx = re.sub(r'^(\S*[^\d\s,])\d(?=[\s,])', r'\1', tx); tx, ab = kurz(tx)
            m = re.match(r'(.*?)\((\d)\)$', ti); u = 'http://www.zeno.org/Georges-1913/A/' + (quote(m[1]) + '+%5B' + m[2] + '%5D' if m else quote(ti))
            d.append({'q': 'georges', 'u': u, 't': tx, 'k': ab})
            m = re.match(r'^([^\s,(]+)(?: \d)?\s*,?\s*((?:[a-zāēīōūȳ\-]+(?: u\. [a-zāēīōūȳ]+)?,? ?)*?(?:[mfn]\.|a, um|[aāeēiī]re|[aāeēiī]rī|\bī|\be\b(?=[ ,(])))', tx)
            KOPF[lem] = KOPF_FEST.get(lem) or (m[1].replace('-', '') + ', ' + m[2].strip() if m and len(m[0]) < 60 else re.match(r'[^\s,(]+', tx)[0].replace('-', ''))
        lk = LS.get(lem) or next((k for k in ls if norm(re.sub(r'\d', '', k)) == norm(lem)), None)
        tx, ab = kurz(ls[lk])
        d.append({'q': 'ls', 'u': 'http://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0059:entry=' + quote(lk), 't': tx, 'k': ab})
        lex[lem] = {'h': KOPF_FEST.get(lem) or KOPF[lem], 'd': d}
    schreibe('lexikon/la.json', lex)
    schreibe('texte/ovid-met-1-548.json', {'id': 'ovid-met-1-548', 'lang': 'la', 'titel': 'Daphnes Verwandlung', 'autor': 'Ovid', 'werk': 'Metamorphosen 1,548–567', 'datum': 'um 8 n. Chr.',
      'annotiert': True, 'vers': True, 'pointe': None, 'bild': 'daphne', 'quellen': [
       {'was': 'Text', 'name': 'Metamorphosen, hg. von Hugo Magnus (Gotha 1892), nach Perseus', 'u': 'https://github.com/PerseusDL/canonical-latinLit/blob/master/data/phi0959/phi006/phi0959.phi006.perseus-lat2.xml', 'liz': 'CC BY-SA 4.0'},
       {'was': 'Grundformen und Bestimmungen', 'name': 'Ancient Greek and Latin Dependency Treebank 2.1, von uns an einzelnen Stellen berichtigt (am Wort vermerkt)', 'u': 'https://github.com/PerseusDL/treebank_data', 'liz': 'CC BY-SA 3.0 US'},
       {'was': 'Übersetzung', 'wer': 'Johann Heinrich Voß, 1798', 'name': 'Johann Heinrich Voß, Verwandlungen nach Ovid (1798), nach textlog.de', 'u': 'https://www.textlog.de/35322.html', 'liz': 'gemeinfrei'}],
      'sek': sek})
    return lex

# ---------------------------------------------------------------- Hebräisch
STAMM = dict(q='Qal', N='Nifal', p='Piel', P='Pual', h='Hifil', H='Hofal', t='Hitpael')
KONJ = dict(p='Perfekt (qatal)', i='Imperfekt (jiqtol)', w='Imperfekt consecutivum (wajjiqtol)', j='Jussiv', r='Partizip aktiv')
G2 = dict(m='maskulin', f='feminin', b='maskulin oder feminin'); N2 = dict(s='Singular', p='Plural', d='Dual'); Z2 = dict(a='absolutus', c='constructus')
def form_he(c):
    if c == 'C': return 'Konjunktion'
    if c == 'R': return 'Präposition'
    if c == 'Rd': return 'Präposition mit verschmolzenem Artikel'
    if c == 'Td': return 'bestimmter Artikel'
    if c == 'To': return 'Partikel: Zeichen des bestimmten Akkusativs'
    if c[:2] == 'Nc': return f'Substantiv, {G2[c[2]]}, {N2[c[3]]}, status {Z2[c[4]]}'
    if c[:2] in ('Aa', 'Ac'): return ('Adjektiv' if c[1] == 'a' else 'Zahlwort') + f', {G2[c[2]]}, {N2[c[3]]}, status {Z2[c[4]]}'
    if c[0] == 'V':
        if c[2] == 'r': return f'{STAMM[c[1]]}, {KONJ[c[2]]}, {G2[c[3]]}, {N2[c[4]]}, status {Z2[c[5]]}'
        return f'{STAMM[c[1]]}, {KONJ[c[2]]}, {c[3]}. Person {G2[c[4]]} {N2[c[5]]}'
    raise SystemExit('Unbekannter Code ' + c)

def hebraeisch():
    gl = {z[0]: z[1:] for z in tabelle('hebraeisch_probe.tsv')}
    gb = {r['id']: r for r in map(json.loads, gzip.open(os.path.join(Q, 'rbt-data/x/gesenius_buhl.jsonl.gz'), 'rt', encoding='utf-8'))}
    tb = json.loads(lies('ssb/v1/de-textbibel.json'))[0][0]
    s = lies('morphhb/wlc/Gen.xml'); sek = []; lex = {}
    for v in range(1, 6):
        x = re.search(r'<verse osisID="Gen\.1\.%d">.*?</verse>' % v, s, re.S)[0]; ws = []
        for m in re.finditer(r'<w lemma="([^"]*)"[^>]*?morph="H([^"]*)"[^>]*>([^<]*)</w>|<seg type="([^"]*)">([^<]*)</seg>', x):
            if m[4]:
                if m[4] in ('x-pe',): continue
                ws[-1]['n'] = ws[-1]['n'].rstrip() + (' ' if m[4] == 'x-paseq' else '') + m[5] + ('' if m[4] == 'x-maqqef' else ' '); continue
            L = [re.sub(r'\s.*', '', a) for a in m[1].split('/')]; M = m[2].split('/'); F = m[3].split('/'); assert len(L) == len(M) == len(F)
            ps = []
            for l, c, f in zip(L, M, F):
                e = gl[l]; ps.append({'f': f, 'l': e[1], 'm': [form_he(c)], 'g': e[2], 's': 'a'}); lex[e[1]] = int(e[0])
            ws.append({'v': '', 'n': ' ', 'p': ps})
        sek.append({'ref': f'1,{v}', 'ue': [tb[v - 1]], 'z': [{'nr': str(v), 'w': ws}]})
    for k, i in lex.items():
        r = gb[i]; tx, ab = kurz(klar(r['entry_de']))
        lex[k] = {'h': k, 'd': [{'q': 'gb', 'u': r['scan'], 't': tx, 'k': ab, 'seite': r['page']}]}
    schreibe('lexikon/he.json', lex)
    schreibe('texte/genesis-1-1.json', {'id': 'genesis-1-1', 'lang': 'he', 'titel': 'Der erste Tag', 'autor': 'Hebräische Bibel', 'werk': 'Genesis 1,1–5', 'datum': None,
      'annotiert': True, 'vers': False, 'pointe': None, 'bild': None, 'quellen': [
       {'was': 'Text', 'name': 'Westminster Leningrad Codex, nach Open Scriptures', 'u': 'https://github.com/openscriptures/morphhb/blob/master/wlc/Gen.xml', 'liz': 'gemeinfrei'},
       {'was': 'Grundformen und Bestimmungen', 'name': 'Open Scriptures Hebrew Bible', 'u': 'https://github.com/openscriptures/morphhb', 'liz': 'CC BY 4.0'},
       {'was': 'Übersetzung', 'wer': 'Emil Kautzsch, Textbibel, 1899', 'name': 'Textbibel des Alten und Neuen Testaments, hg. von Emil Kautzsch (1899)', 'u': 'https://archive.org/details/textbibeldesalte00kaut', 'liz': 'gemeinfrei'}],
      'sek': sek})
    return lex

la = latein(); he = hebraeisch()
if '-v' in sys.argv:
    for k in la: print(k, '|', la[k]['h'], '|', la[k]['d'][0]['t'][:50], '|', la[k]['d'][1]['t'][:40])
