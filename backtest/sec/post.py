from newsys import *
import newsys
# post-hoc variants (seen after the first result): share count change alone
_f=newsys.feat
def feat2(t):
    U,F=_f(t)
    if 'shg_ok' not in F and '_ok' in F: F['shg_ok']=np.where(F['_ok'],F['shg'],np.nan); F['shg+KAR']=prank(np.where(U,np.nan_to_num(F['shg'],nan=.5)+.5*np.nan_to_num(F['KARLILIK'],nan=.5)+.5*np.nan_to_num(F['UCUZLUK'],nan=.5),np.nan))
    return U,F
newsys.feat=feat2
if __name__=='__main__':
    J=[(k,n,c,ex,o,0) for k in('shg','shg_ok','ag') for n,c in((12,3),(30,8)) for ex in(None,'spy') for o in range(12)]
    O=report(J); pickle.dump(O,open('post.pkl','wb'))
    # calendar years
    e=pickle.load(open('newsys.pkl','rb')); Y=pd.DataFrame({'geri alim 12':O[('shg',12,None)],'geri alim 30':O[('shg',30,None)],'SPY':e['SPY'],'esit':e['EW']}).resample('YE').last().pct_change().mul(100).round(0); Y.index=Y.index.year; print(Y.T.to_string())
