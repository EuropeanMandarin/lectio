#!/usr/bin/env python3
"""Baut das Neue Testament (griechisch, lateinisch, vier Übersetzungen) nach data/nt. Reihenfolge: nt_pruefe.py, dann dieses Skript. Quellen siehe QUELLEN.md."""
from pruef import *
import os, shutil
from urllib.parse import quote
ZIEL='/home/claude/lectio/data/'; NT=ZIEL+'nt/'
def js(o,p): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
# ---------- Verszählung: Vers einer Ausgabe -> Verse der gewöhnlichen Zählung (King James, Luther)
def shift(b,c,v,ab,d): return v>=ab
def can_vg(b,c,v,clem):
    x=(b,c)
    if x==('MAT',5) and v in(4,5): return [(c,9-v)]
    if x==('MAT',17): return [(17,14),(17,15)] if v==14 else [(17,v+1)] if v>14 else [(17,v)]
    if x==('MRK',4) and v==40: return [(4,40),(4,41)]
    if x==('MRK',8) and v==39: return [(9,1)]
    if x==('MRK',9): return [(9,v+1)]
    if x==('JHN',6): return [(6,v-1)] if v>=52 else [(6,v)]
    if x==('JHN',11) and v==56 and clem: return [(11,56),(11,57)]
    if x==('ACT',7): return [(7,55),(7,56)] if v==55 else [(7,v+1)] if v>55 else [(7,v)]
    if x==('ACT',14): return [(14,6),(14,7)] if v==6 else [(14,v+1)] if v>6 else [(14,v)]
    if x==('ACT',19) and v==40: return [(19,40),(19,41)]
    if x==('2CO',1) and v==23 and clem: return [(1,23),(1,24)]
    if x==('2CO',13): return [(13,12),(13,13)] if v==12 else [(13,14)] if v==13 else [(13,v)]
    if x==('PHP',1) and v in(16,17): return [(1,33-v)]
    if not clem and x==('1TH',4): return [(4,11),(4,12)] if v==11 else [(4,v+1)] if v>11 else [(4,v)]
    if not clem and x==('2TH',2): return [(2,10),(2,11)] if v==10 else [(2,v+1)] if v>10 else [(2,v)]
    if x==('REV',12) and v==18: return [(13,1)]
    return [(c,v)]
def can_grc(b,c,v):
    x=(b,c)
    if x==('ACT',19) and v==40: return [(19,40),(19,41)]
    if x==('2CO',13): return [(13,12),(13,13)] if v==12 else [(13,14)] if v==13 else [(13,v)]
    if x==('PHP',1) and v in(16,17): return [(1,33-v)]
    if x==('3JN',1) and v==15: return [(1,14)]
    if x==('REV',12) and v==18: return [(13,1)]
    return [(c,v)]
def can_tkw(b,c,v):                    # verrutschte Verse der digitalen Textbibel
    x=(b,c); T={('MAT',10):{6:[5],7:[6,7]},('MAT',11):{10:[9],**{i:[i-1] for i in range(11,17)},17:[16,17]},('MAT',14):{34:[34,35],35:[36]},('JHN',10):{41:[41,42]},('JHN',15):{25:[25,26,27]},('1CO',14):{39:[39,40]},
      ('JAS',5):{12:[12],13:[12],14:[13],15:[14],16:[15],17:[16],18:[17],19:[18],20:[19,20]},('1PE',1):{3:[2],**{i:[i-1] for i in range(4,17)},17:[15,16],18:[17],19:[17,18],20:[19,20]},('PHP',1):{16:[17],17:[16]},('2CO',13):{12:[12,13],13:[14]},('ACT',19):{40:[40,41]},('3JN',1):{15:[14]}}
    return [(c,i) for i in T.get(x,{}).get(v,[v])]
