#!/usr/bin/env python3
"""Baut die Kapitel des Alten Testaments nach data/at (bisher Exodus 3). Braucht at_kern.py, at_tab.py und das Ergebnis des LASLA-Modells (lasla.py). Quellen siehe QUELLEN.md."""
from at_kern import *; from at_tab import *
import sys, gzip
AT=ZIEL+'at/'; C_=3; VERSE=range(1,23); stat=Counter(); fehlt=[]
NTI={l:json.load(open(f'{NT}{l}.json',encoding='utf8')) for l in('grc','la')}; NTN={l:{e[0]:i for i,e in enumerate(NTI[l]['lem'])} for l in NTI}
def ntart(l,i): return json.load(open(f'{NT}lex/{l}-{i//60}.json',encoding='utf8'))[i%60]
TB={k:v for k,v in tkw().items() if k[0]=='EXO'}; LU=osis('deu-luther1912.osis.xml',{'EXO':'Exod'}); KJ=osis('eng-kjv.osis.xml',{'EXO':'Exod'}); DR=usfx('eng-dra.usfx.xml',['EXO']); CL=usfx('lat-clementine.usfx.xml',['EXO'])
BR={}
for a,x in zip(open(R+'vref.txt'),open(R+'brenton.txt',encoding='utf8')):
    if a.startswith('EXO '): c,v=a.split()[1].split(':'); BR['EXO',int(c),int(v)]=rein(x)
KAPTB=' '.join(TB['EXO',C_,v] for v in VERSE)
class Verz:                                  # Grundformen, Artikel und Bestimmungen einer Sprache
    def __init__(s): s.lem={}; s.idx=[]; s.art=[]; s.F={}
    def f(s,t): return s.F.setdefault(t,len(s.F))
    def l(s,k,machen):
        if k not in s.lem: kopf,g,bel,a=machen(k); s.lem[k]=len(s.idx); s.idx.append([k,kopf]+([g,bel] if g else [])); s.art.append(a)
        return s.lem[k]
    def raus(s,l):
        js({'lem':s.idx,'formen':list(s.F)},f'{AT}{l}.json')
        for i in range(0,len(s.art),60): js(s.art[i:i+60],f'{AT}lex/{l}-{i//60}.json')
def beleg(g,texte):       # texte: {Quelle: Text}; jede Teilbedeutung braucht einen Beleg, sonst fällt sie weg
    ok=[];q=None
    for p in [x for x in g.split(', ') if x]:
        for n,t in texte.items():
            if teil_belegt(p,t): ok.append(p); q=q or n; break
        else: fehlt.append(p)
    return ', '.join(ok),q
def satz(w):              # Wort mit Zeichen davor und danach
    m=re.match(r'^([^\w]*)(.*?)([^\w’᾽\u0300-\u036f]*)$',w); return m.groups()
def wort(f,nach,l,form,st='',vor='',mehr=None):
    e=[f,nach,l,form,st,vor]+([mehr] if mehr else [])
    while len(e)>4 and not e[-1]: e.pop()
    return e
