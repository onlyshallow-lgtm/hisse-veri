from newsys import *
t0=idx.searchsorted(pd.Timestamp('2010-04-01')); ix=idx[t0:]
O=pickle.load(open('newsys.pkl','rb'))
def mret(s): return s.resample('ME').last().pct_change().dropna()
def tst(x,L=6):
    x=x.values-0; n=len(x); m=x.mean(); e=x-m; v=(e@e)/n
    for l in range(1,L+1): v+=2*(1-l/(L+1))*(e[l:]@e[:-l])/n
    return m*12*100, m/np.sqrt(v/n)
print('Fazla getiri (yillik puan, t)');
for k in [('DISIPLIN',12,None),('DISIPLIN',30,None),('YENI4+ELEME',12,None),('UCUZLUK',30,None),('KARLILIK',30,None),('BILANCO4',30,None),('SITE',12,None)]:
    for b in('EW','SPY'):
        x=(mret(O[k])-mret(O[b])).dropna(); a=tst(x); c=tst(x.loc['2017':]); print(k,b,f'{a[0]:.1f} t={a[1]:.2f} | 2017+ {c[0]:.1f} t={c[1]:.2f}')
# IC of every raw factor, 12-month forward, monthly
print('\n12 aylik IC (tum donem | 2017+), t: ortusme duzeltmeli')
ts=[t for t in me if idx[t]>=pd.Timestamp('2010-04-01') and t+252<T]; IC=defaultdict(list)
for t in ts:
    U,F=feat(t); f=FF[t+252]/FF[t]-1; f=np.where(U&np.isfinite(f),f,np.nan); fr=prank(f)
    for k in RAW+['KARLILIK','UCUZLUK','IVME','DISIPLIN','FIYAT','SITE','YENI4']:
        ok=np.isfinite(F[k])&np.isfinite(fr); IC[k].append(np.corrcoef(F[k][ok],fr[ok])[0,1])
d=idx[ts]
for k,v in IC.items():
    s=pd.Series(v,index=d); 
    def tt(s): 
        x=s.values; n=len(x); e=x-x.mean(); L=12; vv=(e@e)/n+sum(2*(1-l/(L+1))*(e[l:]@e[:-l])/n for l in range(1,L+1)); return x.mean()/np.sqrt(vv/n)
    print(f'{k:10} {s.mean():.3f} t={tt(s):.1f} | {s.loc["2017":].mean():.3f} t={tt(s.loc["2017":]):.1f}')
# holdings of DISIPLIN 30 by year, contribution
print('\nDISIPLIN ilk 12, 1 Nisan secimleri ve 12 aylik getirileri')
for y in range(2011,2027):
    t=idx.searchsorted(pd.Timestamp(f'{y}-04-01')); U,F=feat(t); s=np.where(U,F['DISIPLIN'],-9.); o=[];c={}
    for i in np.argsort(-s):
        if len(o)>=12: break
        if c.get(SEC[i],0)>=3 and SEC[i]!='?': continue
        o.append(i); c[SEC[i]]=c.get(SEC[i],0)+1
    e=min(t+252,T-1); r=100*(FF[e]/FF[t]-1); u=np.nanmean(r[U]); print(y,f'havuz {u:.0f} secim {np.nanmean(r[o]):.0f} |',' '.join(f'{cols[i]}{r[i]:+.0f}' for i in o))
