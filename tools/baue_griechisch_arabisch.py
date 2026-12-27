#!/usr/bin/env python3
"""Erzeugt die griechischen und arabischen Daten. Aufruf: python3 -I baue_griechisch_arabisch.py QUELLENORDNER PAPE.json
PAPE.json: {Schlüssel: [[Stichwort, Text], …]}, ausgelesen aus dem Pape-Wörterbuch (siehe QUELLEN.md).
Es wird nichts geraten: Fehlt eine Angabe oder passt etwas nicht, bricht das Skript ab."""
import glob, html, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from urllib.parse import quote
Q = os.path.abspath(sys.argv[1]); HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'data'); MAX = 2400
def lies(p): return open(os.path.join(Q, p), encoding='utf-8').read()
def schreibe(p, o):
    p = os.path.join(ZIEL, p); json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(os.path.basename(p), os.path.getsize(p))
def kurz(t, m=MAX): return (t, False) if len(t) <= m else (t[:t.rfind(' ', 0, m)] + ' …', True)
def klar(x): return re.sub(r' ([,.;:)\]])', r'\1', re.sub(r'([(\[]) ', r'\1', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))))).strip()
def tabelle(n): return [z.rstrip('\n').split('\t') for z in open(os.path.join(HIER, n), encoding='utf-8') if z.strip() and z[0] != '#']
def nk(t): return ''.join(c for c in unicodedata.normalize('NFD', t).lower() if c.isalpha() and c != 'ʼ').replace('ς', 'σ').replace('ϑ', 'θ')

# ================================================================ Griechisch
KAS = dict(n='Nominativ', g='Genitiv', d='Dativ', a='Akkusativ', v='Vokativ'); NUM = dict(s='Singular', p='Plural', d='Dual'); GEN = dict(m='maskulin', f='feminin', n='neutrum')
TEM = dict(p='Präsens', i='Imperfekt', a='Aorist', r='Perfekt', f='Futur'); MOD = dict(i='Indikativ', s='Konjunktiv', o='Optativ', m='Imperativ'); DIA = dict(a='Aktiv', p='Passiv', m='Medium', e='Medium/Passiv')
ART = dict(n='Substantiv', a='Adjektiv', p='Pronomen', l='Artikel, hier hinweisend', d='Adverb', r='Präposition', c='Konjunktion', g='Partikel')
def form_grc(tag, lem):
    a, per, num, tem, mod, dia, gen, kas, grad = tag; nom = [KAS.get(kas, ''), NUM.get(num, ''), GEN.get(gen, '')]
    if a == 'v':
        if mod == 'p': t = ['Partizip ' + TEM[tem], DIA[dia]] + nom
        elif mod == 'n': t = ['Infinitiv ' + TEM[tem], DIA[dia]]
        else: t = [per + '. Person ' + NUM[num], ' '.join([MOD[mod], TEM[tem], DIA[dia]])]
    elif a in 'nap': t = ['Possessivpronomen' if lem in ('ὅς', 'ἑός', 'ἐμός') else ART[a]] + nom + ([{'s': 'Superlativ', 'c': 'Komparativ'}[grad]] if grad in 'sc' else [])
    elif a == 'l': t = [ART[a]] + nom
    else: t = [ART[a]]
    return ', '.join(x for x in t if x)
