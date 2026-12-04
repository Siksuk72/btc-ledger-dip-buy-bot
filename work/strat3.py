import sys; sys.path.insert(0,".")
from engine import P,O,run,ASSETS
import itertools

def sma(c,n):
    return sum(c[-n:])/n if len(c)>=n else None

def dipbuy(mean_n=24, dip=0.01, buy_pct=50, sell_mode="mean", tp=0.03, stop=0.02, trail=0.03, long_n=96, long_guard=0.03):
    st={a:{"in":False,"entry":0.0,"peak":0.0} for a in ASSETS}
    def dec(asset,s,E,held,pend,closes):
        v=st[asset]; c=closes[-1]
        m=sma(closes,mean_n); lg=sma(closes,long_n)
        if m is None: return None
        if not v["in"]:
            if held>0: v["in"]=True; v["entry"]=c; v["peak"]=c; return None
            if lg is not None and c < lg*(1-long_guard): return None  # long-term downtrend: stay out
            if c < m*(1-dip): return ("buy",buy_pct)
            return None
        else:
            if held<=0: v["in"]=False; return None
            v["peak"]=max(v["peak"],c)
            if c < v["entry"]*(1-stop): return ("sell",100)
            if tp and c >= v["entry"]*(1+tp): return ("sell",100)
            if sell_mode=="mean" and c >= m: return ("sell",100)
            if sell_mode=="trail" and c < v["peak"]*(1-trail): return ("sell",100)
            if sell_mode=="mean+trail":
                if c >= m: return ("sell",100)
                if c < v["peak"]*(1-trail): return ("sell",100)
            return None
    return dec

res=[]
for mean_n,dip,pct,sm,tp,stop,trail,lg in itertools.product(
    [12,24,48],[0.005,0.01,0.015,0.02],[33,50,100],["mean","trail","mean+trail"],[None,0.03,0.05],[0.02,0.03],[0.02,0.03],[0.03,1.0]):
    r=run(dipbuy(mean_n,dip,pct,sm,tp,stop,trail,96,lg))
    res.append((r["score"],r["F"],r["DD"],r["trades"],(mean_n,dip,pct,sm,tp,stop,trail,lg)))
res.sort(key=lambda x:x[0],reverse=True)
for b in res[:20]:
    print("score=%.4f F=%.4f DD=%.2f%% tr=%d %s"%(b[0],b[1],b[2]*100,b[3],b[4]))
