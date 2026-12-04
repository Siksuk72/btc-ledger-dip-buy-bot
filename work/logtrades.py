import sys; sys.path.insert(0,".")
import engine
from engine import ASSETS, P, O
from strat5 import bot

def run_log(decide, label):
    bal=1.0; pos={a:0.0 for a in ASSETS}; pend={}
    closes={a:[] for a in ASSETS}; E_hist=[1.0]; trades=0
    entries={}
    for s in range(288):
        for a in ASSETS:
            if a in pend:
                side,val=pend.pop(a)
                if side=="buy":
                    q=val*0.997/O[a][s]
                    if q>0: pos[a]+=q; bal-=val; trades+=1; entries[a]=(s,val/O[a][s],q)
                else:
                    q=min(val,pos[a])
                    if q>0:
                        bal+=q*O[a][s]*0.997; pos[a]-=q; trades+=1
                        if a in entries:
                            es,ep,eq=entries.pop(a)
                            print("  %s %s buy@%d px=%.5f sell@%d px=%.5f pnl=%.2f%%"%(label,a,es,ep,s,O[a][s],(O[a][s]/ep-1)*100))
        for a in ASSETS:
            closes[a].append(P[a][s])
            E=bal+sum(pos[x]*P[x][s] for x in ASSETS)
            act=decide(a,s,E,pos[a],pend.get(a),closes[a])
            if act is None: continue
            side,pct=act
            if side=="buy" and a not in pend:
                spend=E*pct/100
                if spend<=bal+1e-12: pend[a]=("buy",spend)
            elif side=="sell" and a not in pend:
                pend[a]=("sell",E*pct/100/P[a][s])
    print(label,"open positions at end:",{a:round(v,4) for a,v in pos.items() if v>0})

print("=== base A ===")
run_log(bot(), "A")
print("=== ret24/-2% ===")
run_log(bot(ret_n=24,ret_min=-0.02), "R")
