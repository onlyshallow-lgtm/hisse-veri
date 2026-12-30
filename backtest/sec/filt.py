from newsys import *
from tech import S
# one practical test, fixed in advance: S&P 500 members, drop a stock if ANY red flag: share count +5%, worst 10% 12-1 momentum, top 10% 1-year volatility, net loss, negative operating cash flow
mom=S['12-1 ay momentum']; vol=S['Oynaklik 1 yil']
t0=idx.searchsorted(pd.Timestamp('2011-04-01'))
def flags(t):
    U,F=feat(t); d=idx[t]; y=d.year if d.month>=4 else d.year-1; b=BASE[y]; pm=prank(np.where(U,mom[t],np.nan)); pv=prank(np.where(U,vol[t],np.nan))
    f={'hisse +%5':b['shg']<-.05,'zayif momentum':pm<=.1,'asiri oynak':pv>=.9,'zarar':b['ni']<0,'nakit yakiyor':b['cfo']<0}
    return U,{k:np.where(U,v,False).astype(bool) for k,v in f.items()},b['mc']*FF[t]/b['px0']
def port(sel,weight):
    v=1.;H=None;out=[]
    for t in range(t0,T):
        if H is not None: w*=1+np.nan_to_num(FF[t,H]/FF[t-1,H]-1); v=w.sum()
        if (t-t0)%63==0:
            U,f,mc=flags(t); bad=np.any(list(f.values()),0); k=U&(~bad if sel=='temiz' else bad if sel=='kirmizi' else f[sel] if sel in f else True); k&=np.isfinite(mc)
            H=np.where(k)[0]; q=mc[H] if weight=='mc' else np.ones(len(H)); new=v*q/q.sum(); v*=1-.001*.3; w=v*q/q.sum(); n=len(H)
        out.append(v)
    return pd.Series(out,index=idx[t0:]),n
P=[('2011-04','2016'),('2017','2026'),('2011-04','2026')]
for wgt in('mc','esit'):
    print('agirlik',wgt)
    for s in('hepsi','temiz','kirmizi','hisse +%5','zayif momentum','asiri oynak','zarar','nakit yakiyor'):
        x,n=port(s,wgt); r=x.pct_change().dropna(); print(f'  {s:16} son sayi {n:3}',' '.join(f'{gr(x.loc[a:b]):6.1f}' for a,b in P),f'dd {100*(x/x.cummax()-1).min():4.0f} Sh {r.mean()/r.std()*252**.5:.2f}')
print('SPY',' '.join(f"{gr(bench['SPY'].loc[a:b].dropna()):6.1f}" for a,b in P))
