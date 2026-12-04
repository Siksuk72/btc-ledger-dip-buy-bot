"""Exact-integer replay of main.py on the dev dataset, mirroring the engine rules."""
import gzip, json, subprocess, sys
K="/home/hatch/workspace/makefun/new-bounty-watch/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-kit/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-kit/dataset/candles"
ASSETS=["ETH","SOL","RAY"]
SCALE=10**12
def load():
    d={}
    for a in ["ETH","SOL","RAY","BTC"]:
        rows=[]
        with gzip.open(f"{K}/{a}.ndjson.gz","rt") as f:
            for line in f: rows.append(json.loads(line))
        d[a]=rows
    return d
D=load()
BTC_O=[int(r["o"]) for r in D["BTC"]]; BTC_C=[int(r["c"]) for r in D["BTC"]]
def ratio(a,i,key):
    return (int(D[a][i][key])*SCALE)//BTC_O[i] if key=="o" else (int(D[a][i][key])*SCALE)//BTC_C[i]
# feed lines
lines=[]
for i in range(288):
    for a in ASSETS:
        lines.append({"asset":a,"t":int(D[a][i]["t"]),"open":str(ratio(a,i,"o")),"high":str(ratio(a,i,"h") if "h" in D[a][i] else ratio(a,i,"o")),"low":str(ratio(a,i,"l") if "l" in D[a][i] else ratio(a,i,"o")),"close":str(ratio(a,i,"c")),"volume":"0"})
proc=subprocess.Popen([sys.executable,"-P","-s","../main.py"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
bal=10**12; pos={a:0 for a in ASSETS}; pend={}; latest={a:0 for a in ASSETS}
E_hist=[10**12]; trades=0; decisions=[]
step_opens={a:[ratio(a,i,"o") for i in range(288)] for a in ASSETS}
for s in range(288):
    # fills at this step's opens, in decision order
    for a in ASSETS:
        if a in pend:
            side,val=pend.pop(a)
            if side=="buy":
                q=(val*9970//10000)*SCALE//step_opens[a][s]
                if q>0: pos[a]+=q; bal-=val; trades+=1
            else:
                q=min(val,pos[a])
                if q>0: bal+=(q*step_opens[a][s]//SCALE)*9970//10000; pos[a]-=q; trades+=1
    for a in ASSETS:
        ln=lines[s*3+ASSETS.index(a)]
        latest[a]=int(ln["close"])
        proc.stdin.write(json.dumps(ln,separators=(",",":"))+"\n"); proc.stdin.flush()
        ans=json.loads(proc.stdout.readline())
        decisions.append((s,a,ans))
        if ans.get("action")=="buy":
            E=bal+sum(pos[x]*latest[x]//SCALE for x in ASSETS)
            spend=E*ans["pct"]//100
            reserved=sum(v[1] for v in pend.values() if v[0]=="buy")
            if spend>0 and spend<=bal-reserved: pend[a]=("buy",spend)
        elif ans.get("action")=="sell":
            E=bal+sum(pos[x]*latest[x]//SCALE for x in ASSETS)
            qty=(E*ans["pct"]//100)*SCALE//latest[a]
            if qty>0 and pos[a]>0: pend[a]=("sell",min(qty,pos[a]))
    E=bal+sum(pos[x]*latest[x]//SCALE for x in ASSETS)
    E_hist.append(E)
proc.stdin.close(); proc.wait(timeout=30)
F=bal+sum(pos[x]*latest[x]*9970//10000//SCALE for x in ASSETS)
E_hist.append(F)
peak=10**12; worst=0
for e in E_hist:
    peak=max(peak,e); worst=max(worst,(peak-e)/peak)
print("REPLAY main.py: F=%.6f DD=%.4f%% score=%.6f trades=%d"%(F/1e12,worst*100,F*(1-worst)/1e12,trades))
print("decisions: buys=%d sells=%d"%(sum(1 for _,_,d in decisions if d.get("action")=="buy"),sum(1 for _,_,d in decisions if d.get("action")=="sell")))
for s,a,d in decisions:
    if d.get("action")!="hold": print("  step %d %s %s"%(s,a,d))
