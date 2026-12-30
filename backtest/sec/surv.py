from newsys import *
from fund import load,pack,SUB,norm
# members without price history: would the measure have picked them?
rows=[]; tot=[]
for y in range(2011,2027):
    t=idx.searchsorted(pd.Timestamp(f'{y}-04-01')); r=mem[mem['date']<=idx[t]].iloc[-1]['tickers'].split(','); miss=[x for x in r if tmap.get(x,x) not in pos]
    U,F=feat(t); b=BASE[y]; sh=np.sort(-b['shg'][U&np.isfinite(b['shg'])]) # ascending change in share count
    d=load(y); s=SUB[y]; k=0
    for x in miss:
        c=s[s.pre==norm(x)]
        if not len(c): continue
        R=sorted(c.itertuples(),key=lambda r:(not r.form.startswith('10-K'),r.form.endswith('/A'),r.filed))
        for q in R:
            o=pack(d.get(q.adsh,{}),q.form,q.fp,q.period)
            if o and np.isfinite(o['sh']) and np.isfinite(o['sh1']) and o['sh1']>0:
                g=o['sh']/o['sh1']-1; k+=1; rows.append((y,x,g,(sh<g).sum())); break
    tot.append((y,len(miss),k))
R_=pd.DataFrame(rows,columns=['y','t','g','rank'])
print('yil, fiyatsiz uye, bilancosu bulunan:',tot)
for n in(12,30): print(f'ilk {n} icine girecek fiyatsiz sirket (yil basina):',R_[R_['rank']<n].groupby('y').size().reindex(range(2011,2027),fill_value=0).to_dict())
print(R_[R_['rank']<30].sort_values(['y','rank']).assign(g=lambda x:(100*x.g).round(0)).groupby('y').apply(lambda x:' '.join(f'{a}({b:.0f}%)' for a,b in zip(x.t,x.g)),include_groups=False).to_string())
