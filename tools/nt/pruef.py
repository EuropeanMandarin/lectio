from teil1 import *
import functools
TO='/home/claude/lectio/tools/nt/'
nk=lambda t:''.join(c for c in U.normalize('NFD',t).lower() if c.isalpha()).replace('ς','σ').replace('ϑ','θ')
PAPE=defaultdict(list); [PAPE[nk(a[0])].append(a) for x in json.load(open('/home/claude/tools/pape.json')).values() for a in x]
n2=lambda t:re.sub(r'[^a-z]','',''.join(c for c in U.normalize('NFD',t).lower() if not U.combining(c))).replace('j','i')
GEO=defaultdict(list); [GEO[n2(a[0])].append(a) for x in json.load(open('/home/claude/tools/geo.json')).values() for a in x]
def de(s): return re.sub(r'(?<=[a-zäöü])[-¬]\s+(?=[a-zäöü])','',s).lower().replace('ß','ss').replace('th','t').replace('ä','a').replace('ö','o').replace('ü','u')
@functools.lru_cache(20000)
def tok(s): return tuple(set(re.findall(r'[a-zé]+',de(s))))
FW=set('sich der die das im in an zu ein eine einer so mit und auf aus vor von bei etwas wie als es ist sein haben machen dass'.split())
def drin(w,T):
    w=de(w); n=len(w) if len(w)<=4 else max(4,len(w)-2)
    return any(t[:n]==w[:n] or (len(w)>7 and t.endswith(w[-6:]) and w[:4] in t) for t in T)
def teil_belegt(p,text):
    T=tok(text); ws=re.findall(r'[A-Za-zäöüßÄÖÜ]+',p); k=[w for w in ws if w.lower() not in FW] or ws
    return all(drin(w,T) for w in k)
# Verweise und Schreibungen, die in Pape/Georges anders lauten
AND=dict(z.split('=') for z in '''γίνομαι=γίγνομαι|γινώσκω=γιγνώσκω|ἀναγινώσκω=ἀναγιγνώσκω|ἐπιγινώσκω=ἐπιγιγνώσκω|παραγίνομαι=παραγίγνομαι|ἀποκρίνομαι=ἀποκρίνω|πορεύομαι=πορεύω|ἐκπορεύομαι=ἐκπορεύω|εἰσπορεύομαι=εἰσπορεύομαι|φοβέομαι=φοβέω|ἀνοίγω=ἀνοίγνυμι|πρεσβύτερος=πρέσβυς|εὐθέως=εὐθύς|πῦρ=πῦρ|πιάζω=πιέζω|ὀμνύω=ὄμνυμι|κρύπτω=κρύπτω|μιμνῄσκομαι=μιμνήσκω|προσκαλέομαι=προσκαλέω|ἐκλέγομαι=ἐκλέγω|ἐπιλαμβάνομαι=ἐπιλαμβάνω|κοιμάομαι=κοιμάω|γεύομαι=γεύω|ἀνέχομαι=ἀνέχω|ἐπαγγέλλομαι=ἐπαγγέλλω|ἐντέλλομαι=ἐντέλλω|ἀφίσταμαι=ἀφίστημι|ἐκπλήσσομαι=ἐκπλήσσω|προσλαμβάνομαι=προσλαμβάνω|κολλάομαι=κολλάω|σέβομαι=σέβω|καθαρίζω=καθαίρω|πράσσω=πράσσω|ἕνεκεν=ἕνεκα|κρείττων=κρείσσων|τεσσεράκοντα=τεσσαράκοντα|χρυσοῦς=χρύσεος|ἀμφότεροι=ἀμφότερος|φυλάσσω=φυλάσσω|λῃστής=λῃστής|εἴκοσι(ν)=εἴκοσι|μέχρι(ς)=μέχρι|οὕτω(ς)=οὕτως|ἔξεστι(ν)=ἔξειμι|ἀγαλλιάω=ἀγάλλω|περισσότερος=περισσός|χείρων=χείρων|ἐλάχιστος=ἐλαχύς|ἀλέκτωρ=ἀλέκτωρ|ἐνδύω=ἐνδύω|γρηγορέω=γρηγορέω|ἑκατοντάρχης=ἑκατοντάρχης|νίπτω=νίζω|παράγω=παράγω|αὐξάνω=αὔξω|ταχέως=ταχύς|ἀληθῶς=ἀληθής|καλῶς=καλός|κακῶς=κακός|ὁμοίως=ὅμοιος|παρεμβολή=παρεμβολή|ἔνατος=ἔνατος|κατεσθίω=κατεσθίω|ὀψία=ὄψιος|πετεινόν=πετεινός|ἀκολουθέω=ἀκολουθέω'''.split('|'))
def ak(t): return U.normalize('NFC',U.normalize('NFD',t.lower()).replace('\u0300','\u0301').replace('\u0304','').replace('\u0306','').replace('-','')).replace('ϑ','θ')
def aktiv(l):      # Medium oder Passiv als Grundform: der Artikel steht unter dem Aktiv
    return [re.sub(a,b,l) for a,b in((r'ομαι$','ω'),(r'ίθεμαι$','ίθημι'),(r'έλλομαι$','έλλω')) if re.search(a,l)]