# ---------- Bestimmungen in Worten
KAS=dict(N='Nominativ',G='Genitiv',D='Dativ',A='Akkusativ',V='Vokativ',n='Nominativ',g='Genitiv',d='Dativ',a='Akkusativ',b='Ablativ',v='Vokativ'); NUM=dict(S='Singular',P='Plural',s='Singular',p='Plural')
GEN=dict(M='Maskulinum',F='Femininum',N='Neutrum',m='Maskulinum',f='Femininum',n='Neutrum',o='Maskulinum oder Neutrum',p='Maskulinum oder Femininum',r='Femininum oder Neutrum',q='alle Genera')
PG={'A-':'Adjektiv','C-':'Konjunktion','D-':'Adverb','I-':'Interjektion','N-':'Substantiv','P-':'Präposition','RA':'Artikel','RD':'Demonstrativpronomen','RI':'Interrogativ- oder Indefinitpronomen','RP':'Personalpronomen','RR':'Relativpronomen','V-':'Verb','X-':'Partikel'}
PL={'A-':'Adjektiv','Df':'Adverb','S-':'Artikel','Ma':'Grundzahl','Nb':'Substantiv','C-':'Konjunktion','Pd':'Demonstrativpronomen','F-':'Fremdwort, undekliniert','Px':'Indefinitpronomen','N-':'Partikel','I-':'Interjektion','Du':'Frageadverb','Pi':'Interrogativpronomen','Mo':'Ordnungszahl','Pp':'Personalpronomen','Pk':'Reflexivpronomen','Ps':'Possessivpronomen','Pt':'Possessivpronomen, reflexiv','R-':'Präposition','Ne':'Eigenname','Py':'Quantor','Pc':'Reziprokpronomen','Dq':'Relativadverb','Pr':'Relativpronomen','G-':'Subjunktion','V-':'Verb','X-':'nicht bestimmt'}
def form_g(pos,p):
    per,t,g,m,k,n,ge,st=p; T=dict(P='Präsens',I='Imperfekt',F='Futur',A='Aorist',X='Perfekt',Y='Plusquamperfekt').get(t,''); V=dict(A='Aktiv',M='Medium',P='Passiv').get(g,'')
    nom=[x for x in(KAS.get(k),NUM.get(n),GEN.get(ge)) if x]; gr={'C':'Komparativ','S':'Superlativ'}.get(st)
    if m=='N': return f'Infinitiv {T} {V}'
    if m=='P': return ', '.join([f'Partizip {T} {V}']+nom)
    if m!='-': return f"{per}. Person {NUM[n]}, "+dict(I='Indikativ',D='Imperativ',S='Konjunktiv',O='Optativ')[m]+f' {T} {V}'
    return ', '.join([PG[pos]]+([per+'. Person'] if per!='-' else [])+nom+([gr] if gr else []))
def form_l(pos,p):
    p=p.ljust(10,'-'); per,n,t,m,g,ge,k,st=p[:8]; T=dict(p='Präsens',i='Imperfekt',f='Futur',r='Perfekt',l='Plusquamperfekt',t='Futur II',u='Perfekt',s='Perfekt').get(t,''); V=dict(a='Aktiv',p='Passiv').get(g,'')
    nom=[x for x in(KAS.get(k),NUM.get(n),GEN.get(ge)) if x]; gr={'c':'Komparativ','s':'Superlativ'}.get(st)
    if m=='n': return re.sub(' +',' ',f'Infinitiv {T} {V}').strip()
    if m=='p': return ', '.join([re.sub(' +',' ',f'Partizip {T} {V}').strip()]+nom)
    if m=='d': return ', '.join(['Gerundium']+nom[:1])
    if m=='g': return ', '.join(['Gerundivum']+nom)
    if m=='u': return ', '.join(['Supinum']+nom[:1])
    if m in 'ism' and per in '123': return f"{per}. Person {NUM[n]}, "+dict(i='Indikativ',s='Konjunktiv',m='Imperativ')[m]+f' {T} {V}'.rstrip()
    return ', '.join([PL.get(pos,pos)]+([per+'. Person'] if per in '123' else [])+nom+([gr] if gr else []))
# ---------- Wörterbuchartikel
AS={}
t=open(R+'as/abbott-smith.tei.xml',encoding='utf8').read()
for m in re.finditer(r'<entry n="([^"|]*)[^"]*"[^>]*>(.*?)</entry>',t,re.S):
    x=re.sub(r'<note\b.*?</note>','',m[2],flags=re.S); f=re.search(r'<form>(.*?)</form>',x,re.S); kopf=rein(f[1]) if f else m[1]; kopf=re.sub(r'^[†\*‡\s]+','',kopf); kopf=re.split(r'\s*[\(\[:]',kopf)[0].strip(' ,;.')
    for k in m[1].split(','): AS.setdefault(ak(k.strip()),(kopf,rein(x))); AS.setdefault('~'+nk(k),(kopf,rein(x)))
print('Abbott-Smith',len(AS))
h=open(TO+'../baue_griechisch_arabisch.py',encoding='utf8').read(); ns={'re':re,'html':html,'unicodedata':U,'nk':nk,'quote':quote}; exec(h[h.index('BU = dict'):h.index('def lsj_text')],ns); pape_adresse=ns['pape_adresse']
def kurz(t,n):
    t=re.sub(r' ([,.;:)\]])',r'\1',re.sub(r'([(\[]) ',r'\1',re.sub(r'\s+',' ',html.unescape(t)))).strip(); return (t[:t.rfind(' ',0,n)]+' …',1) if len(t)>n else (t,0)
