import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
import itertools

def sma(c,n):
    return sum(c[-n:])/n if len(c)>=n else None

def bot(mean_n=12, dip=0.01, buy_pct=100, stop=0.02, trail=0.02,
        ret_n=0, ret_min=-1.0):
    """Dip-buy + trailing stop. ret filter: only buy if (c / closes[-ret_n-1] - 1) >= ret_min."""
    st={a:{"in":False,"entry":0.0,"peak":0.0} for a in ASSETS}
    def dec(asset,s,E,held,pend,closes):
        v=st[asset]; c=closes[-1]
        m=sma(closes,mean_n)
        if m is None: return None
        if not v["in"]:
            if held>0: v["in"]=True; v["entry"]=c; v["peak"]=c; return None
            if ret_n and len(closes)>ret_n and (c/closes[-ret_n-1]-1) < ret_min: return None
            if c < m*(1-dip): return ("buy",buy_pct)
            return None
        else:
            if held<=0: v["in"]=False; return None
            v["peak"]=max(v["peak"],c)
            if c < v["entry"]*(1-stop): return ("sell",100)
            if c < v["peak"]*(1-trail): return ("sell",100)
            return None
    return dec

def eval_all(mk, label):
    r=run(mk())
    out="%s DEV score=%.4f F=%.4f DD=%.2f%% tr=%d"%(label,r["score"],r["F"],r["DD"]*100,r["trades"])
    # halves
    r1=run(mk(),0,144); r2=run(mk(),144,288)
    out+=" | H1 sc=%.4f F=%.4f tr=%d | H2 sc=%.4f F=%.4f tr=%d"%(r1["score"],r1["F"],r1["trades"],r2["score"],r2["F"],r2["trades"])
    # reversed market
    P0,O0=engine.P,engine.O
    engine.P={a:list(reversed(engine.P[a])) for a in ASSETS}
    engine.O={a:list(reversed(engine.O[a])) for a in ASSETS}
    rr=run(mk())
    engine.P,engine.O=P0,O0
    out+=" | REV score=%.4f F=%.4f DD=%.2f%% tr=%d"%(rr["score"],rr["F"],rr["DD"]*100,rr["trades"])
    print(out)

for ret_n,ret_min in [(0,-1.0),(24,-0.02),(24,-0.015),(24,-0.03),(48,-0.02),(48,-0.03),(12,-0.015)]:
    eval_all(lambda rn=ret_n,rm=ret_min: bot(ret_n=rn,ret_min=rm), "ret%d/%s"%(ret_n,ret_min))
for pct in [67,100]:
    eval_all(lambda p=pct: bot(buy_pct=p,ret_n=24,ret_min=-0.02), "pct%d ret24/-2%%"%pct)
