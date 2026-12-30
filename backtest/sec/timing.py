from ff import *
# market timing on the whole US market, monthly 1926-2026: hold the market only when above its N-month average, else T-bills
I=(1+M).cumprod(); rf=F['RF']
def st(r): 
    c=(1+r).cumprod(); x=r-rf.loc[r.index]; return f'{cagr(r):5.1f}  dd {100*((c/c.cummax()).min()-1):4.0f}  Sharpe {x.mean()/x.std()*12**.5:.2f}'
for a,b in(('1927-07','2026-10'),('1927-07','1965-12'),('1966-01','1995-12'),('1996-01','2026-10'),('2010-01','2026-10')):
    print(a,b); print('  piyasa          ',st(M.loc[a:b]))
    for n in(6,10,12):
        s=(I>I.rolling(n).mean()).shift(1).fillna(False); r=M.where(s,rf)-(s!=s.shift(1))*.001; print(f'  {n:2} aylik ortalama ',st(r.loc[a:b]),f'piyasada %{100*s.loc[a:b].mean():.0f}')
    s=((1+M).rolling(12).apply(np.prod)>(1+rf).rolling(12).apply(np.prod)).shift(1).fillna(False); r=M.where(s,rf)-(s!=s.shift(1))*.001; print('  12 ay mutlak mom ',st(r.loc[a:b]))
