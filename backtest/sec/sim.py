from core import *
def comp(F,w): return sum(v*np.nan_to_num(F[k],nan=.5) for k,v in w.items())/sum(w.values())
_cache={}
def FE(t):
    if t not in _cache: _cache[t]=feats(t)
    return _cache[t]
def sim(score,n=12,cap=3,exit='trend',cost=.001,start='2008-01-01',minscore=None,buf=None):
    """Weekly check on Fridays-ish (every 5 sessions). Positions drift; freed cash goes to the best new name."""
    t0=idx.searchsorted(pd.Timestamp(start)); hold={}; cash=1.; val=[];n_tr=0
    for t in range(t0,T):
        if hold:
            for i in list(hold):
                r=FF[t,i]/FF[t-1,i]-1; hold[i]*=1+(r if np.isfinite(r) else 0)
        if (t-t0)%5==0:
            for i in list(hold):
                dead=np.isnan(Pn[t-4:t+1,i]).all()
                tb=FF[t,i]<MA200[t,i] and MA50[t,i]<MA200[t,i]
                if dead or (exit=='trend' and tb): cash+=hold.pop(i)*(1-cost); n_tr+=1
            if exit=='rank' and (t-t0)%20==0 and hold:
                U,F,_=FE(t); s=np.where(U,score(F),np.nan); rk=np.argsort(np.argsort(-np.nan_to_num(s,nan=-9)))
                for i in list(hold):
                    if rk[i]>=buf: cash+=hold.pop(i)*(1-cost); n_tr+=1
            if len(hold)<n and cash>1e-6:
                U,F,_=FE(t); s=np.where(U,score(F),-9.); s=np.where(FF[t]>MA200[t],s,-9.) if exit=='trend' else s
                cnt={}
                for i in hold: cnt[SEC[i]]=cnt.get(SEC[i],0)+1
                new=[]
                for i in np.argsort(-s):
                    if len(hold)+len(new)>=n or s[i]<=-9: break
                    if i in hold or (SEC[i]!='?' and cnt.get(SEC[i],0)>=cap): continue
                    new.append(i); cnt[SEC[i]]=cnt.get(SEC[i],0)+1
                tot=cash+sum(hold.values()); each=min(cash/len(new),tot/n*1.5) if new else 0
                for i in new: hold[i]=each*(1-cost); cash-=each; n_tr+=1
        val.append(cash+sum(hold.values()))
    return pd.Series(val,index=idx[t0:]), n_tr
def st(s):
    r=s.pct_change().dropna(); y=len(r)/252
    return f"yillik %{100*((s.iloc[-1]/s.iloc[0])**(1/y)-1):5.1f}  en derin dusus %{100*(s/s.cummax()-1).min():4.0f}  Sharpe {r.mean()/r.std()*252**.5:.2f}"
if __name__=='__main__':
    a,k=sim(lambda F:comp(F,W)); b,_=sim(lambda F:comp(F,W),n=20,cap=5)
    B={'Site sistemi 12 hisse':a,'Ayni, 20 hisse':b,'S&P 500 (SPY)':bench['SPY'].loc['2008-01-01':],'S&P esit agirlik (RSP)':bench['RSP'].loc['2008-01-01':]}
    print('islem',k)
    for nm,(x,y) in {'2008-2026':('2008','2026'),'2008-2015':('2008','2015'),'2016-2022/8':('2016','2022-08'),'2022/9-2026':('2022-09','2026')}.items():
        print('==',nm); [print(f'   {q:26}',st(v.loc[x:y])) for q,v in B.items()]
    yr=pd.DataFrame({q:v.resample('YE').last().pct_change()*100 for q,v in B.items()}).round(0); yr.index=yr.index.year; print(yr.to_string())
    a.to_pickle('site_sim.pkl')
