import sys; sys.path.insert(0,".")
from engine import run, P, O, ASSETS
from grid2 import bot
log=[]
def wrap(dec):
    def d(asset,s,E,held,pend,closes):
        act=dec(asset,s,E,held,pend,closes)
        if act is not None: log.append((s,asset,act,round(E,4),round(held,4)))
        return act
    return d
r=run(wrap(bot()))
print("FLOAT bot: F=%.4f DD=%.2f%% score=%.4f trades=%d"%(r["F"],r["DD"]*100,r["score"],r["trades"]))
for x in log: print("  step %d %s %s E=%.4f held=%.4f"%x)
