from pruef import *
gr=griechisch(); cl,la,st=latein(); tk=tkw(); lu=osis('deu-luther1912.osis.xml')
VG=defaultdict(set); VL=defaultdict(set)
for k,v in gr.items():
    for w in v:
        if w[1]: VG[w[1]].add(k)
for k,v in la.items():
    for s,e,f,t in v:
        if t:
            for x in t[1]: VL[x[1]].add(k)
def name(p,vs):
    c=sum(1 for k in vs if drin2(p,tk.get(k,''))) ; d=sum(1 for k in vs if drin2(p,lu.get(k,''))); return ('textbibel' if c>=max(1,.4*len(vs)) else 'luther' if d>=max(1,.4*len(vs)) else None)
drin2=lambda p,t: de(p)[:max(3,len(p)-1)] in de(t)
aus={}
for n,f in(('grc','nt_grc.txt'),('la','nt_la.txt')):
    o={}; weg=[]
    for l,g in lies(f).items():
        gross=l[0].isupper(); bel={}; 
        for p in g.split(', '):
            if gross:
                q=name(p,(VG if n=='grc' else VL)[l]); 
                if not q and n=='la' and any(teil_belegt(p,a[1]) for a in geoart(l)): q='georges'
                if not q and n=='grc' and any(teil_belegt(p,a[1]) for a in papeart(l)): q='pape'
            elif n=='grc': q='pape' if any(teil_belegt(p,a[1]) for a in papeart(l)) else 'preuschen' if any(teil_belegt(p,a[1]) for a in prart(l)) else None
            else: q='georges' if any(teil_belegt(p,a[1]) for a in geoart(l)) else None
            if q: bel[p]=q
            else: weg.append((l,p,'!' if not (papeart(l) or prart(l) if n=='grc' else geoart(l)) else ''))
        if bel: o[l]=bel
    aus[n]=o; print('##',n,len(o),Counter(q for b in o.values() for q in b.values()),'ganz weg',len(lies(f))-len(o))
    print('GANZ:',' | '.join(f'{l}={g}'+('' if (papeart(l) or prart(l) if n=="grc" else geoart(l)) else ' !') for l,g in lies(f).items() if l not in o)); print('TEIL:',' | '.join(f'{l}:{p}' for l,p,x in weg if l in o))
json.dump(aus,open('bedeutungen.json','w'),ensure_ascii=False)