# (Vers, Form) -> (Grundform, Tag, Begründung)
KORR = {
 (466, 'ου'): ('ὅς', 'a-s---mg-', 'Besitzanzeigendes ὅς, bezogen auf παιδός; die Baumbank lässt das Wort unbestimmt.'),
 (470, 'απ'): ('ἀπό', 'r--------', None),
 (472, 'κρατοσ'): ('κράς', 'n-s----g-', 'Das Genus ist bei diesem Wort meist nicht zu erkennen (Liddell-Scott-Jones), auch hier nicht; die Baumbank nennt feminin.'),
 (472, 'ειλετο'): ('αἱρέω', 'v3saim---', 'Medium: Hektor nimmt sich den Helm selbst ab. Die Baumbank lässt das Genus verbi offen.'),
 (472, 'εκτωρ'): ('Ἕκτωρ', 'n-s---mn-', 'Der Name ist maskulin; die Baumbank nennt feminin.'),
 (474, 'ον'): ('ὅς', 'a-s---ma-', 'Besitzanzeigendes ὅς, wie οὗ in V. 466; die Baumbank führt es unter der Nebenform ἑός.'),
 (476, 'γενεσθαι'): ('γίγνομαι', 'v--anm---', 'Aorist Medium; die Baumbank lässt das Genus verbi offen.'),
 (481, 'φρενα'): ('φρήν', 'n-s---fa-', 'Akkusativ Singular von φρήν, ἡ; die Baumbank nennt Plural neutrum.'),
 (483, 'η'): ('ὁ', 'p-s---fn-', 'Hier das hinweisende ἡ („sie“); die Baumbank führt es unter ὅς.'),
}
KORR = {k: v for k, v in KORR.items() if v[2]}
HINWEIS = {
 (466, 'παιδοσ'): 'Genitiv, weil ὀρέξασθαι bei Homer den Genitiv des Ziels regiert.',
 (467, 'παισ'): 'πάϊς ist die unkontrahierte epische Form von παῖς.',
 (469, 'ιππιοχαιτην'): 'Steht wie ein Beiwort bei λόφον.',
 (470, 'δεινον'): 'Adverbial gebraucht: „furchtbar“ (nicken).',
 (471, 'εκ'): 'Gehört zu ἐγέλασσε (Tmesis): „lachte auf“.', (471, 'εγελασσε'): 'ἐκ … ἐγέλασσε gehört zusammen (Tmesis): „lachte auf“. Singular trotz zweier Subjekte.',
 (478, 'βιην'): 'Akkusativ der Beziehung: gut „an Kraft“.', (479, 'πολλον'): 'Adverbial beim Komparativ: „um vieles“.',
 (480, 'ανιοντα'): 'Akkusativ: gemeint ist der Heimkehrende, von dem man so spricht.',
 (481, 'χαρειη'): 'Der Form nach Passiv, der Bedeutung nach „sich freuen“.', (481, 'φρενα'): None,
 (484, 'δακρυοεν'): 'Adverbial bei γελάσασα: „unter Tränen“.'}
UMBEN = {'ὡς': None, 'δάιος': 'δήιος', 'ἀτάρ': 'αὐτάρ', 'πέρ': 'περ', 'ζεύς': 'Ζεύς'}
BU = dict(zip('abgdezhqiklmncoprstufxyw', 'αβγδεζηθικλμνξοπρστυφχψω')); DI = {')': '\u0313', '(': '\u0314', '/': '\u0301', '\\': '\u0300', '=': '\u0342', '|': '\u0345', '+': '\u0308'}
def beta(t):
    o = []; gross = ''; i = 0; t = html.unescape(t)
    while i < len(t):
        c = t[i]
        if c == '*':
            i += 1; vor = ''
            while i < len(t) and t[i] in DI: vor += DI[t[i]]; i += 1
            if i < len(t): o.append(BU.get(t[i], t[i]).upper() + vor); i += 1
            continue
        if c in BU: o.append(BU[c])
        elif c in DI and o and (o[-1][0].isalpha() or o[-1][-1] in DI.values()): o.append(DI[c])
        elif c in '_^': pass
        elif c == "'": o.append('ʼ')
        else: o.append(c)
        i += 1
    return re.sub(r'σ(?![\u0300-\u0345]*[α-ωʼ])', 'ς', unicodedata.normalize('NFC', ''.join(o)))
def pape_adresse(schluessel, text):   # Zeno benennt die Seiten nach dem gedruckten Stichwort (ἀ-όρᾱτος, ΚΑΛός), Zeichen für Zeichen
    w = text.split(); nr = re.search(r'\[(\d)\]', schluessel); w = [x for x in w if not re.fullmatch(r'\[\d\]', x)]
    k = (w[1] if len(w) > 1 and nk(w[1]) == nk(w[0]) else w[0]).rstrip(',.;:'); return 'http://www.zeno.org/Pape-1880/A/' + quote(k + (f'+[{nr[1]}]' if nr else ''), safe='+')
