from scan import *
from ff import capm
p=pd.read_csv('oap/pass.csv').s.tolist(); av=pd.read_csv('oap/avoid.csv').s.tolist(); A=table(V,Q); W=table(Lo,None,1)
slow=[s for s in p if doc.loc[s,'Portfolio Period']>=3]; fast=[s for s in p if s not in slow]
def rep(n,X,L):
    c=X[L].mean(axis=1); o=[]
    for a,b in(('1963-07','2004-12'),('2005-01','2014-12'),('2015-01','2025-12')):
        y=c.loc[a:b].dropna(); m=mk.loc[y.index]; e=y-m; al=capm(y/100,a,b); o.append(f'{a[:4]}-{b[:4]}: {cagr(y/100):5.1f} / piyasa {cagr(m/100):5.1f}  fark t {t(e):+.1f}  alfa {al[0]:+.1f} (t {al[1]:+.1f}) beta {al[2]:.2f}')
    print(n,len(L)); [print('   ',x) for x in o]
rep('GECENLER hepsi',V,p); rep('GECENLER yavas (3-12 ay)',V,slow); rep('GECENLER hizli (aylik)',V,fast); rep('buyuk sirket surumu, hepsi',Q,[s for s in p if s in Q]); rep('buyuk sirket, yavas',Q,[s for s in slow if s in Q]); rep('UZAK DUR grubu',Lo,av)
allc=[s for s in V.columns if s in set(A.s)]; rep('Elemesiz: tum olcutlerin en iyi dilimi',V,allc)
Z=A[A.s.isin(p)][['s','ad','per','fark','t','ho','tho']].sort_values('tho',ascending=False); print(Z.round(1).to_string(index=False)); print('sinavda onde:',(Z.ho>0).sum(),'/',len(Z),' t>=2:',(Z.tho>=2).sum())
print('uzak dur grubunda 2015+ geride kalan:',(W[W.s.isin(av)].ho<0).sum(),'/',len(av)); print(W[W.s.isin(av)][['s','fark','t','ho','tho']].sort_values('tho').round(1).to_string(index=False))
c=np.corrcoef(A.dropna(subset=['tho']).t,A.dropna(subset=['tho']).tho)[0,1]; print('2014 oncesi t ile 2015+ t korelasyonu',round(c,2)); print('tum olcutler 2015+: onde',(A.ho>0).mean().round(2),'t>=2',(A.tho>=2).sum(),'/',A.tho.notna().sum()); print(A.sort_values('tho',ascending=False).head(10)[['s','ad','fark','t','ho','tho']].round(1).to_string(index=False))
