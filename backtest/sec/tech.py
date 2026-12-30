"""Technical scan on S&P 500 members (point-in-time membership), 2008-2026. List, directions-free, horizons and threshold fixed before running."""
from core import *
df=lambda a:pd.DataFrame(a)
C_=FF; ret=R.copy(); lr=np.log1p(ret); VV=Vv.values.astype(float)
S={}
def rsi(n):
    d=df(ret); u=d.clip(lower=0).ewm(alpha=1/n,min_periods=n*3).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,min_periods=n*3).mean(); return (100-100/(1+u/v)).values
P_=df(C_); ma=lambda n:P_.rolling(n,min_periods=int(n*.9)).mean().values; sd=lambda n:df(ret).rolling(n,min_periods=int(n*.8)).std().values
S['RSI 14']=rsi(14); S['RSI 2']=rsi(2)
S['Fiyat / 20 gun ort']=C_/ma(20)-1; S['Fiyat / 50 gun ort']=C_/ma(50)-1; S['Fiyat / 200 gun ort']=C_/ma(200)-1; S['50 / 200 gun (golden cross)']=ma(50)/ma(200)-1
e12,e26=[P_.ewm(span=k,min_periods=k*3).mean() for k in(12,26)]; macd=(e12-e26); S['MACD histogram']=((macd-macd.ewm(span=9).mean())/P_).values
S['Bollinger konumu (20)']=(C_-ma(20))/P_.rolling(20).std().values
hi=lambda n:P_.rolling(n,min_periods=int(n*.95)).max().values; lo=lambda n:P_.rolling(n,min_periods=int(n*.95)).min().values
S['52 hafta zirvesine yakinlik']=C_/hi(252); S['52 hafta dibine uzaklik']=C_/lo(252); S['55 gun kirilim (Donchian)']=(C_-lo(55))/(hi(55)-lo(55))
sh=lambda n:np.vstack([np.full((n,N),np.nan),C_[:-n]])
S['1 hafta getiri']=C_/sh(5)-1; S['1 ay getiri (geri donus)']=C_/sh(21)-1; S['3 ay getiri']=C_/sh(63)-1; S['6 ay getiri']=C_/sh(126)-1; S['12-1 ay momentum']=sh(21)/sh(252)-1; S['12-7 ay momentum']=sh(126)/sh(252)-1; S['3 yil getiri (uzun geri donus)']=sh(252)/sh(756)-1
S['Oynaklik 1 ay']=sd(21); S['Oynaklik 1 yil']=sd(252); S['En yuksek gunluk getiri (1 ay)']=df(ret).rolling(21,min_periods=15).max().values
m=bench['SPY'].pct_change(fill_method=None).values; x=df(ret); mm=pd.Series(m); cov=x.rolling(252,min_periods=200).cov(mm).values; var=mm.rolling(252).var().values[:,None]; S['Beta 1 yil']=cov/var
S['Risk ayarli momentum']=S['12-1 ay momentum']/S['Oynaklik 1 yil']
S['Carpiklik 1 yil']=x.rolling(252,min_periods=200).skew().values
v20,v250=[df(VV).rolling(k,min_periods=int(k*.8)).mean().values for k in(20,250)]; S['Hacim artisi 20/250 gun']=v20/v250; S['Hacim patlamasi 1/20 gun']=VV/v20
S['Para akisi (yukselen gun hacmi payi)']=(df(np.where(ret>0,VV,0)).rolling(63,min_periods=50).sum()/df(VV).rolling(63,min_periods=50).sum()).values
S['Islem tutari (buyukluk vekili)']=df(C_*VV).rolling(63,min_periods=50).mean().values
S['Amihud likidite eksikligi']=(df(np.abs(ret)/(C_*VV)).rolling(63,min_periods=50).mean()).values
mo=idx.month.values
def seas(t,h=21):
    o=[C_[t-252*k+h]/C_[t-252*k]-1 for k in range(1,6) if t-252*k>=0]; return np.nanmean(o,0) if len(o)>=3 else np.full(N,np.nan)
def nw(x,L):
    x=np.asarray(x); n=len(x); e=x-x.mean(); v=(e@e)/n+sum(2*(1-l/(L+1))*(e[l:]@e[:-l])/n for l in range(1,L+1)); return x.mean()/np.sqrt(v/n)
if __name__=='__main__':
    H=(21,63,252); ts=[t for t in me if idx[t]>=pd.Timestamp('2008-12-01')]; res=[]
    U={t:members(t)[0]&np.isfinite(Pn[t])&np.isfinite(MA200[t])&(Pn[t]>5)&(DV[t]>5e6) for t in ts}
    S['Mevsimsellik (ayni ay, 5 yil)']=None
    for k,a in S.items():
        for h in H:
            o=[];d=[]
            for t in ts:
                if t+h>=T: continue
                s=seas(t) if a is None else a[t]; u=U[t]&np.isfinite(s); f=FF[t+h]/FF[t]-1; u&=np.isfinite(f)
                if u.sum()<100: continue
                r=prank(np.where(u,s,np.nan)); o.append((np.mean(f[u&(r>=.9)])-np.mean(f[u]),np.mean(f[u&(r<=.1)])-np.mean(f[u]))); d.append(idx[t])
            o=np.array(o); d=pd.DatetimeIndex(d); L=max(1,round(h/21)); g=d<pd.Timestamp('2017-01-01')
            for side,j in(('yuksek',0),('dusuk',1)):
                q=o[:,j]*252/h*100; res.append((k,h,side,q.mean(),nw(q,L),q[g].mean(),nw(q[g],L),q[~g].mean(),nw(q[~g],L)))
    Z=pd.DataFrame(res,columns=['olcut','vade','uc','yillik','t','y1','t1','y2','t2']); Z.to_pickle('tech.pkl')
    pd.set_option('display.width',200); print('deneme sayisi',len(Z)); print('|t|>=3:'); print(Z[Z.t.abs()>=3].round(1).to_string(index=False)); print('en iyi 20 (pozitif)'); print(Z.sort_values('t',ascending=False).head(20).round(1).to_string(index=False)); print('en kotu 12'); print(Z.sort_values('t').head(12).round(1).to_string(index=False))
