import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
import itertools

def sma(c,n):
    return sum(c[-n:])/n if len(c)>=n else None

def bot(mean_n, dip, buy_pct, stop, trail):
    st={a:{"in":False,"entry":0.0,"peak":0.0} for a in ASSETS}
    def dec(asset,s,E,held,pend,closes):
        v=st[asset]; c=closes[-1]
        m=sma(closes,mean_n)
        if m is None: return None
        if not v["in"]:
            if held>0: v["in"]=True; v["entry"]=c; v["peak"]=c; return None
            if c < m*(1-dip): return ("buy",buy_pct)
            return None
        else:
            if held<=0: v["in"]=False; return None
            v["peak"]=max(v["peak"],c)
            if c < v["entry"]*(1-stop): return ("sell",100)
            if c < v["peak"]*(1-trail): return ("sell",100)
            return None
    return dec

P0,O0=engine.P,engine.O
rows=[]
for mean_n,dip,pct,stop,trail in itertools.product([24,48,72],[0.01,0.015,0.02],[33,50,100],[0.02,0.03],[0.02,0.03,0.05]):
    mk=lambda mn=mean_n,d=dip,p=pct,st=stop,tr=trail: bot(mn,d,p,st,tr)
    rd=run(mk()); rh1=run(mk(),0,144); rh2=run(mk(),144,288)
    engine.P={a:list(reversed(P0[a])) for a in ASSETS}
    engine.O={a:list(reversed(O0[a])) for a in ASSETS}
    rr=run(mk())
    engine.P,engine.O=P0,O0
    rows.append((rd["score"],rr["score"],(rd["score"]+rr["score"])/2,min(rd["score"],rr["score"]),
                 rd["F"],rd["DD"],rd["trades"],rh1["score"],rh2["score"],
                 (mean_n,dip,pct,stop,trail)))
rows.sort(key=lambda x: x[2], reverse=True)
print("top by mean(dev,rev):")
for r in rows[:12]:
    print("dev=%.4f rev=%.4f mean=%.4f min=%.4f F=%.4f DD=%.2f%% tr=%d H1=%.4f H2=%.4f %s"%(r[0],r[1],r[2],r[3],r[4],r[5]*100,r[6],r[7],r[8],r[9]))
print("top by dev with rev>=0.93:")
for r in sorted([x for x in rows if x[1]>=0.93], key=lambda x:x[0], reverse=True)[:12]:
    print("dev=%.4f rev=%.4f mean=%.4f F=%.4f DD=%.2f%% tr=%d H1=%.4f H2=%.4f %s"%(r[0],r[1],r[2],r[4],r[5]*100,r[6],r[7],r[8],r[9]))