# ---------- Griechisch
def griech():
    Z=Verz(); eg=defaultdict(Counter); N=lambda t:U.normalize('NFC',U.normalize('NFD',t).replace('\u0300','\u0301').replace('\u0308','')).lower()
    for k,ws in sbl().items():
        for w in ws: [eg[x].update([(w[5],form_g(w[0],w[1]))]) for x in {N(re.sub(r'[^\w’\u0300-\u036f]','',w[i])) for i in(3,4)}]
    def ak1(t):
        t=U.normalize('NFD',N(t)); i=[m.start() for m in re.finditer('[\u0301\u0342]',t)]; return U.normalize('NFC',t if len(i)<2 else t[:i[-1]]+t[i[-1]+1:])
    W={int(z.split('\t')[0]): z.rstrip('\n').split('\t')[1] for z in open(R+'swete/01-Swete_word_with_punctuations.csv',encoding='utf-8')}
    V=[(int(a),b) for a,b in (z.rstrip('\n').split('\t') for z in open(R+'swete/00-Swete_versification.csv',encoding='utf-8'))]
    def mach(k):
        if k in NTN['grc']: e=NTI['grc']['lem'][NTN['grc'][k]]; g,q=(e[2],e[3]) if len(e)>3 else beleg(GMEHR.get(k,''),{'pape':' '.join(x[1] for x in papeart(k)),'textbibel':KAPTB if k[0].isupper() else ''}); return e[1],g,q,ntart('grc',NTN['grc'][k])
        kopf,g=GLEM[k]; g=GMEHR.get(k,g); a=[A('pape',pape_adresse(x[0],x[1]),ohne(x[0],x[1].replace('ϑ','θ'),nk)) for x in nachbeleg_g(k)]; g,q=beleg(g,{**({'pape':' '.join(x[1] for x in papeart(k))} if papeart(k) else {}),**({'textbibel':KAPTB} if g[0].isupper() else {})}); return kopf,g,q,a
    nachbeleg_g=lambda k:[x for x in papeart(k) if len(x[1].split())>3][:2]
    aus=[]
    for v in VERSE:
        n=next(i for i,x in enumerate(V) if x[1]==f'Exo.{C_}:{v}'); ws=[]
        for i,w in enumerate(W[j] for j in range(V[n][0],V[n+1][0])):
            vor,f,nach=satz(U.normalize('NFC',w)); c=eg.get(ak1(f)) or {}; mehr=None
            if (v,i) in GFEST: (l,s),st=GFEST[v,i],'M'
            elif f in GNEU: (l,s),st=GNEU[f],'M'
            elif len(c)==1: (l,s),st=list(c)[0],'E'
            elif c:
                K=[x for x,_ in c.most_common()]
                if f.lower() in('τίς','τί'): K=[x for x in K if x[0]=='τίς']
                if (v,i) in GWAHL: K.sort(key=lambda x:GWAHL[v,i] not in x[1]); assert GWAHL[v,i] in K[0][1],(v,i,f,K)
                l,s=K[0]; st='M'; mehr=list(dict.fromkeys(x[1] if x[0]==l else x[0]+': '+x[1] for x in K[1:]))
            else: raise SystemExit(('offen',v,i,f))
            s=s.replace('Interrogativ- oder Indefinitpronomen','Interrogativpronomen') if l=='τίς' else s; stat['grc',st]+=1
            ws.append(wort(f,nach,Z.l(l,mach),Z.f(s),st,vor,[Z.f(x.replace('Interrogativ- oder Indefinitpronomen','Interrogativpronomen')) for x in mehr] if mehr else None))
        aus.append({'n':v,'w':ws})
    js({'v':aus},f'{AT}grc/EXO-{C_}.json'); Z.raus('grc'); return Z
