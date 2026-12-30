from core import *
import re, collections, pickle
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
al=collections.defaultdict(set)
for k,v in tmap.items(): al[norm(str(k))].add(v); 
for c in cols: al[norm(c)].add(c)
FM=['adsh','cik','name','sic','form','period','fye','fp','filed','inst','prev']
SUB={}
for y in range(2010,2027):
    s=pd.read_csv(f'fs/sub_{y}.tsv',sep='\t',names=FM,dtype=str,quoting=3).fillna(''); s['pre']=s.inst.str.extract(r'^([A-Za-z0-9]+?)[-_]?\d{8}')[0].fillna('').str.lower(); SUB[y]=s
M={}   # (year, yahoo) -> set(cik)
votes=collections.defaultdict(collections.Counter)
for y,s in SUB.items():
    for p,c in zip(s.pre,s.cik):
        for t in al.get(p,()): M.setdefault((y,t),collections.Counter())[c]+=1; votes[t][c]+=1
def cik(y,t):
    if (y,t) in M: return M[(y,t)].most_common(1)[0][0]
    have=set(SUB[y].cik)
    near=sorted([(abs(y-yy),c.most_common(1)[0][0]) for (yy,tt),c in M.items() if tt==t])
    for d,c in near:
        if c in have: return c
    return None
if __name__=='__main__':
    names={}
    for y in range(2010,2027):
        t=idx.searchsorted(pd.Timestamp(f'{y}-04-01')); m,n=members(t); L=[cols[i] for i in np.where(m)[0]]; got={x:cik(y,x) for x in L}; s=SUB[y].set_index('cik')
        have={x:c for x,c in got.items() if c}; k10=sum(any(f.startswith('10-K') for f in np.atleast_1d(s.loc[c,'form'])) for c in have.values()); miss=[x for x in L if not got[x]]
        dup=[c for c,k in collections.Counter(have.values()).items() if k>1]
        print(y,'uye',n,'fiyatli',len(L),'bilancolu',len(have),'10-K',k10,'eksik',miss[:14],'ayni cik',len(dup))
    multi=[(t,dict(c)) for t,c in votes.items() if len(c)>1]; print(len(multi),multi[:25])