def A(q,u,t,n=1000): t,k=kurz(t,n); return {'q':q,'u':u,'t':t,**({'k':1} if k else {})}
def ohne(k,t,norm):
    w=t.split(); return ' '.join(w[1:]) if len(w)>1 and norm(w[0])==norm(w[1]) else t
def nachbeleg(l,arts,lang):      # bei gleichlautenden Wörtern zuerst der Artikel, der die Kurzbedeutung belegt
    g=lies('nt_%s.txt'%lang).get(l,'').split(', '); return sorted(arts,key=lambda a:-sum(teil_belegt(p,a[1]) for p in g if p)) if len(arts)>1 else arts
lies=functools.lru_cache(4)(lies)
def lex_g(l):
    r=[]
    for a in nachbeleg(l,papeart(l),'grc')[:2]:
        if len(a[1].split())>3: r.append(A('pape',pape_adresse(a[0],a[1]),ohne(a[0],a[1].replace('ϑ','θ'),nk)))
    k=AS.get(ak(l)) or AS.get(ak(l.split('(')[0])) or AS.get('~'+nk(l.split('(')[0])) or next((AS[ak(x)] for x in aktiv(l) if ak(x) in AS),None); kopf=re.sub(r'\(\w+\)','',l)
    if k:
        r.append(A('as','https://github.com/translatable-exegetical-tools/Abbott-Smith',k[1]))
        for z in re.split(r',\s*| (?=-)',k[0])[1:]:                 # nur die Endungen: ἀγάπη, -ης, ἡ
            z=z.strip()
            if z==l: continue
            if re.fullmatch(r'-?[\u0370-\u03ff\u1f00-\u1fff]{1,12}',z): kopf+=', '+z
            else: break
    return kopf,r
def lex_l(l):
    r=[]; kopf=re.sub(r'#\d','',l)
    for i,a in enumerate(nachbeleg(l,geoart(l),'la')[:2]):
        m=re.match(r'(.+)\((\d)\)$',a[0]); u='http://www.zeno.org/Georges-1913/A/'+(quote(m[1])+f'+%5B{m[2]}%5D' if m else quote(a[0])); t=a[1].strip(); t=t[len(a[0]):].strip() if t.startswith(a[0]) else t; t=re.sub(r'^(\S+) \d (?=,)',r'\1 ',t)
        r.append(A('georges',u,t))
        if i==0:
            z=re.sub(r'\s+',' ',re.sub(r' ,',',',re.sub(r'\([^)]*\)','',t))).split(',') ; w=z[0].strip().replace('-',''); aus=[]
            if ' ' not in w and n2(w)[:3]==n2(l)[:3]:
                for y in z[1:]:
                    y=y.strip(); y0=y.split(' ')[0] if re.match(r'[mfn]\. ?',y) else y
                    if re.match(r'[mfn]\.',y): aus.append(y[:2]); break
                    if y in('um',) and aus==['a']: aus.append(y); break
                    if y in('a','e','ae') or re.fullmatch(r'\w{0,9}(?:tum|sum|ctum|ere|are|ris|nis|tis|dis|cis|ius|is|uī|ui|ātus sum|tus sum|sus sum)',y) or (re.search('[āēīōūȳ]',y) and re.fullmatch(r'\w{1,9}(?: sum)?',y)): aus.append(y)
                    else: break
                    if y in('āre','ēre','ere','īre','ārī','ērī','īrī','are','esse','ferre'): break
                kopf=', '.join([w]+aus)
    return kopf,r or ls(l)
LSH=open('/home/claude/dl/perseus-lexica/CTS_XML_TEI/perseus/pdllex/lat/ls/lat.ls.perseus-eng2.xml',encoding='utf8').read(); LS=defaultdict(list)
for m in re.finditer(r'<entryFree\b[^>]*?key="([^"]*)"[^>]*>(.*?)</entryFree>',LSH,re.S): LS[n2(m[1])].append((m[1],m[2]))
beta=ns['beta']
def ls(l):         # Lewis & Short nur, wo Georges in der digitalen Fassung fehlt
    r=[]
    for k,x in (LS.get(n2(l)) or LS.get(n2(l[:-1]+'us') if l[-1:]=='i' else '') or [])[:1]:
        x=re.sub(r'(<[^>]*lang="greek"[^>]*>)([^<]*)',lambda m:m[1]+beta(m[2]) if re.search(r'[/\\=()]',m[2]) else m[0],x); r.append(A('ls','http://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0059:entry='+quote(k),re.sub('<[^>]+>','',x)))
    return r
