"""Kern für das Alte Testament: Bestimmungen aus dem Neuen Testament übernehmen, das LASLA-Modell gegen Formenlexikon und Baumbank prüfen."""
from baue_nt import *
import subprocess, collections
CB='/home/claude/at/cb'; MOD='/home/claude/at/m/erg.json'
def holejs(p):
    s=subprocess.run(['git','-C',CB,'show','HEAD:'+p],capture_output=True,text=True).stdout; return json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
nf=lambda t:re.sub('[^a-z]','',''.join(c for c in U.normalize('NFD',t.replace('æ','ae').replace('œ','oe').replace('Æ','ae')).lower() if not U.combining(c)).replace('j','i').replace('v','u'))
# ---------- Schlüssel einer Bestimmung, unabhängig von der Quelle
def schl(s):
    f=lambda D:next((x for x in D if x in s),''); kas=f(['Nominativ','Genitiv','Dativ','Akkusativ','Ablativ','Vokativ','Lokativ']); num=f(['Singular','Plural'])
    if 'Infinitiv' in s: return ('Inf',f(['Präsens','Perfekt','Futur']),f(['Aktiv','Passiv']))
    if 'Gerundium' in s: return ('Ger',kas)
    if 'Gerundivum' in s: return ('Gdv',kas,num)
    if 'Partizip' in s: return ('Part',f(['Präsens','Perfekt','Futur']),kas,num)
    m=re.match(r'(\d)\. Person (Singular|Plural), (\w+) (Präsens|Imperfekt|Futur II|Futur|Perfekt|Plusquamperfekt)',s)
    if m: return ('V',)+m.groups()
    return ('N',kas,num) if kas else ('I',)
genus=lambda s:next((x for x in('Maskulinum','Femininum','Neutrum') if x in s),'')
# ---------- Formenlexikon (Whitaker) in Worten
WK=dict(nominative='Nominativ',genitive='Genitiv',dative='Dativ',accusative='Akkusativ',ablative='Ablativ',vocative='Vokativ',locative='Lokativ'); WN=dict(singular='Singular',plural='Plural'); WG=dict(masculine='Maskulinum',feminine='Femininum',neuter='Neutrum',common='')
WT={'future perfect':'Futur II','present':'Präsens','imperfect':'Imperfekt','future':'Futur','perfect':'Perfekt','pluperfect':'Plusquamperfekt'}; WM=dict(indicative='Indikativ',subjunctive='Konjunktiv',imperative='Imperativ'); WA={'noun':'Substantiv','adjective':'Adjektiv','pronoun':'Pronomen','number':'Zahlwort','conjunction':'Konjunktion','adverb':'Adverb','preposition':'Präposition','interjection':'Interjektion'}
def whit(e,a):
    kopf=e[0]; st=kopf.split(',')[0].split(' ')[0]; dep=bool(re.match(r'\w+r, ',kopf)); t,_,art=a.rpartition(' — '); t=t or ''; art=art or a; w=t.split()
    if a in WA: return st,WA[a]
    tm=next((WT[x] for x in WT if t.startswith(x+' ')),''); gen='Aktiv' if 'active' in w or dep else 'Passiv'
    if art=='verb':
        if 'infinitive' in w: return st,f'Infinitiv {tm} {gen}'
        md=next(WM[x] for x in w if x in WM); return st,f"{re.search(r'(\d)',t)[1]}. Person {WN[w[-1]]}, {md} {tm} {gen}"
    nom=[x for x in(next((WK[x] for x in w if x in WK),''),next((WN[x] for x in w if x in WN),''),next((WG[x] for x in w if x in WG),'')) if x]
    if art=='participle':
        if tm=='Futur' and 'passive' in w: return st,', '.join(['Gerundivum']+nom)
        return st,', '.join([f'Partizip {tm} {gen}']+nom)
    if art=='noun':
        g=re.search(r'\((M|F|N|C)\)',kopf); nom+= [{'M':'Maskulinum','F':'Femininum','N':'Neutrum'}[g[1]]] if g and g[1]!='C' else []
    if art=='preposition': return st,'Präposition'
    return st,', '.join([WA[art]]+nom)
def modell(x):
    K=dict(Nom='Nominativ',Gen='Genitiv',Dat='Dativ',Acc='Akkusativ',Abl='Ablativ',Voc='Vokativ',Loc='Lokativ').get(x['Case'],''); N=dict(Sing='Singular',Plur='Plural').get(x['Numb'],''); t=x['Mood_Tense_Voice'].split('|')+['','']
    T=dict(Pres='Präsens',Impa='Imperfekt',Fut='Futur',Perf='Perfekt',Pqp='Plusquamperfekt',FutAnt='Futur II').get(t[1],'')
    if t[0] in('Ind','Sub','Imp') and x['Person'] in '123': return ('V',x['Person'],N,dict(Ind='Indikativ',Sub='Konjunktiv',Imp='Imperativ')[t[0]],T)
    if t[0]=='Inf': return ('Inf',T,'Passiv' if t[2]=='Pass' else 'Aktiv')
    if t[0]=='Par': return ('Part',T,K,N)
    if t[0]=='Ger': return ('Ger',K)
    if x['pos'][:3] in('NOM','PRO','ADJ'): return ('N',K,N)
    if x['pos']=='VER': return None
    return ('I',)
def passt(k,m):      # leere Angaben des Modells schließen nichts aus
    return m is not None and k[0]==m[0] and all(a==b or not b for a,b in zip(k[1:],m[1:]))
