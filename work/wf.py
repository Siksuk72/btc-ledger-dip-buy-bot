import sys; sys.path.insert(0,".")
from engine import run
from strat3 import dipbuy
cands=[
 ("A dip12/1%/100/trail2", dict(mean_n=12,dip=0.01,buy_pct=100,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
 ("B dip48/1.5%/50/trail3", dict(mean_n=48,dip=0.015,buy_pct=50,sell_mode="trail",tp=None,stop=0.02,trail=0.03,long_n=96,long_guard=0.03)),
 ("C dip48/1.5%/100/trail2", dict(mean_n=48,dip=0.015,buy_pct=100,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
 ("D dip12/1%/100/trail3/tp3", dict(mean_n=12,dip=0.01,buy_pct=100,sell_mode="trail",tp=0.03,stop=0.02,trail=0.03,long_n=96,long_guard=0.03)),
 ("E dip12/1%/50/trail2", dict(mean_n=12,dip=0.01,buy_pct=50,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
 ("F dip24/1%/100/trail2", dict(mean_n=24,dip=0.01,buy_pct=100,sell_mode="trail",tp=None,stop=0.02,trail=0.02,long_n=96,long_guard=0.03)),
]
for name,kw in cands:
    line=name+" | "
    for (lo,hi) in [(0,288),(0,144),(144,288),(0,96),(96,192),(192,288)]:
        r=run(dipbuy(**kw),lo,hi)
        line+="[%d-%d] F=%.4f DD=%.2f%% sc=%.4f tr=%d  "%(lo,hi,r["F"],r["DD"]*100,r["score"],r["trades"])
    print(line)