def papeart(l):
    for k in (l,AND.get(l,l),l.split('(')[0],*aktiv(l)):
        r=PAPE.get(nk(k))
        if r:
            g=[a for a in r if ak(re.sub(r'\s*\[\d\]','',a[0]))==ak(k)]           # gleicher Akzent geht vor: οὐ nicht οὗ
            return g or r
    return []
def geoart0(l):
    r=[]
    for v in {re.sub(r'#\d','',l).replace('(','').replace(')',''),re.sub(r'\(\w+\)','',re.sub(r'#\d','',l))}: r+=GEO.get(n2(v),[])
    if not r:
        w=n2(l)
        for a,b in((r'^adn','ann'),(r'^adf','aff'),(r'^adp','app'),(r'^inp','imp'),(r'^inm','imm'),(r'^conp','comp'),(r'^conm','comm'),(r'^adquir','acquir'),(r'^adl','all'),(r'^adsu','assu'),(r'^adc','acc'),(r'^inl','ill'),(r'^inr','irr'),(r'^quot','cott'),(r'^cott','cot'),(r'^elem','eleem')):
            if re.search(a,w): r+=GEO.get(re.sub(a,b,w),[])
    return r
VERW=dict(x.split('=') for x in 'ab=a|faenum=fenum|harundo=arundo|septiens=septies|praesepium=praesepe|mortuus=morior|coepi=coepio|novissimus=novus|desertum=desero|altare=altaria|dext(e)ra=dexter|terraemotus=terra|grabattus=grabatus|proximum=propior|proximus=propior|primus=prior|evangelium=euangelium|evangelizo=euangelizo|tonitruum=tonitrus|benedictus=benedico|summus=superus|revertor=reverto|misereor=misereo|nequam=nequam|mane=mane|s(e)orsum=seorsus|benefacio=benefacio|Helias=Elias'.split('|'))
def geoart(l):
    r=geoart0(l) or GEO.get(n2(VERW.get(l,'')),[]) ; aus=list(r)
    for a in r:                                                    # Verweis „s. honos“: der Artikel, auf den Georges verweist
        t=re.sub(r'\s+',' ',a[1])
        if len(t)<140:
            m=re.search(r'(?:, |^)s\. ?(?:\d\. )?([A-Za-zāēīōūăĕĭŏŭȳ-]+)',t)
            if m: aus+=GEO.get(n2(m[1]),[])
    return aus
PR=re.sub(r'\s+',' ',open('/tmp/pr.txt',encoding='utf8').read())
def preuschen():
    A=[]
    for s,t in json.load(open(R+'preuschen_spalten.json')):
        for z in t.split('\n'):
            if not z.strip(): continue
            m=re.match(r'^\s*(?:[+*•«»·M\[\]][+*•\]]*\s?)?\s*([^\s,;]+)',z); e=len(z)-len(z.lstrip(' +*•«[]·')); k=nk(m[1]) if m else ''
            A.append([e,k,s,z.strip()])
        # Einzug je Spalte: der kleinste häufige Einzug ist die Stichwortebene
        A.append([None,None,None,None])
    aus=defaultdict(list); sp=[]; akt=None
    def spalte(sp,akt):
        c=Counter(x[0] for x in sp); 
        if not c: return akt
        basis=min(e for e,n in c.items() if n>=3) if any(n>=3 for n in c.values()) else min(c)
        for e,k,s,z in sp:
            if e<=basis+1 and re.match(r'[α-ω]{1,}',k): akt=[k,s,z]; aus[k].append(akt)
            elif akt: akt[2]+=' '+z if not akt[2].endswith('-') else '\n'+z
        return akt
    for x in A:
        if x[0] is None: akt=spalte(sp,akt); sp=[]
        else: sp.append(x)
    return {k:[(a[1],a[2].replace('-\n','')) for a in v] for k,v in aus.items()}
PRA=preuschen(); PRK=list(PRA)
def prart(l):
    k=nk(l.split('(')[0]); 
    if k in PRA: return PRA[k]
    c=[x for x in PRK if x[:1]==k[:1] or len(k)>5]; m=difflib.get_close_matches(k,c,1,.82); return PRA[m[0]] if m else []
def lies(f):
    d={}
    for x in open(TO+f,encoding='utf8').read().strip().split('|'):
        k,v=x.split('=',1); d.setdefault(k,v)
    return d
