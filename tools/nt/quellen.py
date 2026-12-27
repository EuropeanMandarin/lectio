import re,html,glob
B=['MAT','MRK','LUK','JHN','ACT','ROM','1CO','2CO','GAL','EPH','PHP','COL','1TH','2TH','1TI','2TI','TIT','PHM','HEB','JAS','1PE','2PE','1JN','2JN','3JN','JUD','REV']
P=dict(zip(B,'MATT MARK LUKE JOHN ACTS ROM 1COR 2COR GAL EPH PHIL COL 1THESS 2THESS 1TIM 2TIM TIT PHILEM HEB JAS 1PET 2PET 1JOHN 2JOHN 3JOHN JUDE REV'.split()))
O=dict(zip(B,'Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev'.split()))
R='/home/claude/bibel/'; OB=R+'seven1m_open-bibles/'
rein=lambda x:re.sub(r'\s+([,.;:?!])',r'\1',re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',x)))).strip()
def usfx(d,buecher=B):
    t=open(OB+d,encoding='utf8').read(); r={}
    for b in buecher:
        i=t.index(f'<book id="{b}"'); s=t[i:t.index('</book>',i)]; s=re.sub(r'<f\b.*?</f>|<x\b.*?</x>|<h\b.*?</h>|<s\b[^>]*>.*?</s>|<toc.*?</toc>','',s,flags=re.S); c=v=None
        for m in re.finditer(r'<c id="(\d+)"[^>]*/>|<v id="(\d+)[^"]*"[^>]*/>|([^<]+|<[^>]+>)',s):
            if m[1]: c=int(m[1]);v=None
            elif m[2]: v=int(m[2]); r[b,c,v]=''
            elif v and '<ve' in m[3]: v=None
            elif v: r[b,c,v]+=m[3]
    return {k:rein(x) for k,x in r.items()}
def osis(d,buecher=None):
    t=open(OB+d,encoding='utf8').read(); t=re.sub(r'<note\b.*?</note>|<title\b.*?</title>','',t,flags=re.S); r={}
    inv={v:k for k,v in (buecher or O).items()}
    ms=[m for m in re.finditer(r"""<verse\b[^>]*?osisID=["']([^"']+)["'][^>]*?(/?)>""",t)]
    for m in ms:
        b,c,v=m[1].split()[0].split('.')
        if b not in inv: continue
        e=t.find('</verse>',m.end()) if not m[2] else -1
        if m[2]:
            e=t.find('<verse',m.end()); 
        r[inv[b],int(c),int(v)]=rein(t[m.end():e])
    return r
def tkw():
    r={}
    for a,x in zip(open(R+'vref.txt'),open(R+'tkw.txt',encoding='utf8')):
        b,c,v=re.match(r'(\S+) (\d+):(\d+)',a).groups()
        if x.strip(): r[b,int(c),int(v)]=rein(x)
    return r
def sbl():
    r={}
    for i,b in enumerate(B):
        for l in open(glob.glob(f'{R}morphgnt_sblgnt/{61+i}-*')[0],encoding='utf8'):
            p=l.split(); k=p[0]; r.setdefault((b,int(k[2:4]),int(k[4:6])),[]).append(p[1:])
    return r
import difflib
from collections import defaultdict
def wm(s): return [w for w in re.findall(r'[a-zäöüß]+',s.lower())]
STOP=set('the and of to that in he unto for a shall his i they be is him not with it all thou my ye which but me said them und der die das den er sie zu in daß ich nicht es dem ist ein mit euch auf ihr so'.split())
def abgleich(X,Y):
    """Vers X -> Vers Y im selben Buch über gemeinsame Wörter (Fenster ±2 Verse in Buchfolge)"""
    aus={}
    for b in B:
        xs=sorted(k for k in X if k[0]==b); ys=sorted(k for k in Y if k[0]==b); pos={k:i for i,k in enumerate(ys)}
        for k in xs:
            a=set(wm(X[k]))-STOP or set(wm(X[k])); i=min(range(len(ys)),key=lambda j:(ys[j]<k,abs(j)) ) if False else None
            j0=pos.get(k); 
            if j0 is None: j0=max([pos[y] for y in ys if y<=k],default=0)
            best=[]
            for j in range(max(0,j0-3),min(len(ys),j0+4)):
                c=set(wm(Y[ys[j]]))-STOP or set(wm(Y[ys[j]])); s=2*len(a&c)/(len(a)+len(c) or 1); best.append((s,-abs(j-j0),ys[j]))
            m=max(best); s0=max([x[0] for x in best if x[2]==k],default=0); aus[k]=(k if s0>=m[0]-.12 and s0>0 else m[2], m[0], s0)
    return aus
