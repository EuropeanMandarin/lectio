#!/usr/bin/env python3
"""Erzeugt die griechische und lateinische Fassung einer Bibelstelle und ergänzt die Wörterbuchauszüge.
Aufruf: baue_bibel.py BIBELORDNER QUELLENORDNER PAPE.json GEORGES.json LSJ.json   (Ordner siehe QUELLEN.md; nach baue_daten.py und baue_griechisch_arabisch.py laufen lassen)
Jede Zeile der Tabelle muss Wort für Wort zum Text passen, sonst bricht das Skript ab."""
import html, json, os, re, sys, unicodedata
from urllib.parse import quote
B, Q = sys.argv[1:3]; HIER = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HIER, '..', 'data'); MAX = 2400
def js(p): return json.load(open(p, encoding='utf-8'))
def schreibe(p, o): p = os.path.join(DATA, p); json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(os.path.basename(p), os.path.getsize(p))
def nk(t): return ''.join(c for c in unicodedata.normalize('NFD', t).lower() if c.isalpha()).replace('ς', 'σ')
def funktion(datei, von, bis):   # Bestimmungen in Worten: dieselben Funktionen wie bei Homer und Ovid
    s = open(os.path.join(HIER, datei), encoding='utf-8').read(); r = {'re': re, 'html': html, 'unicodedata': unicodedata, 'nk': nk, 'quote': quote}; exec(s[s.index(von):s.index(bis)], r); return r
G = funktion('baue_griechisch_arabisch.py', 'KAS = dict', '# (Vers, Form)'); L = funktion('baue_daten.py', 'KAS = dict', '# Berichtigungen')
G['ART'].update(l='bestimmter Artikel', m='Zahlwort'); L['ART']['m'] = 'Zahlwort'
def form(lang, tag, lem):
    R = G if lang == 'grc' else L
    if tag[0] == 'm': return ', '.join(['Zahlwort', R['KAS'][tag[7]], R['NUM'][tag[2]], R['GEN'][tag[6]]])
    return R['form_grc' if lang == 'grc' else 'form_la'](tag, lem)

# ---------- Texte
W = {int(z.split('\t')[0]): z.rstrip('\n').split('\t')[1] for z in open(f'{B}/swete/01-Swete_word_with_punctuations.csv', encoding='utf-8')}
V = [(int(a), b) for a, b in (z.rstrip('\n').split('\t') for z in open(f'{B}/swete/00-Swete_versification.csv', encoding='utf-8'))]
SWETE = {b: ' '.join(W[i] for i in range(a, V[n + 1][0])) for n, (a, b) in enumerate(V[:-1])}
def swete(k, c, v): return SWETE[f'{k}.{c}:{v}'].replace('ΕΝ ΑΡΧΗ', 'Ἐν ἀρχῇ')     # Zierversalien am Buchanfang aufgelöst
def usfx(datei, buch, c, v):
    t = open(f'{B}/seven1m_open-bibles/{datei}', encoding='utf-8').read(); t = t[t.index(f'<book id="{buch}"'):]; t = t[re.search(rf'<c id="{c}"\s*/>', t).end():]
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', re.search(rf'<v id="{v}"[^>]*/>(.*?)<ve\s*/>', t, re.S)[1]))).strip()
def vulgata(b, c, v): return re.sub(r' ([:;?!])', r'\1', usfx('lat-clementine.usfx.xml', b, c, v)).replace('æ', 'ae').replace('œ', 'oe').replace('Æ', 'Ae')