# ---------- Latein
def latei():
    Z=Verz(); ein=defaultdict(Counter); pr=proiel()
    for b in pr:
        for f,l,p,m,v in pr[b]: ein[nl(f)][(l,form_l(p,m))]+=1
    o=holejs('data/lexicon_ot.js'); X=holejs('data/book_EXO.js')['chapters'][C_-1]; D=json.load(open(MOD)); O=D['out'][D['nN']:]; NL={}
    for k in NTN['la']: NL.setdefault(nl(k),k)
    LG={**LLEM,**{k:g for k,g in LVOLK.values()},**LNAMG}
    def mach(k):
        if k in NTN['la']: e=NTI['la']['lem'][NTN['la'][k]]; g,q=(e[2],e[3]) if len(e)>3 else beleg(LG.get(k,''),{'georges':' '.join(x[1] for x in geoart(k)),'textbibel':KAPTB if LG.get(k,' ')[0].isupper() else ''}); return LKOPF.get(k,e[1]),g,q,ntart('la',NTN['la'][k])
        kopf,a=lex_l(k) if geoart(k) else (k,[]); g,q=beleg(LG.get(k,''),{**({'georges':' '.join(x[1] for x in geoart(k))} if geoart(k) else {}),**({'textbibel':KAPTB} if k[0].isupper() else {})})
        return LKOPF.get(k,kopf),g,q,a
    fg=lambda s:s.replace('æ','ae').replace('œ','oe').replace('Æ','Ae')
    aus=[]
    for v,vs,ou in zip(VERSE,X,O):
        tx=CL['EXO',C_,v]; toks=[(m.start(),m.end(),m[0]) for m in WORT.finditer(tx)]; ws=[]; W_=[y for y in vs['l'] if isinstance(y,list)]
        assert [nf(t[2]) for t in toks]==[nf(y[0]) for y in W_],(v,[t[2] for t in toks])
        for i,((a,b,f),y,x) in enumerate(zip(toks,W_,ou)):
            nach=re.sub(r' (?=[:;?!])','',tx[b:toks[i+1][0] if i+1<len(toks) else len(tx)]).strip(); note=LNOTE.get((v,f)); que=x['lemma'].endswith('界que'); mitcum=x['lemma'].endswith('界cum'); host=f[:-3] if que or mitcum else f
            if f in LNAME: l,s,st=LNAME[f],EN,'N'; l=next((z for z in(l,) if z in NTN['la']),NL.get(nl(l),l)); stat['la',st]+=1; ws.append(wort(fg(f),nach,Z.l(l,mach),Z.f(s),st)); continue
            if f in LVOLK: stat['la','N']+=1; ws.append(wort(fg(f),nach,Z.l(LVOLK[f][0],mach),Z.f('Eigenname'),'V')); continue
            K=[]                                                  # (Grundform, Wortlaut, Quelle)
            for (lm,s),n in ein[nl(host)].most_common(): K.append((lm,s.replace('Subjunktion','Subjunktion (unterordnende Konjunktion)'),'P'))
            for e in (o['latinForms'][y[1]][1] if y[1]>=0 else []):
                for z in e[1:]:
                    lm,s=whit(o['latinEntries'][e[0]],z)
                    if s=='Vorname' : continue
                    K.append((NL.get(nl(lm)) or lm,s,'W'))
            if mitcum: K=[(lm,s,q) for (lm,s),q in [((lm,s),'P') for (lm,s) in ein[nl(host)]]]
            ml=nl(re.sub(r'界.*|\d','',x['lemma'])); m=LKORR.get((v,f)) or modell(x)
            if isinstance(m,str): K=[(NL.get(ml,ml),m,'W')]+K; m=schl(m)
            ks=list(dict.fromkeys(schl(s) for _,s,_ in K)); g=[k for k in ks if passt(k,m)]
            if (v,f) in LOFFEN: g=[]
            if len(ks)==1: g,st=ks,'X'
            elif len(g)==1: st='M'
            else:                                                  # Modell schweigt: die Baumbank entscheidet, wenn sie nur eine Bestimmung kennt
                kp=list(dict.fromkeys(schl(s) for _,s,q in K if q=='P')); st='E' if len(kp)==1 and (v,f) not in LOFFEN else 'F'; g=kp if st=='E' else g
            def best(k):                                          # genauester Wortlaut zu einer Bestimmung; Grundform des Modells geht vor
                T=[t for t in K if schl(t[1])==k]; T.sort(key=lambda t:(nl(re.sub(r'#\d','',t[0]))!=ml,t[2]!='P')); return T[0]
            if st=='F':
                T=[best(k) for k in ks]; l=next((t[0] for t in T if nl(re.sub(r'#\d','',t[0]))==ml),T[0][0]); T.sort(key=lambda t:nl(t[0])!=nl(l)); fo=[Z.f(t[1] if nl(t[0])==nl(l) else re.sub(r'#\d','',t[0])+': '+t[1]) for t in T]; mehr=None
            else:
                t=best(g[0]); l=t[0]; s=t[1]
                gm='Neutrum' if (v,f)==(1,'deserti') else {'Masc':'Maskulinum','Fem':'Femininum','Neut':'Neutrum'}.get(x['Gend'],'')
                al=[z for z in K if z[0]==l and schl(z[1])==g[0]]; fo=Z.f(next((z[1] for z in al if gm and gm in z[1]),s)); mehr=None
                if st=='M': mehr=[Z.f(z[1] if nl(z[0])==nl(l) else re.sub(r'#\d','',z[0])+': '+z[1]) for z in (best(k) for k in ks if k!=g[0])]
            stat['la',st]+=1; li=Z.l(l if l in NTN['la'] else NL.get(nl(l),l),mach)
            if que or mitcum: z=('que','-que') if que else ('cum','Präposition'); q=Z.l('que' if que else 'cum',mach); e=[fg(f),nach,[[fg(host),li,fo],[f[-3:],q,Z.f('Konjunktion' if que else 'Präposition'),'X']],-1,st]
            else: e=[fg(f),nach,li,fo,st]
            if mehr or note: e+=['',mehr or []]
            if note: e.append(note)
            ws.append(e)
        aus.append({'n':v,'w':ws})
    js({'v':aus},f'{AT}la/EXO-{C_}.json'); Z.raus('la'); return Z