# ---------- Bau
BED=json.load(open(R+'bedeutungen.json'))
def main():
    shutil.rmtree(NT,ignore_errors=True)
    gr=griechisch(); cl,la,_=latein(); tk={k:v for k,v in tkw().items() if k[0] in B}; lu=osis('deu-luther1912.osis.xml'); kj=osis('eng-kjv.osis.xml'); dr=usfx('eng-dra.usfx.xml')
    U_={'tkw':(tk,can_tkw),'lu':(lu,lambda b,c,v:[(c,v)]),'kjv':(kj,lambda b,c,v:[(c,v)]),'dra':(dr,lambda b,c,v:can_vg(b,c,v,False))}
    inv={n:defaultdict(list) for n in U_}
    for n,(T,f) in U_.items():
        for (b,c,v) in sorted(T): [inv[n][b,x].append((c,v)) for x in f(b,c,v)]
    stat=Counter(); LEM={}; kap={}
    CAN={'grc':can_grc,'la':lambda b,c,v:can_vg(b,c,v,True)}; TX={'grc':gr,'la':la}; IV={l:defaultdict(list) for l in TX}
    for l in TX:
        for (b,c,v) in sorted(TX[l]): [IV[l][b,x].append((c,v)) for x in CAN[l](b,c,v)]
    for l in TX:
        C=Counter()
        for k,ws in TX[l].items():
            for w in ws:
                if l=='grc': C.update([w[1]] if w[1] else [])
                elif w[3]: C.update({x[1] for x in w[3][1]} if w[3][0]=='L' else [x[1] for x in w[3][1]])
        lem={x:i for i,(x,_) in enumerate(C.most_common())}; F={}; fid=lambda s:F.setdefault(s,len(F)); LEM[l]=(lem,C)
        for b in B:
            for c in sorted({k[1] for k in TX[l] if k[0]==b}):
                vs=sorted(k[2] for k in TX[l] if k[:2]==(b,c)); aus=[]; alle=set(vs)
                if l=='grc': alle|={v for (bb,cc,v) in lu if (bb,cc)==(b,c) and not IV['grc'][b,(c,v)]}
                for v in sorted(alle):
                    cs=CAN[l](b,c,v); o={'n':v}
                    if v in vs:
                        W=[]
                        if l=='grc':
                            for f,lm,pos,mo,s in TX[l][b,c,v]:
                                m=re.match(r'^([^\w]*)(.*?)([^\w’᾽]*)$',f); e=[m[2],m[3]]; stat['grc',s]+=1
                                if s=='O': e+=[-1,-1]
                                elif s=='L': e+=[lem[lm],[fid(x) for x in dict.fromkeys(form_g(*x) for x in pos)],'L']
                                else: e+=[lem[lm],fid(form_g(pos,mo))]+(['E'] if s=='E' else [])
                                if m[1]: e+=['']*(5-len(e))+[m[1]]
                                W.append(e)
                        else:
                            tx=cl[b,c,v]; ws=TX[l][b,c,v]; sch=lambda x:x.replace('æ','ae').replace('œ','oe').replace('Æ','Ae').replace('Œ','Oe')
                            for i,(s,en,f,t) in enumerate(ws):
                                nach=re.sub(r' (?=[:;?!])','',tx[en:ws[i+1][0] if i+1<len(ws) else len(tx)]).strip(); vor=tx[:s].strip() if i==0 else ''
                                g=re.match(r'^(.*?)\s*([\[(«"“]*)$',nach); nach,off=g[1],g[2]
                                if i and offen: vor=offen
                                offen=off; e=[sch(f),nach]; st_=t[0] if t else 'O'; stat['la',st_]+=1
                                if not t: e+=[-1,-1]
                                elif st_=='L': e+=[lem[t[1][0][1]],[fid(x) for x in dict.fromkeys(form_l(x[2],x[3]) for x in t[1])],'L']
                                elif len(t[1])==1: e+=[lem[t[1][0][1]],fid(form_l(t[1][0][2],t[1][0][3]))]+(['E'] if st_=='E' else [])
                                else:
                                    teile=[]; rest=sch(f)
                                    for j,x in enumerate(t[1]): z=len(rest) if j==len(t[1])-1 else len(rest)-sum(len(y[0]) for y in t[1][j+1:]); teile.append([rest[:z],lem[x[1]],fid(form_l(x[2],x[3]))]); rest=rest[z:]
                                    e+=[teile,-1]+(['E'] if st_=='E' else [])
                                if vor: e+=['']*(5-len(e))+[vor]
                                W.append(e)
                        o['w']=W
                    if cs!=[(c,v)]: o['k']='%d,%d'%cs[0]
                    an=[x for y in cs for x in IV['la' if l=='grc' else 'grc'][b,y]]
                    if an and an[0]!=(c,v): o['a']='%d,%d'%an[0]
                    for n in U_:
                        r=list(dict.fromkeys(x for y in cs for x in inv[n][b,y]))
                        if r!=[(c,v)]: o.setdefault('u',{})[n]=[['%d,%d'%x,U_[n][0][(b,)+x]] for x in r]
                    aus.append(o)
                js({'v':aus},f'{NT}{l}/{b}-{c}.json'); kap.setdefault(b,set()).add(c)
        # Verzeichnis und Artikel
        gl=BED[l]; idx=[]; art=[]
        for x in lem:
            kopf,a=(lex_g if l=='grc' else lex_l)(x); g=gl.get(x); idx.append([x,kopf,', '.join(g)]+[max(set(g.values()),key=list(g.values()).count)] if g else [x,kopf]); art.append(a)
            stat[l,'Artikel' if a else 'ohne Artikel']+=1; stat[l,'Wörter ohne Artikel']+=0 if a else C[x]; stat[l,'Wörter mit Kurzbedeutung']+=C[x] if g else 0
        js({'lem':idx,'formen':list(F)},f'{NT}{l}.json')
        for i in range(0,len(art),60): js(art[i:i+60],f'{NT}lex/{l}-{i//60}.json')
    for b in B:
        for c in kap[b]: js({n:{str(v):x for (bb,cc,v),x in sorted(U_[n][0].items()) if (bb,cc)==(b,c)} for n in U_},f'{NT}ue/{b}-{c}.json')
    print(stat); return LEM