def lsj_text(x):
    x = re.sub(r'(<[^>]*lang="greek"[^>]*>)([^<]*)', lambda m: m[1] + beta(m[2]), x); return klar(x)

def griechisch():
    tb = {}
    for s in ET.parse(os.path.join(Q, 'agldt/v2.0/Greek/nonArethusaCompliant/tlg0012.tlg001.perseus-grc1.tb.xml')).getroot().iter('sentence'):
        for w in s.iter('word'):
            m = re.search(r':6\.(\d+)$', w.get('cite') or '')
            if m and 466 <= int(m[1]) <= 484 and w.get('postag')[0] != 'u': tb.setdefault(int(m[1]), []).append((w.get('form'), w.get('lemma'), w.get('postag')))
    x = lies('grc/il.grc2.xml'); x = x[x.index('subtype="Book" n="6"'):]
    tab = {z[0]: z[1:] for z in tabelle('griechisch_lemmata.tsv')}; zeilen, benutzt, korr = {}, {}, set()
    for v in range(466, 485):
        z = klar(re.search(r'<l n="%d">(.*?)</l>' % v, x, re.S)[1]); z = z.replace('ʼ', '’'); offen = tb[v][:]; ws = []
        for m in re.finditer(r'([^\w]*)([\w’\u0300-\u036f]+)([^\w]*)', z):
            f, lem, tag = offen.pop(0); vor, w, nach = m.groups(); k = nk(w); assert nk(f) == k, (v, f, w); st, note = 'a', HINWEIS.get((v, k))
            lem = UMBEN.get(lem) or lem
            if (v, k) in KORR: lem, tag, note = KORR[(v, k)]; st = 'b'; korr.add((v, k))
            if nk(lem) == 'ωσ': lem = 'ὥς' if tag[0] == 'd' and v != 477 else 'ὡς'
            assert lem in tab, (v, w, lem); benutzt[lem] = 1
            p = {'f': w, 'l': lem, 'm': [form_grc(tag, lem)], 'g': tab[lem][3], 's': st}
            if note: p['n'] = note
            ws.append({'v': vor, 'n': nach or ' ', 'p': [p]})
        assert not offen, offen; zeilen[v] = ws
    assert korr == set(KORR), set(KORR) - korr; assert set(tab) == set(benutzt), set(tab) ^ set(benutzt)
    pape = {}
    for l in json.load(open(sys.argv[2])).values():
        for a in l: pape.setdefault(a[0], a[1])
    pn = {}
    for k in pape: pn.setdefault(unicodedata.normalize('NFC', k), k); pn.setdefault(nk(k) if nk(k) not in pn else k, k)
    lsj = {}
    for f in sorted(glob.glob(os.path.join(Q, 'perseus-lexica/CTS_XML_TEI/perseus/pdllex/grc/lsj/*eng*.xml'))):
        for m in re.finditer(r'<entryFree\b[^>]*key="([^"]*)"[^>]*>(.*?)</entryFree>', open(f, encoding='utf-8').read(), re.S): lsj.setdefault(m[1], m[2])
    lex = {}
    for lem in tab:
        h, pk, lk, _ = tab[lem]; d = []
        if pk != '-':
            k = pn.get(unicodedata.normalize('NFC', pk)) or pn[nk(pk)]; t = re.sub(r'\s+', ' ', pape[k]).strip(); t = re.sub(r' ([,.;:)])', r'\1', t.replace('ϑ', 'θ'))
            e = t.split(' ')[0]; t = t[len(e):].strip() if t[len(e):].strip().startswith(e[:1]) or '-' in t[:40] or nk(t.split(' ')[1] if ' ' in t else '') == nk(e) else t
            t, ab = kurz(t); d.append({'q': 'pape', 'u': pape_adresse(k, pape[k]), 't': t, 'k': ab})
        t, ab = kurz(lsj_text(lsj[lk])); d.append({'q': 'lsj', 'u': 'http://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0057:entry=' + quote(lk), 't': t, 'k': ab}); lex[lem] = {'h': h, 'd': d}
    voss = open(os.path.join(HIER, 'voss_ilias_6_466.txt'), encoding='utf-8').read().splitlines(); assert len(voss) == 19
    schreibe('lexikon/grc.json', lex)
    schreibe('texte/ilias-6-466.json', {'id': 'ilias-6-466', 'lang': 'grc', 'titel': 'Hektor und sein Sohn', 'autor': 'Homer', 'werk': 'Ilias 6,466–484', 'datum': None, 'annotiert': True, 'vers': True, 'pointe': None, 'bild': None, 'quellen': [
       {'was': 'Text', 'name': 'Homeri Opera, hg. von D. B. Monro und T. W. Allen (Oxford 1908–1920), nach Perseus', 'u': 'https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0012/tlg001/tlg0012.tlg001.perseus-grc2.xml', 'liz': 'CC BY-SA 4.0'},
       {'was': 'Grundformen und Bestimmungen', 'name': 'Ancient Greek and Latin Dependency Treebank 2.0, von uns an einzelnen Stellen berichtigt (am Wort vermerkt)', 'u': 'https://github.com/PerseusDL/treebank_data', 'liz': 'CC BY-SA 3.0 US'},
       {'was': 'Übersetzung', 'wer': 'Johann Heinrich Voß', 'name': 'Johann Heinrich Voß, Ilias, nach Projekt Gutenberg-DE (Ausgabe Insel 1990)', 'u': 'https://projekt-gutenberg.org/authors/homer/books/ilias/chapter/20', 'liz': 'gemeinfrei'}],
      'sek': [{'ref': f'6,{a}–{b}', 'ue': voss[a - 466:b - 465], 'z': [{'nr': str(v), 'w': zeilen[v]} for v in range(a, b + 1)]} for a, b in [(466, 470), (471, 475), (476, 481), (482, 484)]]})
    return lex