# ---------- Hebräisch
STAMM=dict(q='Qal',N='Nifal',p='Piel',P='Pual',h='Hifil',H='Hofal',t='Hitpael',Q='Qal Passiv'); KONJ=dict(p='Perfekt (qatal)',q='Perfekt consecutivum (weqatal)',i='Imperfekt (jiqtol)',w='Imperfekt consecutivum (wajjiqtol)',j='Jussiv',h='Kohortativ',v='Imperativ',r='Partizip aktiv',s='Partizip passiv',a='Infinitivus absolutus',c='Infinitivus constructus')
G2=dict(m='maskulin',f='feminin',b='maskulin oder feminin',c='',x=''); N2=dict(s='Singular',p='Plural',d='Dual'); Z2=dict(a='absolutus',c='constructus'); fuge=lambda *a:', '.join(x for x in a if x)
def form_he(c):
    F={'C':'Konjunktion','R':'Präposition','Rd':'Präposition mit verschmolzenem Artikel','Td':'bestimmter Artikel','To':'Partikel: Zeichen des bestimmten Akkusativs','D':'Adverb','Np':'Eigenname','Tn':'Negation','Ti':'Fragewort','Tr':'Relativpartikel','Tj':'Partikel (Aufforderung, Bitte)','Tm':'Partikel (hinweisend)','Ta':'Partikel (verstärkend)','Sd':'Richtungsendung (He locale)','Sh':'Endung ־ָה (paragogisches He)','Sn':'Endung ־ן (paragogisches Nun)'}
    if c in F: return F[c]
    if c[:2]=='Sp': return f"Pronominalsuffix, {c[2]}. Person {fuge(G2[c[3]]).strip()} {N2[c[4]]}".replace('  ',' ')
    if c[:2]=='Pp': return f"Personalpronomen, {c[2]}. Person {G2[c[3]]} {N2[c[4]]}".replace('  ',' ')
    if c[:2]=='Pd': return fuge('Demonstrativpronomen',G2[c[3]],N2[c[4]])
    if c[0] in 'NA': return fuge({'Nc':'Substantiv','Ng':'Völkername','Aa':'Adjektiv','Ac':'Zahlwort'}[c[:2]],G2[c[2]],N2[c[3]],'status '+Z2[c[4]])
    if c[0]=='V':
        if c[2] in 'ac': return f'{STAMM[c[1]]}, {KONJ[c[2]]}'
        if c[1]=='Q': return fuge('Qal, Partizip passiv' if c[2]=='s' else STAMM['Q'],G2[c[3]],N2[c[4]],'status '+Z2[c[5]])
        if c[2] in 'rs': return fuge(STAMM[c[1]],'Partizip' if c[1] in 'N' else KONJ[c[2]],G2[c[3]],N2[c[4]],'status '+Z2[c[5]])
        return f"{STAMM[c[1]]}, {KONJ[c[2]]}, {c[3]}. Person {G2[c[4]]} {N2[c[5]]}".replace('  ',' ')
    raise SystemExit(c)
