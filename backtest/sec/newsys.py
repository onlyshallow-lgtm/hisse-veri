"""New system test. Everything below (factors, groups, equal weights, filters, 12 names, max 3 per sector, 12 months) was fixed before any result was seen."""
from diag2 import *
import pickle
from collections import defaultdict
G=pickle.load(open('fund.pkl','rb')); MC=pickle.load(open('mc.pkl','rb'))
RAW=['gpa','cfoa','acc','ey','fcfy','revg','dni','ag','shg']; GR=dict(KARLILIK=['gpa','cfoa','acc'],UCUZLUK=['ey','fcfy'],IVME=['revg','dni'],DISIPLIN=['ag','shg'])
BASE={}
for y in range(2010,2027):
    o={k:np.full(N,np.nan) for k in RAW+['ni','cfo','cov','mc','px0']}
    for i,t in enumerate(cols):
        f=G.get((y,t))
        if not f: continue
        A=f['a'] or np.nan; a1=f['a1']
        if not np.isfinite(a1) and (y-1,t) in G and G[(y-1,t)]['cik']==f['cik']: a1=G[(y-1,t)]['a']
        o['gpa'][i]=f['gp']/A; o['cfoa'][i]=f['cfo']/A; o['acc'][i]=-(f['ni']-f['cfo'])/A
        o['revg'][i]=f['rev']/f['rev1']-1 if f['rev1'] and f['rev1']>0 else np.nan; o['dni'][i]=(f['ni']-f['ni1'])/A
        o['ag'][i]=-(A/a1-1) if a1 and a1>0 else np.nan; o['shg'][i]=-(f['sh']/f['sh1']-1) if f['sh1'] and f['sh1']>0 else np.nan
        o['ni'][i]=f['ni']; o['cfo'][i]=f['cfo']; o['cov'][i]=f['oi']/f['ie'] if f['ie'] and f['ie']>0 else np.nan
        if (y,t) in MC: o['mc'][i],tt=MC[(y,t)]; o['px0'][i]=FF[tt,i]; o['ey'][i]=f['ni']; o['fcfy'][i]=f['cfo']-(f['cap'] if np.isfinite(f['cap']) else 0)
    BASE[y]=o
FC={}
def feat(t):
    if t in FC: return FC[t]
    d=idx[t]; y=d.year if d.month>=4 else d.year-1
    U,F,_=FE(t); F=dict(F)
    if y not in BASE: FC[t]=(U&False,F); return FC[t]
    b=BASE[y]; has=np.isfinite(b['ni'])&np.isfinite(b['cfoa'])&np.isfinite(b['mc']); U=U&has
    mc=b['mc']*FF[t]/b['px0']
    for k in RAW:
        x=b[k]/mc if k in('ey','fcfy') else b[k]
        F[k]=prank(np.where(U,x,np.nan))
    for k in('ram','r6','r3','hi','trend','sec','smooth','mom'): F[k]=prank(np.where(U,F[k],np.nan))
    z=lambda ks:prank(np.where(U,np.mean([np.nan_to_num(F[k],nan=.5) for k in ks],0),np.nan))
    for g,ks in GR.items(): F[g]=z(ks)
    F['FIYAT']=F['mom']; F['SITE']=prank(np.where(U,comp(F,W),np.nan))
    F['BILANCO4']=z(list(GR)); F['YENI4']=z(['KARLILIK','UCUZLUK','IVME','FIYAT'])
    ok=(b['ni']>0)&(b['cfo']>0)&~(b['shg']<-.05)&~((b['cov']<2)&(SEC!='Financials'))
    F['YENI4+ELEME']=np.where(ok,F['YENI4'],np.nan); F['ELEME']=np.where(U&ok,.5,np.nan); F['_ok']=ok&U
    FC[t]=(U,F); return FC[t]
