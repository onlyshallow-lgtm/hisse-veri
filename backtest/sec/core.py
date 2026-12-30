import numpy as np, pandas as pd, warnings, json
warnings.filterwarnings("ignore")
D='/home/claude/hisse-veri/backtest/'
C=pd.read_csv(D+'data/close.csv.gz',index_col=0,parse_dates=True).sort_index()
V=pd.read_csv(D+'data/volume_k.csv.gz',index_col=0,parse_dates=True).reindex(C.index)*1000
R0=C.pct_change(fill_method=None)
bad=[c for c in C.columns if (R0[c].abs()>2).any()]           # ticker reuse / broken series
C=C.drop(columns=bad); V=V[C.columns]
tmap=pd.read_csv(D+'data/ticker_map.csv',index_col=0)['yahoo'].to_dict()
sec=pd.read_csv(D+'sectors.csv').set_index('Symbol')['GICS Sector']; sec.index=sec.index.str.replace('.','-',regex=False)
mem=pd.read_csv(D+'sp500_members.csv'); mem['date']=pd.to_datetime(mem['date']); mem=mem.sort_values('date').reset_index(drop=True)
bench=C[['SPY','RSP']]; cols=[c for c in C.columns if c not in('SPY','RSP')]
P=C[cols]; Vv=V[cols]; idx=P.index; Pn=P.values; T,N=Pn.shape
SEC=np.array([sec.get(c,'?') for c in cols]); pos={c:i for i,c in enumerate(cols)}
FF=P.ffill().values; R=np.full((T,N),np.nan); R[1:]=Pn[1:]/Pn[:-1]-1
def roll(a,n,f,mp): return getattr(pd.DataFrame(a).rolling(n,min_periods=mp),f)().values
MA50,MA200=roll(Pn,50,'mean',45),roll(Pn,200,'mean',180); HI=roll(Pn,252,'max',240); SD=roll(R,252,'std',240)*np.sqrt(252)
UPS=roll(np.where(np.isnan(R),np.nan,np.sign(R)),231,'mean',210); DV=roll(Pn*Vv.values,20,'mean',15)
me=pd.Series(range(T),index=idx).groupby(idx.to_period('M')).last(); me=[t for t in me.values if idx[t]>=pd.Timestamp('2007-12-01')]
def members(t):
    row=mem[mem['date']<=idx[t]].iloc[-1]; m=np.zeros(N,bool)
    for x in row['tickers'].split(','):
        i=pos.get(tmap.get(x,x)); 
        if i is not None: m[i]=True
    return m, len(row['tickers'].split(','))
def prank(x):
    r=np.full(x.shape,np.nan); ok=np.isfinite(x)
    r[ok]=pd.Series(x[ok]).rank(method='average').values/ok.sum(); return r
W=dict(ram=.27,r6=.17,r3=.07,hi=.14,trend=.11,sec=.10,smooth=.14)
def feats(t):
    p=Pn[t]; M,nm=members(t)
    U=M&np.isfinite(p)&np.isfinite(HI[t])&np.isfinite(SD[t])&np.isfinite(MA200[t])&(p>5)&(DV[t]>5e6)&np.isfinite(Pn[t-251])
    f=dict(ram=(Pn[t-21]/Pn[t-251]-1)/SD[t],r6=p/Pn[t-126]-1,r3=p/Pn[t-63]-1,r1=p/Pn[t-21]-1,hi=p/HI[t]-1,
           trend=np.where((p>MA200[t])&(MA50[t]>MA200[t]),1.,np.where(p>MA200[t],.5,0.)),smooth=UPS[t-21],lowvol=-SD[t],mom=Pn[t-21]/Pn[t-251]-1)
    s=np.full(N,np.nan)
    for g in np.unique(SEC[U]):
        k=U&(SEC==g)
        if g!='?' and k.sum()>=5: s[k]=np.nanmedian(f['r6'][k])
    f['sec']=s
    return U,{k:prank(np.where(U,v,np.nan)) for k,v in f.items()},nm