# ================================================================ Arabisch
AB = {'A': 'ا', 'b': 'ب', 't': 'ت', 'v': 'ث', 'j': 'ج', 'H': 'ح', 'x': 'خ', 'd': 'د', '*': 'ذ', 'r': 'ر', 'z': 'ز', 's': 'س', '$': 'ش', 'S': 'ص', 'D': 'ض', 'T': 'ط', 'Z': 'ظ', 'E': 'ع', 'g': 'غ', 'f': 'ف', 'q': 'ق', 'k': 'ك', 'l': 'ل', 'm': 'م', 'n': 'ن',
      'h': 'ه', 'w': 'و', 'y': 'ي', 'Y': 'ى', 'p': 'ة', "'": 'ء', 'a': '\u064e', 'u': '\u064f', 'i': '\u0650', 'F': '\u064b', 'N': '\u064c', 'K': '\u064d', '~': '\u0651', 'o': '\u0652', '`': '\u0670', '_': '', '@': ''}
def arab(t):
    t = html.unescape(t)
    for a, b in (('A^', 'أ'), ('A_', 'إ'), ('w^', 'ؤ'), ('y^', 'ئ'), ('Y^', 'ئ'), ('A=', 'آ'), ('A@', 'ٱ')): t = t.replace(a, b)
    return ''.join(AB.get(c, c) for c in t)
STAMM = {'1': 'I', '2': 'II', '3': 'III', '4': 'IV'}; KA = dict(NOM='Nominativ', GEN='Genitiv', ACC='Akkusativ'); MO = dict(IND='Indikativ', JUS='Apokopat (Jussiv)', SUBJ='Konjunktiv')
def pers(c): return f"{c[0]}. Person {dict(M='maskulin', F='feminin')[c[1]]} {dict(S='Singular', P='Plural')[c[2]]}"
ADJ = {'20': ('مُبارَك', 'Partizip Passiv (III. Stamm) als Adjektiv, Genitiv, Singular, feminin, indeterminiert', 'Beiwort zu شَجَرَةٍ; die Annotation nennt nur ein Substantiv.'),
       '23': ('شَرْقِيّ', 'Adjektiv, Genitiv, Singular, feminin, indeterminiert', 'Beiwort, bezogen auf den Ölbaum; die Annotation nennt nur ein Substantiv.'),
       '25': ('غَرْبِيّ', 'Adjektiv, Genitiv, Singular, feminin, indeterminiert', 'Beiwort, bezogen auf den Ölbaum; die Annotation nennt nur ein Substantiv.')}