def woerter(lang, vers, text, zeilen):
    aus = []; tok = [m.groups() for m in re.finditer(r'([^\w]*)([\w’᾽\u0300-\u036f]+)([^\w]*)', text)]
    for vor, w, nach in tok:
        teile = [zeilen.pop(0)]
        if zeilen and zeilen[0][2][0] == '+': teile.append(zeilen.pop(0))
        assert nk(''.join(t[2].lstrip('+') for t in teile)) == nk(w), (lang, vers, w, teile); p, rest = [], w
        for i, t in enumerate(teile):
            n = len(rest) if i == len(teile) - 1 else len(t[2]); q = {'f': rest[:n], 'l': t[3], 'm': [form(lang, t[4], t[3])], 'g': t[5], 's': 'a'}; rest = rest[n:]
            if t[6]: q['n'] = t[6]
            p.append(q)
        aus.append({'v': vor.strip(), 'n': nach.rstrip() + ' ', 'p': p})
    assert not zeilen, zeilen; return aus

# ---------- Wörterbücher
PAPE = {}; [PAPE.setdefault(unicodedata.normalize('NFC', a[0]).replace('-', ''), a) for x in js(sys.argv[3]).values() for a in x]
GEO = {a[0]: a[1] for x in js(sys.argv[4]).values() for a in x}
LSJ = js(sys.argv[5]); LS = {m[1]: m[2] for m in re.finditer(r'<entryFree\b[^>]*?key="([^"]*)"[^>]*>(.*?)</entryFree>', open(f'{Q}/perseus-lexica/CTS_XML_TEI/perseus/pdllex/lat/ls/lat.ls.perseus-eng2.xml', encoding='utf-8').read(), re.S)}
_h = funktion('baue_griechisch_arabisch.py', 'BU = dict', 'def lsj_text'); beta, pape_adresse = _h['beta'], _h['pape_adresse']
def klar(x): return re.sub(r' ([,.;:)\]])', r'\1', re.sub(r'([(\[]) ', r'\1', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))))).strip()
def art(q, u, t): t = klar(t); ab = len(t) > MAX; return {'q': q, 'u': u, 't': t[:t.rfind(' ', 0, MAX)] + ' …' if ab else t, 'k': ab}
def pape(k):
    u = pape_adresse(k, PAPE[k][1]); t = PAPE[k][1].replace('ϑ', 'θ').split(); t = t[1:] if len(t) > 1 and nk(t[0]) == nk(t[1]) else t
    if k == 'νύξ': return {'q': 'pape', 'u': 'http://www.zeno.org/Pape-1880/K/Pape-1880----02-0271'}      # νύξ: Artikel fehlt in der digitalen Fassung, nur das Faksimile zeigt ihn
    return art('pape', u, ' '.join(t))
def lsj(k): return art('lsj', 'http://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0057:entry=' + quote(k), re.sub(r'(<[^>]*lang="greek"[^>]*>)([^<]*)', lambda m: m[1] + beta(m[2]), LSJ[k]))
def georges(k):
    t = GEO[k].strip(); assert t.startswith(k), k; t = t[len(k):].strip(); t = re.sub(r'^(\S+) \d (?=,)', r'\1 ', t); n = re.match(r'(.+)\((\d)\)$', k)
    return art('georges', 'http://www.zeno.org/Georges-1913/A/' + (quote(n[1]) + f'+%5B{n[2]}%5D' if n else quote(k)), t)
def ls(k): return art('ls', 'http://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0059:entry=' + quote(k), re.sub(r'(<[^>]*lang="greek"[^>]*>)([^<]*)', lambda m: m[1] + beta(m[2]) if re.search(r'[/\\=()]', m[2]) else m[0], LS[k]))
def ergaenze(lang, benutzt):
    lex = js(os.path.join(DATA, f'lexikon/{lang}.json'))
    for z in open(os.path.join(HIER, 'bibel_lemmata.tsv'), encoding='utf-8'):
        if z[0] == '#' or not z.strip(): continue
        l, lem, h, a, b = z.rstrip('\n').split('\t')
        if l == lang: lex[lem] = {'h': h, 'd': [pape(a), lsj(b)] if lang == 'grc' else [georges(a), ls(b)]}
    assert not benutzt - set(lex), benutzt - set(lex); schreibe(f'lexikon/{lang}.json', lex)