NAMEN='Matthäus Markus Lukas Johannes Apostelgeschichte Römer 1.Korinther 2.Korinther Galater Epheser Philipper Kolosser 1.Thessalonicher 2.Thessalonicher 1.Timotheus 2.Timotheus Titus Philemon Hebräer Jakobus 1.Petrus 2.Petrus 1.Johannes 2.Johannes 3.Johannes Judas Offenbarung'.replace('.','. ').split(' ')
def buecher():
    n=[]; z=iter(NAMEN)
    for x in z: n.append(x+' '+next(z) if x.endswith('.') else x)
    gruppe=lambda i:'Evangelien und Apostelgeschichte' if i<5 else 'Paulusbriefe und Hebräerbrief' if i<19 else 'Katholische Briefe und Offenbarung'
    k=lambda b:len(glob.glob(f'{NT}grc/{b}-*.json')); lx=lambda l:len(glob.glob(f'{NT}lex/{l}-*.json'))
    js({'b':[[b,n[i],gruppe(i),k(b)] for i,b in enumerate(B)],'lex':{'grc':lx('grc'),'la':lx('la')}},NT+'buecher.json')
def genesis():     # dieselben Übersetzungen für Genesis 1,1-5
    G={'GEN':'Gen'}; tk={k:v for k,v in tkw().items() if k[0]=='GEN'}; lu=osis('deu-luther1912.osis.xml',G); kj=osis('eng-kjv.osis.xml',G); dr=usfx('eng-dra.usfx.xml',['GEN'])
    for f in('genesis-1-1','genesis-1-1-grc','genesis-1-1-la'):
        p=f'{ZIEL}texte/{f}.json'; t=json.load(open(p,encoding='utf8'))
        for s in t['sek']:
            v=int(s['ref'].split(',')[1]); alt=s.pop('ue',None) or [s.get('ueb',{}).get('brenton')]; s['ueb']={n:T['GEN',1,v] for n,T in(('tkw',tk),('lu',lu),('kjv',kj),('dra',dr))}
            if f.endswith('grc'): s['ueb']={'tkw':s['ueb']['tkw'],'lu':s['ueb']['lu'],'brenton':alt[0],'kjv':s['ueb']['kjv'],'dra':s['ueb']['dra']}
        t['quellen']=[q for q in t['quellen'] if q['was']!='Übersetzung']; json.dump(t,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    main(); buecher(); genesis()
    for d,_,f in os.walk(NT): print(d[len(NT):] or '.',len(f),sum(os.path.getsize(os.path.join(d,x)) for x in f)//1000,'kB')