NOTIZ = {'26': 'كَادَ steht mit einem zweiten Verb im Indikativ: „fast (leuchtet es)“.', '31': 'Nach لَمْ steht der Apokopat; die Bedeutung ist Vergangenheit.', '44': None}
CSTR = {'2', '5', '46'}   # Genitivverbindung ohne Suffix
def form_ar(w, tags, folgt_suffix, nach_artikel):
    T = tags.split('|'); K = {t.split(':')[0]: t.split(':')[1] for t in T if ':' in t}; k = next((KA[t] for t in T if t in KA), '')
    if 'VF' in K:
        assert 'IMPF' in T; return f"Verb, {STAMM[K['VF']]}. Stamm, {MO[K['MOOD']]} Imperfekt {'Passiv' if 'PASS' in T else 'Aktiv'}, {pers(next(t for t in T if re.fullmatch('[123][MF][SP]', t)))}"
    if 'DET' in T: return 'bestimmter Artikel'
    if 'PRON' in T: return 'Suffixpronomen, ' + pers(T[-1])
    if 'REL' in T: return 'Relativpronomen'
    if 'ACC' in T and 'FAM:إِنّ' in T: return 'Partikel, danach Akkusativ'
    if 'CONJ' in T: return 'Konjunktion'
    if 'NEG' in T: return 'Verneinungspartikel'
    if 'COND' in T: return 'Konjunktion, irreale Bedingung'
    if T[0] == 'P': return 'Präposition, danach Genitiv'
    if 'PN' in T: return 'Eigenname, ' + k
    g = next(t for t in T if re.fullmatch('M|F|[MF][SP]', t)); num = 'Plural' if g[1:] == 'P' else 'Singular'
    det = 'indeterminiert' if 'INDEF' in T else 'determiniert (Artikel)' if nach_artikel else 'status constructus' if folgt_suffix or w in CSTR else None
    assert det, (w, tags); return ', '.join(['Adjektiv' if 'ADJ' in T else 'Substantiv', k, num, 'maskulin' if g[0] == 'M' else 'feminin', det])

