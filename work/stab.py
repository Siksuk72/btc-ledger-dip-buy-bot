import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
from grid2 import bot
P0,O0=engine.P,engine.O
def ev(mk):
    rd=run(mk())
    engine.P={a:list(reversed(P0[a])) for a in ASSETS}
    engine.O={a:list(reversed(O0[a])) for a in ASSETS}
    rr=run(mk()); engine.P,engine.O=P0,O0
    return rd,rr
base=dict(core_mean=72,core_dip=0.02,core_pct=50,core_trail=0.05,scout_mean=24,scout_dip=0.01,scout_pct=33,scout_trail=0.03,stop=0.02)
def show(label, **over):
    kw=dict(base); kw.update(over)
    rd,rr=ev(lambda: bot(**kw))
    print("%-28s DEV=%.4f F=%.4f DD=%.2f%% tr=%d | REV=%.4f F=%.4f DD=%.2f%% tr=%d"%(
        label,rd["score"],rd["F"],rd["DD"]*100,rd["trades"],rr["score"],rr["F"],rr["DD"]*100,rr["trades"]))
show("BASE")
for k,v in [("core_dip",0.015),("core_dip",0.025),("core_trail",0.04),("core_trail",0.06),
            ("scout_dip",0.008),("scout_dip",0.012),("scout_trail",0.02),("scout_trail",0.04),
            ("core_pct",40),("core_pct",60),("scout_pct",25),("scout_pct",40),
            ("stop",0.015),("stop",0.03),("core_mean",48),("core_mean",96),("scout_mean",12),("scout_mean",48)]:
    show("%s=%s"%(k,v), **{k:v})
