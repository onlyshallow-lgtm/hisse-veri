import zipfile,re,numpy as np,pandas as pd
D='/mnt/user-data/uploads/sec/'
def rd(f,title):
    z=zipfile.ZipFile(D+f+'.zip'); L=z.read(z.namelist()[0]).decode('latin1').splitlines(); i=next(k for k,l in enumerate(L) if l.strip().startswith(title)) if title else next(k for k,l in enumerate(L) if l.startswith(',Mkt'))-1
    h=[c.strip() for c in L[i+1].split(',')][1:]; o={}
    for l in L[i+2:]:
        p=[c.strip() for c in l.split(',')]
        if not re.fullmatch(r'\d{6}',p[0]): break
        o[pd.Period(p[0],'M')]=[float(x) for x in p[1:]]
    d=pd.DataFrame(o,index=h).T; return d.where(d>-99)/100
F=rd('F-F_Research_Data_Factors_CSV',''); M=F['Mkt-RF']+F['RF']
NIv,NIe=rd('Portfolios_Formed_on_NI_CSV','Value Weighted Returns -- Monthly'),rd('Portfolios_Formed_on_NI_CSV','Equal Weighted Returns -- Monthly')
INv=rd('Portfolios_Formed_on_INV_CSV','Average Value Weight Returns -- Monthly')
S=rd('25_Portfolios_ME_NI_5x5_CSV','Average Value Weighted Returns -- Monthly'); SI=rd('25_Portfolios_ME_INV_5x5_CSV','Average Value Weight')
def cagr(x): return 100*((1+x).prod()**(12/len(x))-1)
def t(x): return x.mean()/x.std()*len(x)**.5
def capm(x,a,b):
    y=(x-F['RF']).loc[a:b].dropna(); m=F['Mkt-RF'].loc[y.index]; X=np.c_[np.ones(len(m)),m]; c,*_=np.linalg.lstsq(X,y.values,rcond=None); e=y.values-X@c; s=np.sqrt(e@e/(len(y)-2)*np.linalg.inv(X.T@X)[0,0]); return 1200*c[0],c[0]/s,c[1]
P=[('1963-07','2009-12'),('2010-01','2026-10'),('2017-01','2026-10'),('1963-07','2026-10')]
def show(n,x,cost=0.):
    o=[]
    for a,b in P:
        y=x.loc[a:b].dropna()-cost/12; m=M.loc[y.index]; al=capm(x-cost/12,a,b); o.append(f'{cagr(y)-cagr(m):+5.1f} (t {t(y-m):+.1f}; a {al[0]:+.1f} t {al[1]:+.1f} b {al[2]:.2f})')
    print(f'{n:26}',' | '.join(o))
if __name__=='__main__':
    print('piyasa',[round(cagr(M.loc[a:b]),1) for a,b in P]); print('sutunlar: yillik fark (t; CAPM alfa, t, beta) donem',P)
    show('Geri alim (NI<0), VW',NIv['< 0']); show('En cok ihrac (Hi 20), VW',NIv['Hi 20']); show('Hi 10 VW',NIv['Hi 10']); show('Geri alim EW',NIe['< 0'])
    for c in S.columns:
        if 'NegNI' in c or c in('BIG HiNI','ME4 HiNI'): show(c,S[c])
    show('Varlik az buyuyen Lo 30',INv['Lo 30']); show('Varlik Lo 20',INv['Lo 20']); print(list(SI.columns)); 
    for c in SI.columns[15:16].tolist()+SI.columns[20:21].tolist(): show(c,SI[c])
    show('buyuk ikisi: ME4+BIG NegNI',(S['ME4 NegNI']+S['BIG NegNI'])/2); show(' ayni, 0,2 maliyet',(S['ME4 NegNI']+S['BIG NegNI'])/2,.002)
    x=NIv['< 0']; m=M.loc[x.index]; d=((1+x).rolling(120).apply(np.prod)**.1-(1+m).rolling(120).apply(np.prod)**.1).dropna(); print('10 yillik pencerede onde oldugu pay',round((d>0).mean()*100),'en kotu',round(d.min()*100,1),'en iyi',round(d.max()*100,1)); d2=((1+x).rolling(12).apply(np.prod)-(1+m).rolling(12).apply(np.prod)).dropna(); print('12 ayda geride kalma',round((d2<0).mean()*100))
    cu=lambda r:(1+r).cumprod(); print('en derin dusus',[round(100*((cu(r)/cu(r).cummax()).min()-1)) for r in (x,m)])
    dec=pd.DataFrame({'fark':[cagr(x.loc[f'{a}-01':f'{a+9}-12'])-cagr(m.loc[f'{a}-01':f'{a+9}-12']) for a in range(1970,2027,10)]},index=range(1970,2027,10)).round(1).T; print(dec.to_string())
