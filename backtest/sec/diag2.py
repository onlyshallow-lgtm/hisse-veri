from sim import *
from multiprocessing import Pool
spy=bench['SPY'].reindex(idx).ffill().values
def pick(t,score,n,cap):
    U,F,_=FE(t); s=np.where(U,score(F),-9.); c={}; o=[]
    for i in np.argsort(-s):
        if len(o)>=n or s[i]<=-9: break
        if SEC[i]!='?' and c.get(SEC[i],0)>=cap: continue
        o.append(i); c[SEC[i]]=c.get(SEC[i],0)+1
    return o
def ann(score,n,cap,off,exit=None,cost=.001,hold=252):
    """buy top n, hold 12 months, refresh. exit='cash'|'spy': sell on trend break, park until the next refresh"""
    t0=idx.searchsorted(pd.Timestamp('2008-01-01')); W_={}; park=1.; parkspy=True; out=[]; first=t0+off
    for t in range(t0,T):
        for i in list(W_):
            r=FF[t,i]/FF[t-1,i]-1; W_[i]*=1+(r if np.isfinite(r) else 0)
        if exit!='cash' or t<first: park*=spy[t]/spy[t-1]
        if t>=first and (t-first)%hold==0:
            tot=park+sum(W_.values()); new=pick(t,score,n,cap); tgt=tot/len(new)
            turn=sum(abs(tgt-W_.get(i,0)) for i in new)+sum(v for i,v in W_.items() if i not in new)
            tot-=turn*cost; W_={i:tot/len(new) for i in new}; park=0.
        elif t%5==0:
            for i in list(W_):
                if np.isnan(Pn[max(0,t-4):t+1,i]).all() or (exit and FF[t,i]<MA200[t,i] and MA50[t,i]<MA200[t,i]): park+=W_.pop(i)*(1-cost)
        out.append(park+sum(W_.values()))
    return np.array(out)
site=lambda F:comp(F,W)
def rnd(seed):
    r=np.random.default_rng(seed); return lambda F:r.random(N)
def job(a):
    nm,sc,n,cap,ex,off=a
    return nm,off,ann(site if sc=='site' else rnd(sc*100+off),n,cap,off,ex)
J=[]
for n,cap in((12,3),(20,5),(30,8),(50,13)):
    for ex in(None,'spy','cash'):
        J+=[(f'site {n} hisse, 12 ay tut, cikis={ex}','site',n,cap,ex,o*21) for o in range(12)]
for ex in(None,'cash'):
    for sd in range(1,9): J+=[(f'rastgele 12, cikis={ex} #{sd}',sd,12,3,ex,o*21) for o in range(12)]
if __name__=='__main__':
    with Pool(2) as p: R=p.map(job,J,chunksize=4)
    t0=idx.searchsorted(pd.Timestamp('2008-01-01')); ix=idx[t0:]
    P=[('2009','2015'),('2016','2022-08'),('2022-09','2026'),('2009','2026')]
    g=lambda s:100*((s.iloc[-1]/s.iloc[0])**(252/(len(s)-1))-1)
    from collections import defaultdict; G=defaultdict(list)
    for nm,o,v in R: G[nm].append(pd.Series(v,index=ix))
    rr=defaultdict(list)
    for nm,L in G.items():
        L=[s/s.loc['2009-01-02'] for s in L]; a=sum(L)/len(L); v=[g(a.loc[x:y]) for x,y in P]; each=[g(s.loc['2009':'2026']) for s in L]
        if nm.startswith('rast'): rr[nm.split(' #')[0]].append(v); continue
        a9=a.loc['2009':]; r=a9.pct_change().dropna()
        print(f'{nm:42}',' '.join(f'{x:6.1f}' for x in v),f' dd {100*(a9/a9.cummax()-1).min():4.0f} sharpe {r.mean()/r.std()*252**.5:.2f} | baslangic ayina gore {min(each):.1f}..{max(each):.1f}')
    for k,v in rr.items(): v=np.array(v); print(f'{k:42}',' '.join(f'{x:6.1f}' for x in v.mean(0)),' std',v.std(0).round(1))
    for b in('SPY','RSP'):
        s=bench[b].loc['2009-01-02':].dropna(); r=s.pct_change().dropna(); print(f'{b:42}',' '.join(f'{g(s.loc[x:y]):6.1f}' for x,y in P),f' dd {100*(s/s.cummax()-1).min():4.0f} sharpe {r.mean()/r.std()*252**.5:.2f}')
    a=pd.read_pickle('site_sim.pkl'); print('eski sistem 2009+',' '.join(f'{g(a.loc[x:y]):6.1f}' for x,y in P))
