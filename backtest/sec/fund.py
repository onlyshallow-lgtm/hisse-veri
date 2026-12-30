"""Annual point-in-time fundamentals from SEC Q1 filings (filed Jan-Mar of year y, used from 1 April y)."""
from fmap import *
REV=["RevenueFromContractWithCustomerExcludingAssessedTax","Revenues","RevenueFromContractWithCustomerIncludingAssessedTax","SalesRevenueNet","RevenuesNetOfInterestExpense","SalesRevenueGoodsNet"]
COST=["CostOfRevenue","CostOfGoodsAndServicesSold","CostOfGoodsSold"]
SH=["WeightedAverageNumberOfDilutedSharesOutstanding","WeightedAverageNumberOfShareOutstandingBasicAndDiluted","WeightedAverageNumberOfSharesOutstandingBasic"]
CFO=["NetCashProvidedByUsedInOperatingActivities","NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
def dd(s): return pd.Timestamp(s)
def load(y):
    d=collections.defaultdict(lambda:collections.defaultdict(dict))
    for l in open(f'fs/num_{y}.tsv'):
        a,t,e,q,u,v=l.rstrip('\n').split('\t')
        if not v or u not in('USD','shares'): continue
        d[a][t][(e,int(q))]=float(v)
    return d
def pack(f,form,fp,period):
    k=form.startswith('10-K'); ni=f.get('NetIncomeLoss') or f.get('ProfitLoss') or f.get('NetIncomeLossAvailableToCommonStockholdersBasic') or {}
    if k: n=4
    else:
        n={'Q1':1,'Q2':2,'Q3':3}.get(fp)
        if not n: return None
    ends=sorted({e for (e,q) in ni if q==n}|{e for t in CFO for (e,q) in f.get(t,{}) if q==n},reverse=True)
    if not ends: return None
    e0=next((e for e in ends if abs((dd(e)-dd(period)).days)<=20),None)
    if e0 is None: return None
    e1=next((e for e in ends if 350<=(dd(e0)-dd(e)).days<=380),None)
    def g(tags,e,q=n):
        if e is None: return np.nan
        for t in ([tags] if isinstance(tags,str) else tags):
            v=f.get(t,{}).get((e,q))
            if v is not None: return v
        return np.nan
    s=4/n; o={}
    bal=lambda t,e:next((v for (x,q),v in f.get(t,{}).items() if q==0 and e and abs((dd(x)-dd(e)).days)<=10),np.nan)
    N=['NetIncomeLoss','ProfitLoss','NetIncomeLossAvailableToCommonStockholdersBasic']
    o['ni'],o['ni1']=g(N,e0)*s,g(N,e1)*s
    rv=lambda e:max([x for x in (g(t,e) for t in REV) if np.isfinite(x)] or [np.nan])
    o['rev'],o['rev1']=rv(e0)*s,rv(e1)*s
    gp=g('GrossProfit',e0); c=g(COST,e0); o['gp']=(gp if np.isfinite(gp) else rv(e0)-c)*s
    o['cfo']=g(CFO,e0)*s; o['cap']=g(['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets'],e0)*s
    o['div']=g(['PaymentsOfDividendsCommonStock','PaymentsOfDividends','PaymentsOfOrdinaryDividends','DividendsCommonStockCash','DividendsCommonStock','Dividends'],e0)*s; o['oi']=g('OperatingIncomeLoss',e0)*s; o['ie']=g(['InterestExpense','InterestExpenseNonoperating','InterestExpenseDebt'],e0)*s
    o['a'],o['a1']=bal('Assets',e0),(bal('Assets',e1) if k else np.nan)
    sh=lambda e:g(SH,e) if k or n==1 else (g(SH,e,1) if np.isfinite(g(SH,e,1)) else g(SH,e))
    EP=f.get('EarningsPerShareDiluted',{}); nq=4 if k else 1
    def imp(e):
        a,b=g(N,e,nq),EP.get((e,nq))
        return a/b if b and abs(b)>=.2 and np.isfinite(a) and a/b>0 else np.nan
    o['sh'],o['sh1']=sh(e0),sh(e1)
    if not(np.isfinite(o['sh']) and np.isfinite(o['sh1'])): o['sh'],o['sh1']=imp(e0),imp(e1)
    o['per']=e0; o['per1']=e1; o['k']=k
    o['shall']={e:v for t in SH[::-1] for (e,q),v in f.get(t,{}).items() if q==nq}
    for (e,q) in EP:
        if q==nq and e not in o['shall'] and np.isfinite(imp(e)): o['shall'][e]=imp(e)
    return o
def build():
    G={}
    for y in range(2010,2027):
        d=load(y); s=SUB[y]; by=collections.defaultdict(list)
        for r in s.itertuples(): by[r.cik].append(r)
        for t in cols:
            c=cik(y,t)
            if not c: continue
            R=sorted(by[c],key=lambda r:(not r.form.startswith('10-K'),r.form.endswith('/A'),r.filed))
            for r in R:
                o=pack(d.get(r.adsh,{}),r.form,r.fp,r.period)
                if o and np.isfinite(o['a']): o['cik']=c; o['filed']=r.filed; G[(y,t)]=o; break
    pickle.dump(G,open('fund.pkl','wb')); return G

def caps(G):
    """split factor to the current share basis, then market cap at 1 April with dividends added back (prices are total-return adjusted)"""
    meta=json.load(open('/root/fix/hist.json'))['meta']; hp=json.load(open('/root/fix/hist.json'))['px']; MC={}; bad=[]
    for t in cols:
        Y=sorted((y for (y,x) in G if x==t),reverse=True); F=1.; g=1.; nxt=None; i=pos[t]
        for y in Y:
            o=G[(y,t)]; sh=o['sh']
            if nxt is None or nxt[0]!=y+1:
                m=meta.get(t.replace('-','.')) or meta.get(t) or {}; p=next((v for v in reversed(hp.get(t.replace('-','.'),hp.get(t,[]))) if v),None)
                if y==2026 and m.get('mc') and p and np.isfinite(sh):
                    r=m['mc']/p/sh
                    F=next((k for k in (2,3,4,5,8,10,15,20,25,50,.5,.2,.1,.05) if abs(np.log(r/k))<.12),1.)
            else:
                a=nxt[1]['shall'].get(o['per']); b=o['shall'].get(o['per'])
                if a and b:
                    r=a/b
                    if (r>1.2 or r<.83) and 1/60<r<60: F*=r      # beyond that it is a units error in one filing
            tt=min(idx.searchsorted(pd.Timestamp(f'{y}-04-01')),T-1); px=FF[tt,i]
            if np.isfinite(sh) and np.isfinite(px):
                base=px*sh*F*g; dv=nxt[1]['div'] if nxt and nxt[0]==y+1 and np.isfinite(nxt[1]['div']) else (o['div']*.65 if y==2026 and np.isfinite(o['div']) else (o['div'] if np.isfinite(o['div']) else 0))
                mc=base+max(0,min(dv,base*.15)); MC[(y,t)]=(mc,tt); g=mc/(px*sh*F)
            nxt=(y,o)
    return MC
if __name__=='__main__':
    G=build(); MC=caps(G); pickle.dump(MC,open('mc.pkl','wb'))
    D_=pd.DataFrame([{**{k:v for k,v in o.items() if k!='shall'},'y':y,'t':t,'mc':MC.get((y,t),(np.nan,))[0]} for (y,t),o in G.items()]); D_.to_pickle('fund_df.pkl')
    print(D_.groupby('y')[['sh','sh1','mc']].agg(lambda x:x.notna().mean()).round(2).T.to_string())
    chk={('AAPL',2015):725,('MSFT',2012):271,('JNJ',2013):227,('WMT',2014):247,('T',2014):184,('XOM',2012):410,('KO',2016):201,('NVDA',2020):161,('AMZN',2018):705,('GE',2016):295,('IBM',2013):238,('TSLA',2021):635,('CVX',2020):127,('MO',2017):138,('C',2018):172,('PFE',2020):181,('GOOG',2022):1860,('AVGO',2022):257,('INTC',2014):128,('VZ',2020):222}
    for (t,y),v in chk.items(): print(t,y,'hesap',MC.get((y,t),(np.nan,))[0]/1e9,'bilinen ~',v)
