import sys,json,time,re,glob,collections,warnings,unicodedata; warnings.filterwarnings('ignore')
import torch; torch.set_num_threads(2)
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'weights_only':False})
from pie.models import SimpleModel
from pie.tagger import Tagger
def norm(f):
    f=unicodedata.normalize('NFD',f.lower().replace('æ','ae').replace('œ','oe')); f=''.join(c for c in f if c.isalpha() and not unicodedata.combining(c)); return f.replace('j','i').replace('v','u')
L=json.load(open('/home/claude/lectio/data/nt/la.json')); lem,frm=L['lem'],L['formen']
# Bibelverse
def nt(b,k): return [[(w[0],w[1],w[2:]) for w in v['w']] for v in json.load(open(f'/home/claude/lectio/data/nt/la/{b}-{k}.json'))['v'] if v.get('w')]
def cb(b):
    s=open(f'/tmp/cbx/{b}.js',encoding='utf8').read(); return json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
ch=[('MRK',k) for k in range(1,17)]+[('ROM',k) for k in range(1,17)]+[('LUK',k) for k in range(1,9)]
sent=[];ref=[]
for b,k in ch:
    for v in nt(b,k): 
        sent.append([norm(w[0]) for w in v]); ref.append([(b,k)+w for w in v])
nN=len(sent)
E=cb('EXO')['chapters']; ex=[]
for v in E[2]: 
    ws=[x for x in v.get('l',[]) if isinstance(x,list)]; ex.append(ws); sent.append([norm(x[0]) for x in ws]); ref.append([('EXO',3,x[0]) for x in ws])
out=[[{} for _ in s] for s in sent]
for t in('lemma','pos','Case','Numb','Gend','Person','Mood_Tense_Voice'):
    t0=time.time(); tg=Tagger('cpu',batch_size=64,lower=False); tg.add_model('l.tar' if t=='lemma' else t+'.tar',t)
    idx=[i for i,s in enumerate(sent) if s]
    for a in range(0,len(idx),64):
        q=idx[a:a+64]; r,tasks=tg.tag([sent[i] for i in q],[len(sent[i]) for i in q])
        for i,row in zip(q,r):
            for j,(f,tg_) in enumerate(row): out[i][j][t]=tg_[-1] if isinstance(tg_,(list,tuple)) else tg_
    print(t,round(time.time()-t0),'s',flush=True)
json.dump({'sent':sent,'ref':ref,'out':out,'nN':nN},open('erg.json','w'),ensure_ascii=False)
print(list(zip(sent[0],out[0]))[:5]); print(list(zip(sent[nN+1],out[nN+1]))[:12])
