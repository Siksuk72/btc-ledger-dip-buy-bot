import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
from strat3 import dipbuy
# time-reversed market: prices run backwards (a ~9% decline for ETH/RAY, ~7% SOL)
engine.P={a:list(reversed(engine.P[a])) for a in ASSETS}
engine.O={a:list(reversed(engine.O[a])) for a in ASSETS}
# strat3 imported engine.P at import time? No - it uses run() from engine which reads engine.P globals at call time.
# But strat3's decide uses closes passed in; fine. Re-import run binding: run uses module-global P,O of engine.
import importlib
cands=[
 ("A dip12/1%/100/trail2", dict(mean_n=12,dip=0.01,buy_pct=100,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
 ("B dip48/1.5%/50/trail3", dict(mean_n=48,dip=0.015,buy_pct=50,sell_mode="trail",tp=None,stop=0.02,trail=0.03,long_n=96,long_guard=0.03)),
 ("C dip48/1.5%/100/trail2", dict(mean_n=48,dip=0.015,buy_pct=100,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
 ("D dip12/1%/100/trail3/tp3", dict(mean_n=12,dip=0.01,buy_pct=100,sell_mode="trail",tp=0.03,stop=0.02,trail=0.03,long_n=96,long_guard=0.03)),
]
for name,kw in cands:
    r=run(dipbuy(**kw))
    print("REVERSED (declining) %s: F=%.4f DD=%.2f%% score=%.4f tr=%d"%(name,r["F"],r["DD"]*100,r["score"],r["trades"]))
# hold baseline on reversed
r=run(lambda a,s,E,h,p,c: None)
print("REVERSED hold: F=%.4f score=%.4f"%(r["F"],r["score"]))