def hebr():
    Z=Verz(); GB={str(r['id']):r for r in map(json.loads,gzip.open('/home/claude/dl/rbt-data/x/gesenius_buhl.jsonl.gz','rt',encoding='utf-8'))}; T={s:(i,h,g) for s,i,h,g in HT}; NAM={h for s,i,h,g in HT if g[:1].isupper()}
    s=open('/home/claude/dl/morphhb/wlc/Exod.xml',encoding='utf8').read(); aus=[]
    def mach(k):
        i,h,g=T[SCH[k]]; a=[]; q={}
        if i in GB: r=GB[i]; tx=rein(r['entry_de']); d=A('gb',r['scan'],tx); d['seite']=r['page']; a=[d]; q['gb']=re.sub(r'(\w)hn\b',r'\1hen',tx)
        q['textbibel']=KAPTB; g,b=beleg(g,q); return h,g,b,a
    SCH={}
    for v in VERSE:
        x=re.search(r'<verse osisID="Exod\.%d\.%d">.*?</verse>'%(C_,v),s,re.S)[0]; ws=[]
        for m in re.finditer(r'<w lemma="([^"]*)"[^>]*?morph="H([^"]*)"[^>]*>([^<]*)</w>|<seg type="([^"]*)">([^<]*)</seg>',x):
            if m[4]:
                if m[4] in('x-maqqef','x-sof-pasuq','x-paseq'): ws[-1][1]+=(' ' if m[4]=='x-paseq' else '')+m[5]
                continue
            L=m[1].split('/'); M_=m[2].split('/'); F=m[3].split('/'); assert len(M_)==len(F); t=[]
            for j,(c,f) in enumerate(zip(M_,F)):
                if c[0]=='S': t.append([f,-1,Z.f(form_he(c)),'S']); stat['he','S']+=1; continue
                sl=L[j]; sl={'4480 a':'m','1980':'3212','4713':'4714'}.get(sl,sl); k=T[sl][1]; SCH.setdefault(k,sl) if k not in SCH else None
                if SCH[k]!=sl: k=k+'#2'; SCH.setdefault(k,sl)
                t.append([f,Z.l(k,mach),Z.f(form_he(c))]); stat['he','A']+=1
            ws.append([''.join(F),'',t,-1])
        aus.append({'n':v,'w':ws})
    js({'v':aus},f'{AT}he/EXO-{C_}.json'); Z.raus('he'); return Z
if __name__=='__main__':
    shutil.rmtree(AT,ignore_errors=True); Zs={'he':hebr(),'grc':griech(),'la':latei()}
    js({n:{str(v):X_['EXO',C_,v] for v in VERSE} for n,X_ in(('tkw',TB),('lu',LU),('brenton',BR),('kjv',KJ),('dra',DR))},f'{AT}ue/EXO-{C_}.json')
    js({'b':[['EXO','Exodus',[C_],'Der brennende Dornbusch']]},AT+'buecher.json'); print(stat)
    for l,z in Zs.items(): print(l,len(z.idx),'ohne Kurzbedeutung:',[e[0] for e in z.idx if len(e)<3],'ohne Artikel:',[e[0] for e,a in zip(z.idx,z.art) if not a])
    print('unbelegt weggelassen:',fehlt)