def run(key,n,cap,off,exit=None,cost=.001,start='2010-04-01',seed=None):
    t0=idx.searchsorted(pd.Timestamp(start)); first=t0+off; H={}; park=1.; out=[]; r_=np.random.default_rng(seed)
    for t in range(t0,T):
        for i in list(H):
            r=FF[t,i]/FF[t-1,i]-1; H[i]*=1+(r if np.isfinite(r) else 0)
        park*=spy[t]/spy[t-1]
        if t>=first and (t-first)%252==0:
            U,F=feat(t); s=r_.random(N) if key=='RASTGELE' else F[key]+1e-6*r_.random(N); s=np.where(U&np.isfinite(s),s,-9.); c={}; new=[]
            for i in np.argsort(-s):
                if len(new)>=n or s[i]<=-9: break
                if SEC[i]!='?' and c.get(SEC[i],0)>=cap: continue
                new.append(i); c[SEC[i]]=c.get(SEC[i],0)+1
            tot=park+sum(H.values())
            if new:
                tgt=tot/len(new); tot-=cost*(sum(abs(tgt-H.get(i,0)) for i in new)+sum(v for i,v in H.items() if i not in new)); H={i:tot/len(new) for i in new}; park=0.
        elif t%5==0:
            for i in list(H):
                if np.isnan(Pn[max(0,t-4):t+1,i]).all() or (exit and FF[t,i]<MA200[t,i] and MA50[t,i]<MA200[t,i]): park+=H.pop(i)*(1-cost)
        out.append(park+sum(H.values()))
    return np.array(out)
def ew():
    """equal-weight of the whole tested universe, refreshed monthly: what 'no selection' earns here"""
    t0=idx.searchsorted(pd.Timestamp('2010-04-01')); v=1.; out=[]; H=None
    for t in range(t0,T):
        if H is not None: rr=np.nan_to_num(FF[t,H]/FF[t-1,H]-1); w*=1+rr; v=w.sum()
        if H is None or (t-t0)%21==0: U,_=feat(t); H=np.where(U)[0]; w=np.full(len(H),v/len(H))
        out.append(v)
    return np.array(out)
P=[('2011-04','2016'),('2017','2026'),('2011-04','2026')]
def gr(s): return 100*((s.iloc[-1]/s.iloc[0])**(252/(len(s)-1))-1)
def job(a): 
    k,n,cap,ex,o,sd=a; return a,run(k,n,cap,o*21,ex,seed=sd*100+o)
def report(J,label=lambda a:(a[0],a[1],a[3])):
    with Pool(2) as p: R=p.map(job,J,chunksize=6)
    t0=idx.searchsorted(pd.Timestamp('2010-04-01')); ix=idx[t0:]; D_=defaultdict(list)
    for a,v in R: D_[label(a)].append(pd.Series(v,index=ix))
    O={}
    for k,L in D_.items():
        L=[s/s.loc['2011-04':].iloc[0] for s in L]; a=sum(L)/len(L); O[k]=a.loc['2011-04':]; r=O[k].pct_change().dropna(); e=[gr(s.loc['2017':]) for s in L]
        print(f"{str(k):44}",' '.join(f'{gr(a.loc[x:y]):6.1f}' for x,y in P),f"dd {100*(O[k]/O[k].cummax()-1).min():4.0f} Sh {r.mean()/r.std()*252**.5:.2f} | 2017+ baslangic ayina gore {min(e):.1f}..{max(e):.1f}")
    return O
if __name__=='__main__':
    KEYS=['KARLILIK','UCUZLUK','IVME','DISIPLIN','FIYAT','SITE','BILANCO4','YENI4','YENI4+ELEME','ELEME']
    J=[(k,n,c,None,o,0) for k in KEYS for n,c in((12,3),(30,8)) for o in range(12)]+[('YENI4+ELEME',12,3,'spy',o,0) for o in range(12)]+[('RASTGELE',12,3,None,o,s) for s in range(1,9) for o in range(12)]
    O=report(J); t0=idx.searchsorted(pd.Timestamp('2010-04-01')); O['EW']=pd.Series(ew(),index=idx[t0:]).loc['2011-04':]
    for b in('SPY','RSP'): O[b]=bench[b].loc['2011-04':].dropna()
    for b in('EW','SPY','RSP'):
        s=O[b]; r=s.pct_change().dropna(); print(f'{b:44}',' '.join(f'{gr(s.loc[x:y]):6.1f}' for x,y in P),f'dd {100*(s/s.cummax()-1).min():4.0f} Sh {r.mean()/r.std()*252**.5:.2f}')
    pickle.dump(O,open('newsys.pkl','wb'))
