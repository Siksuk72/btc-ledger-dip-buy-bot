import sys; sys.path.insert(0,".")
from engine import P,O,run,ASSETS
import itertools

def sma(c,n):
    return sum(c[-n:])/n if len(c)>=n else None

def bot(mean_n=12, dip=0.01, buy_pct=100, stop=0.02, trail=0.02,
        bounce=False, med_n=0, med_guard=0.0, breaker=0.0, breaker_cool=288):
    """Dip-buy + trailing stop, with optional bounce confirmation, medium-trend guard,
    and portfolio circuit breaker (halt entries for breaker_cool bars after E drops breaker below peak)."""
    st={a:{"in":False,"entry":0.0,"peak":0.0} for a in ASSETS}
    pk=[1.0]; halt_until=[-1]
    def dec(asset,s,E,held,pend,closes):
        if E>pk[0]: pk[0]=E
        if breaker and E < pk[0]*(1-breaker) and s>halt_until[0]:
            halt_until[0]=s+breaker_cool
        v=st[asset]; c=closes[-1]
        m=sma(closes,mean_n)
        if m is None: return None
        if not v["in"]:
            if held>0: v["in"]=True; v["entry"]=c; v["peak"]=c; return None
            if s<=halt_until[0]: return None
            if bounce and len(closes)>=2 and c<=closes[-2]: return None
            if med_n and (lambda mm: mm is None or c < mm*(1-med_guard))(sma(closes,med_n)): return None
            if c < m*(1-dip): return ("buy",buy_pct)
            return None
        else:
            if held<=0: v["in"]=False; return None
            v["peak"]=max(v["peak"],c)
            if c < v["entry"]*(1-stop): return ("sell",100)
            if c < v["peak"]*(1-trail): return ("sell",100)
            return None
    return dec

if __name__=="__main__":
    res=[]
    for bounce,med_n,med_guard,breaker,bcool in itertools.product(
        [False,True],[0,48],[0.0,0.01],[0.0,0.03],[288]):
        r=run(bot(bounce=bounce,med_n=med_n,med_guard=med_guard,breaker=breaker,breaker_cool=bcool))
        res.append((r["score"],r["F"],r["DD"],r["trades"],(bounce,med_n,med_guard,breaker)))
    res.sort(key=lambda x:x[0],reverse=True)
    for b in res:
        print("DEV score=%.4f F=%.4f DD=%.2f%% tr=%d %s"%(b[0],b[1],b[2]*100,b[3],b[4]))
