import pandas as pd,numpy as np
from ff import F,M,cagr
D='/mnt/user-data/uploads/sec/'; mk=(M*100)
def wide(f,p):
    d=pd.read_parquet(D+f+'.parquet'); d['m']=pd.PeriodIndex(d.date,freq='M')
    if p=='top': d=d[d.port!='LS']; k=d.groupby('signalname').port.transform('max'); d=d[d.port==k]
    else: d=d[d.port==p]
    n=d.pivot_table(index='m',columns='signalname',values='Nlong'); return d.pivot_table(index='m',columns='signalname',values='ret'),n
V,Nv=wide('PredictorAltPorts_DecilesVW','10'); Lo,_=wide('PredictorAltPorts_DecilesVW','01'); Q,_=wide('PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct','top')
V=V.where(Nv>=10)
doc=pd.read_csv('oap/SignalDoc.csv').set_index('Acronym')
ex=lambda X:X.sub(mk.reindex(X.index),axis=0)
t=lambda x:x.mean()/x.std()*len(x)**.5
CUT='2014-12'
def table(X,Y,sgn=1):
    r=[]
    for s in X.columns:
        a=ex(X)[s].dropna()*sgn; tr=a.loc[:CUT]; ho=a.loc['2015-01':]
        if len(tr)<240: continue
        py=int(doc.loc[s,'Year']); pp=tr.loc[f'{py+1}-01':]; l=(ex(Y)[s].dropna()*sgn).loc[:CUT] if Y is not None and s in Y else pd.Series(dtype=float)
        r.append((s,doc.loc[s,'LongDescription'][:44],doc.loc[s,'Cat.Economic'],doc.loc[s,'Portfolio Period'],py,len(tr),12*tr.mean(),t(tr),12*pp.mean() if len(pp)>=24 else np.nan,len(pp),12*l.mean() if len(l) else np.nan,t(l) if len(l) else np.nan,12*ho.mean() if len(ho)>60 else np.nan,t(ho) if len(ho)>60 else np.nan))
    return pd.DataFrame(r,columns='s ad kat per yil n fark t pub npub buyuk tb ho tho'.split())
if __name__=='__main__':
    pd.set_option('display.width',230); pd.set_option('display.max_rows',200)
    A=table(V,Q); print('sinanan',len(A),'| t>=2:',(A.t>=2).sum(),'| t>=3:',(A.t>=3).sum())
    P=A[(A.t>=3)&(A.buyuk>0)&((A['pub']>0))]; print('GECEN',len(P)); print(P.sort_values('t',ascending=False).drop(columns=['ho','tho']).round(1).to_string(index=False))
    P.s.to_csv('oap/pass.csv',index=False)
    Bk=A[(A.t>=3)&~A.s.isin(P.s)]; print('t>=3 ama elenen'); print(Bk.drop(columns=['ho','tho']).round(1).to_string(index=False))
    W=table(Lo,None,1); W=W[(W.t<=-3)&(W['pub']<0)]; print('UZAK DURULACAK (en kotu dilim, t<=-3, yayin sonrasi da geride):',len(W)); print(W.sort_values('t').drop(columns=['ho','tho','buyuk','tb']).head(30).round(1).to_string(index=False)); W.s.to_csv('oap/avoid.csv',index=False)
