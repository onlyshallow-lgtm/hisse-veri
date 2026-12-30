from scan import *
from ff import capm
av=pd.read_csv('oap/avoid.csv').s.tolist()
QL,_=wide('PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct','01')
def rep(n,c):
    o=[]
    for a,b in(('1963-07','2004-12'),('2005-01','2014-12'),('2015-01','2025-12')):
        y=c.loc[a:b].dropna(); m=mk.loc[y.index]; al=capm(y/100,a,b); o.append(f'{cagr(y/100):5.1f} vs {cagr(m/100):5.1f} (t {t(y-m):+.1f}, alfa t {al[1]:+.1f})')
    print(f'{n:44}',' | '.join(o))
print('1963-2004 | 2005-2014 | 2015-2025'); rep('uzak dur, tum piyasa',Lo[av].mean(axis=1)); L=[s for s in av if s in QL and s!='IO_ShortInterest']; rep('uzak dur, en kucuk %20 haric',QL[L].mean(axis=1))
for s in('ShareIss1Y','Mom12m','RealizedVol','MaxRet','NOA','XFIN'): rep('  '+s,QL[s])
