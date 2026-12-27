from quellen import *
import unicodedata as U, json
from collections import Counter
def nl(t):
    t=''.join(c for c in U.normalize('NFD',t.replace('æ','ae').replace('œ','oe').replace('Æ','ae').replace('Œ','oe')).lower() if c.isalpha()); return t.replace('j','i').replace('v','u').replace('y','i')
def grob(t):   # Schreibvarianten der Vulgata-Ausgaben: adnuntio/annuntio, caelum/coelum, Iohannes/Joannes, mihi/michi, temptatio/tentatio
    t=nl(t).replace('ae','e').replace('oe','e').replace('h','').replace('ph','f').replace('mpt','nt').replace('ti','ci')
    t=re.sub(r'^ad(?=[cfglnprst])',lambda m:'aX',t); t=re.sub(r'^aX(.)',r'a\1\1',t); t=re.sub(r'^in(?=[mlrpb])',lambda m:'iX',t); t=re.sub(r'^iX(.)',lambda m:'i'+({'p':'m','b':'m'}.get(m[1],m[1]))+m[1],t); t=re.sub(r'^con(?=[lmrp])',lambda m:'cX',t); t=re.sub(r'^cX(.)',lambda m:'co'+({'p':'m'}.get(m[1],m[1]))+m[1],t); t=t.replace('exs','ex').replace('obp','opp').replace('subm','summ')
    return re.sub(r'(.)\1',r'\1',t)
def proiel():
    t=open(R+'proiel_proiel-treebank/latin-nt.xml',encoding='utf8').read(); inv={v:k for k,v in P.items()}; r=defaultdict(list)
    for x in re.findall(r'<token [^>]*form="[^>]*>',t):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',x)); m=re.match(r'(\w+) (\d+)\.(\d+)$',a.get('citation-part',''))
        if m and 'lemma' in a: r[inv[m[1]]].append((html.unescape(a['form']),html.unescape(a['lemma']),a['part-of-speech'],a['morphology'],(int(m[2]),int(m[3]))))
    return r
WORT=re.compile(r"[A-Za-zÀ-ÿœŒæÆ\u0100-\u017f]+")
def latein():
    cl=usfx('lat-clementine.usfx.xml'); pr=proiel(); ein=defaultdict(Counter); 
    for b in pr:
        i=0
        for f,l,p,m,v in pr[b]: ein[nl(f)][(l,p,m)]+=1
    aus={}; st=Counter()
    for b in B:
        W=[]                                                     # alle Wörter des Buchs
        for k in sorted(x for x in cl if x[0]==b):
            for m in WORT.finditer(cl[k]): W.append((k,m.start(),m.end(),m[0]))
        A=pr[b]; a=[grob(w[3]) for w in W]; c=[grob(t[0]) for t in A]
        # Bestimmungen: Liste von Teilen je Wort
        T=[None]*len(W); sm=difflib.SequenceMatcher(None,a,c,autojunk=False)
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op=='equal':
                for i,j in zip(range(i1,i2),range(j1,j2)): T[i]=('A',[A[j]])
            elif op=='replace':
                j=j1
                for i in range(i1,i2):                             # dixitque = dixit + que ; nequis = ne + quis
                    for n in (2,3):
                        for s in range(j,j2-n+1):
                            if grob(''.join(x[0] for x in A[s:s+n]))==a[i]: T[i]=('A',A[s:s+n]); j=s+n; break
                        if T[i]: break
        for i,w in enumerate(W):
            if T[i]: st['belegt']+=1; continue
            def eind(f):
                e=ein.get(nl(f)); return list(e)[0]+((0,0),) if e and len(e)==1 and sum(e.values())>=2 else None
            e=eind(w[3])
            if e: T[i]=('E',[(w[3],)+e]); st['eindeutig']+=1; continue
            if nl(w[3]).endswith('que') and len(w[3])>5:
                e=eind(w[3][:-3])
                if e: T[i]=('E',[(w[3][:-3],)+e,('que','que','C-','---------n',(0,0))]); st['eindeutig']+=1; continue
            e=ein.get(nl(w[3]))                                  # Grundform eindeutig, Form nicht: alle belegten Bestimmungen
            if e:
                L=Counter()
                for (l,p,m),n in e.items(): L[l]+=n
                l,n=L.most_common(1)[0]
                if sum(L.values())>=2 and n/sum(L.values())>=.97: T[i]=('L',[(w[3],l,x[1],x[2],(0,0)) for x in e if x[0]==l]); st['grundform']+=1; continue
            st['offen']+=1
        for w,t in zip(W,T): aus.setdefault(w[0],[]).append((w[1],w[2],w[3],t))
    return cl,aus,st

def griechisch():
    g=sbl(); r={}; ein=defaultdict(Counter); nk=lambda t:''.join(c for c in U.normalize('NFD',t).lower() if c.isalpha()).replace('ς','σ')
    sauber=lambda t:re.sub(r'[⸀-⸇⸂⸃⸄⸅⟦⟧\[\]]','',t)
    for k,ws in g.items():
        for w in ws: ein[U.normalize('NFC',w[4])][(w[5],w[0],w[1])]+=1
    for k,ws in g.items(): r[k]=[(sauber(w[2]),w[5],w[0],w[1],'A') for w in ws]
    for l in open(R+'sbl/data/sblgnt/text/John.txt',encoding='utf8'):
        m=re.match(r'\S*John\s+(\d+):(\d+)\s+(.*)',l)
        if not m: continue
        k=('JHN',int(m[1]),int(m[2]))
        if k in r: continue
        o=[]
        for w in sauber(m[3]).split():
            f=U.normalize('NFC',re.sub(r'[^\w’]','',w)); 
            c=ein.get(f) or ein.get(U.normalize('NFC',U.normalize('NFD',f).replace('\u0300','\u0301')))or ein.get(f[:1].lower()+f[1:])
            if c and len(c)==1: x=list(c)[0]; o.append((w,)+x+('E',))
            elif c and len({x[0] for x in c})==1: o.append((w,list(c)[0][0],[x[1:] for x in c],None,'L'))
            else: o.append((w,None,None,None,'O'))
        r[k]=o
    return r
if __name__=='__main__':
    cl,la,st=latein(); print(st)
    gr=griechisch(); print(len(gr),Counter(w[4] for k,v in gr.items() for w in v),[ (k,' '.join(w[0] for w in v)[:40]) for k,v in gr.items() if any(w[4]!='A' for w in v)][:3])
    CL=Counter(x[1] for ws in la.values() for s,e,f,t in ws if t for x in (t[1][:1] if t[0]=='L' else t[1])); CG=Counter(w[1] for v in gr.values() for w in v if w[1])
    json.dump([CL.most_common(),CG.most_common()],open('lemmata.json','w'),ensure_ascii=False)
    for n,C in(('la',CL),('grc',CG)):
        t=sum(C.values()); print(n,len(C),t,{m:(sum(1 for v in C.values() if v>=m),round(sum(v for v in C.values() if v>=m)/t,3)) for m in(3,5,8,10,15,20)})
