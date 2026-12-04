import sys; sys.path.insert(0,".")
import engine
from engine import run, ASSETS
from grid2 import bot
P0,O0=engine.P,engine.O
def ev(mk,label):
    rd=run(mk()); rh1=run(mk(),0,144); rh2=run(mk(),144,288)
    engine.P={a:list(reversed(P0[a])) for a in ASSETS}
    engine.O={a:list(reversed(O0[a])) for a in ASSETS}
    rr=run(mk()); engine.P,engine.O=P0,O0
    print("%-42s DEV=%.4f F=%.4f DD=%.2f%% tr=%d | H1=%.4f tr=%d | H2=%.4f tr=%d | REV=%.4f F=%.4f tr=%d"%(
        label,rd["score"],rd["F"],rd["DD"]*100,rd["trades"],rh1["score"],rh1["trades"],rh2["score"],rh2["trades"],
        rr["score"],rr["F"],rr["trades"]))
ev(lambda: bot(scout_on=False), "1 core-only dip2/pct50/trail5")
ev(lambda: bot(scout_on=False, core_dip=0.015), "2 core-only dip1.5/pct50/trail5")
ev(lambda: bot(scout_pct=25), "3 two-tier scout25 dip2/pct50")
ev(lambda: bot(scout_pct=25, core_dip=0.015), "4 two-tier scout25 core_dip1.5")
ev(lambda: bot(scout_pct=25, scout_trail=0.04), "5 two-tier scout25 trail4")
ev(lambda: bot(scout_pct=20), "6 two-tier scout20 dip2/pct50")
ev(lambda: bot(scout_pct=25, core_pct=60), "7 two-tier scout25 core_pct60")