def arabisch():
    N = lambda x: unicodedata.normalize('NFC', x); tab = {N(z[0]): z[1:] for z in tabelle('arabisch_lemmata.tsv')}; W = {}
    for z in lies('ar/qm/quran-morphology.txt').splitlines():
        if z.startswith('24:35:'): o, f, _, t = z.split('\t'); _, _, w, _ = o.split(':'); W.setdefault(int(w), []).append((f, t))
    assert len(W) == 48; ws, ben = {}, {}
    for w, segs in W.items():
        ps = []
        for i, (f, t) in enumerate(segs):
            lem = re.search(r'LEM:([^|]+)', t); lem = 'ه' if 'PRON' in t.split('|') else lem[1]
            if N(lem) == N('أَوْقَدُ'): lem = 'أَوْقَدَ'
            suf = i + 1 < len(segs) and 'PRON' in segs[i + 1][1]; art = i > 0 and 'DET' in segs[i - 1][1]; p = {'f': f}; st = 'a'; n = NOTIZ.get(str(w)) if t.split('|')[0] == 'IMPF' else None
            if str(w) in ADJ: lem, fm, n = ADJ[str(w)]; st = 'b'
            else: fm = form_ar(str(w), t, suf, art)
            lem = N(lem); assert lem in tab, (w, f, lem); ben[lem] = 1; p.update({'l': lem, 'm': [fm], 'g': tab[lem][4], 's': st})
            if n: p['n'] = n
            ps.append(p)
        ws[w] = {'v': '', 'n': ' ', 'p': ps}
    assert set(tab) == set(ben), set(tab) ^ set(ben)
    lane = {}
    for f in sorted(glob.glob(os.path.join(Q, 'lane/*.xml'))):
        for m in re.finditer(r'<entryFree id="([^"]*)"[^>]*>(.*?)</entryFree>', open(f, encoding='utf-8', errors='replace').read(), re.S): lane.setdefault(m[1], (os.path.basename(f), m[2]))
    lex = {}
    for l, (h, wz, lid, ab_, _) in tab.items():
        datei, x = lane[lid]; roh = klar(x); schnitt = None
        def um(y):
            y = re.sub(r'<orth[^>]*>\s*\*\s*</orth>|<orth extent="full" lang="ar">[^<]*</orth>', '', y); y = re.sub(r'(<(?:orth|foreign)[^>]*lang="ar"[^>]*>)([^<]*)', lambda m: m[1] + arab(m[2]), y)
            y = re.sub(r'<(?:itype)[^>]*>[^<]*</itype>', '', y); return re.sub(r'\s*―?\s*-[A-Za-z]\d+-\s*', ' — ', re.sub(r'\s*↓\s*', ' ', klar(y)))
        t = um(x).lstrip('*—, ')
        if ab_ != '-':
            i = re.sub('<[^>]+>', '', x).find(ab_); assert i > 0, l; a = arab(ab_); j = t.find(a); assert j > 0, (l, a); t = kurz(t, 420)[0] + ' [gekürzt] ' + kurz(t[j:], 1500)[0]; gek = True
        else: t, gek = kurz(t)
        lex[l] = {'h': h, **({'wz': wz} if wz != '–' else {}), 'd': [{'q': 'lane', 'u': 'https://github.com/laneslexicon/lexicon_xml/blob/master/' + quote(datei), 't': t, 'k': gek}]}
    r = open(os.path.join(HIER, 'rueckert_24_35.txt'), encoding='utf-8').read().splitlines(); assert len(r) == 13
    schreibe('lexikon/ar.json', lex)
    schreibe('texte/koran-24-35.json', {'id': 'koran-24-35', 'lang': 'ar', 'titel': 'Der Lichtvers', 'autor': 'Koran', 'werk': 'Sure 24 (an-Nūr), Vers 35', 'datum': None, 'annotiert': True, 'vers': False, 'pointe': None, 'bild': None, 'quellen': [
       {'was': 'Text, Grundformen und Bestimmungen', 'name': 'Quranic Arabic Corpus 0.4 (© 2011 Kais Dukes)', 'u': 'https://corpus.quran.com', 'liz': 'GNU-Lizenz, Nennung und Link verlangt'},
       {'was': 'Bearbeitung', 'name': 'überarbeitete Fassung von mustafa0x; von uns an drei Wörtern berichtigt (am Wort vermerkt)', 'u': 'https://github.com/mustafa0x/quran-morphology', 'liz': 'abgeleitet vom Corpus'},
       {'was': 'Übersetzung', 'wer': 'Friedrich Rückert, 1888 (postum)', 'name': 'Friedrich Rückert, Der Koran (1888), nach Wikipedia', 'u': 'https://de.wikipedia.org/wiki/Lichtvers', 'liz': 'gemeinfrei'}],
      'sek': [{'ref': f'24,35 ({n})', 'ue': r[a:b], 'z': [{'nr': '35' if n == 1 else '', 'w': [ws[i] for i in range(x, y + 1)]}]} for n, (a, b, x, y) in enumerate([(0, 3, 1, 9), (3, 5, 10, 16), (5, 7, 17, 25), (7, 11, 26, 40), (11, 13, 41, 48)], 1)]})
    return lex
g, a = griechisch(), arabisch()
if '-v' in sys.argv:
    for L in (g, a):
        for k, e in L.items(): print(k, '|', e['h'], '|', *[x['t'][:95] for x in e['d']], sep=' # ')