KI = {'was': 'Grundformen und Bestimmungen', 'name': 'einmalig von KI erstellt, mit den Wörterbüchern und, soweit die Formen dort vorkommen, mit dem Neuen Testament der PROIEL-Baumbank verglichen', 'u': 'https://github.com/proiel/proiel-treebank', 'liz': 'Vergleich, keine Übernahme'}
def baue(id_, stelle, titel, tabelle, sb, ub, c, verse):
    tab = [z.rstrip('\n').split('\t') for z in open(os.path.join(HIER, tabelle), encoding='utf-8') if z.strip() and z[0] != '#']; tab = [z + [''] * (7 - len(z)) for z in tab]
    for lang, autor, hole, eng, quellen in (
        ('grc', 'Septuaginta', lambda v: swete(sb, c, v), lambda v: BRENTON[f'{sb}.{c}:{v}'], [
            {'was': 'Text', 'name': 'The Old Testament in Greek, hg. von Henry Barclay Swete (Cambridge 1909–1930), nach BibleBento', 'u': 'https://github.com/eliranwong/LXX-Swete-1930', 'liz': 'Werk gemeinfrei; Fassung GPL 3'}, KI,
            {'was': 'Übersetzung', 'wer': 'Lancelot Brenton, 1851 (englisch, aus der Septuaginta)', 'lang': 'en', 'name': 'Lancelot C. L. Brenton, The Septuagint Version of the Old Testament (1851)', 'u': f'https://ebible.org/eng-Brenton/{ub}{c:02d}.htm', 'liz': 'gemeinfrei'}]),
        ('la', 'Vulgata', lambda v: vulgata(ub, c, v), lambda v: re.sub(r'\s+([,.;:?!])', r'\1', usfx('eng-dra.usfx.xml', ub, c, v)), [
            {'was': 'Text', 'name': 'Vulgata Clementina (Clementine Text Project), nach open-bibles; æ als ae geschrieben', 'u': 'https://github.com/seven1m/open-bibles/blob/master/lat-clementine.usfx.xml', 'liz': 'gemeinfrei'}, KI,
            {'was': 'Übersetzung', 'wer': 'Douay-Rheims, Ausgabe 1899 (englisch, aus der Vulgata)', 'lang': 'en', 'name': 'Douay-Rheims-Bibel (1899)', 'u': 'https://github.com/seven1m/open-bibles/blob/master/eng-dra.usfx.xml', 'liz': 'gemeinfrei'}])):
        sek = [{'ref': f'{c},{v}', 'ue': [eng(v)], 'z': [{'nr': str(v), 'w': woerter(lang, v, hole(v), [z for z in tab if z[0] == lang and z[1] == str(v)])}]} for v in verse]
        schreibe(f'texte/{id_}-{lang}.json', {'id': f'{id_}-{lang}', 'lang': lang, 'titel': titel, 'autor': autor, 'werk': stelle, 'datum': None, 'annotiert': True, 'ki': True, 'vers': False, 'pointe': None, 'bild': None, 'quellen': quellen, 'sek': sek})
        ergaenze(lang, {z[3] for z in tab if z[0] == lang})
# Brenton 1851, abgeglichen mit ccel.org und biblehub.com
BRENTON = {f'Gen.1:{i}': t for i, t in enumerate(['In the beginning God made the heaven and the earth.', 'But the earth was unsightly and unfurnished, and darkness was over the deep, and the Spirit of God moved over the water.', 'And God said, Let there be light, and there was light.',
  'And God saw the light that it was good, and God divided between the light and the darkness.', 'And God called the light Day, and the darkness he called Night, and there was evening and there was morning, the first day.'], 1)}
baue('genesis-1-1', 'Genesis 1,1–5', 'Der erste Tag', 'genesis_1_1.tsv', 'Gen', 'GEN', 1, range(1, 6))
