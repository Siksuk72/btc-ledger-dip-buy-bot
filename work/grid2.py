import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
import itertools

def sma(c,n):
    return sum(c[-n:])/n if len(c)>=n else None

def bot(core_mean=72, core_dip=0.02, core_pct=50, core_trail=0.05,
        scout_mean=24, scout_dip=0.01, scout_pct=33, scout_trail=0.03,
        stop=0.02, scout_on=True):
    # per-asset legs: 0=flat, 1=scout only, 2=core (or scout+core)
    st={a:{"legs":0,"entry":0.0,"peak":0.0,"core":False} for a in ASSETS}
    def dec(asset,s,E,held,pend,closes):
        v=st[asset]; c=closes[-1]
        cm=sma(closes,core_mean); sm=sma(closes,scout_mean)
        if cm is None or sm is None: return None
        if v["legs"]==0:
            if held>0: v["legs"]=1; v["entry"]=c; v["peak"]=c; return None
            if c < cm*(1-core_dip): v["core"]=True; return ("buy",core_pct)
            if scout_on and c < sm*(1-scout_dip): return ("buy",scout_pct)
            return None
        else:
            if held<=0: v["legs"]=0; v["core"]=False; return None
            v["peak"]=max(v["peak"],c)
            if c < v["entry"]*(1-stop): return ("sell",100)
            tr = core_trail if v["core"] else scout_trail
            if c < v["peak"]*(1-tr): return ("sell",100)
            # add core leg on deeper dip while holding scout only
            if (not v["core"]) and c < cm*(1-core_dip):
                v["core"]=True
                return ("buy",core_pct)
            return None
    return dec

P0,O0=engine.P,engine.O
def ev(mk):
    rd=run(mk()); rh1=run(mk(),0,144); rh2=run(mk(),144,288)
    engine.P={a:list(reversed(P0[a])) for a in ASSETS}
    engine.O={a:list(reversed(O0[a])) for a in ASSETS}
    rr=run(mk()); engine.P,engine.O=P0,O0
    return rd,rh1,rh2,rr
rows=[]
for ct,cp,sd,sp,st_ in itertools.product([0.05],[50],[0.01],[33],[0.03]):
    mk=lambda ct=ct,cp=cp,sd=sd,sp=sp,st_=st_: bot(core_trail=ct,core_pct=cp,scout_dip=sd,scout_pct=sp,scout_trail=st_)
    rd,rh1,rh2,rr=ev(mk)
    rows.append((rd,rr,rh1,rh2,("core72/2%%/50/trail5 + scout24/1%%/33/trail3",)))
# scout off (core only) for comparison
mk=lambda: bot(scout_on=False)
rd,rh1,rh2,rr=ev(mk); rows.append((rd,rr,rh1,rh2,("core only",)))
# scout only
mk=lambda: bot(core_dip=1.0)
rd,rh1,rh2,rr=ev(mk); rows.append((rd,rr,rh1,rh2,("scout only",)))
for rd,rr,rh1,rh2,lab in rows:
    print("%s: DEV=%.4f F=%.4f DD=%.2f%% tr=%d | H1=%.4f tr=%d | H2=%.4f tr=%d | REV=%.4f F=%.4f DD=%.2f%% tr=%d"%(
        lab[0],rd["score"],rd["F"],rd["DD"]*100,rd["trades"],rh1["score"],rh1["trades"],rh2["score"],rh2["trades"],
        rr["score"],rr["F"],rr["DD"]*100,rr["trades"]))
