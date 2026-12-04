import gzip, json
K="/home/hatch/workspace/makefun/new-bounty-watch/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-kit/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-kit/dataset/candles"
ASSETS=["ETH","SOL","RAY"]
def load():
    d={}
    for a in ["ETH","SOL","RAY","BTC"]:
        rows=[]
        with gzip.open(f"{K}/{a}.ndjson.gz","rt") as f:
            for line in f: rows.append(json.loads(line))
        d[a]=rows
    BTCC=[int(r["c"]) for r in d["BTC"]]
    BTCO=[int(r["o"]) for r in d["BTC"]]
    P={a:[int(d[a][i]["c"])/BTCC[i] for i in range(288)] for a in ASSETS}
    O={a:[int(d[a][i]["o"])/BTCO[i] for i in range(288)] for a in ASSETS}
    return P,O
P,O=load()
FEE=0.997

def run(decide, lo=0, hi=288):
    bal=1.0; pos={a:0.0 for a in ASSETS}; pend={}
    E_hist=[1.0]; trades=0
    closes={a:[] for a in ASSETS}
    for s in range(lo,hi):
        for a in ASSETS:
            if a in pend:
                side,val=pend.pop(a)
                if side=="buy":
                    q=val*FEE/O[a][s]
                    if q>0: pos[a]+=q; bal-=val; trades+=1
                else:
                    q=min(val,pos[a])
                    if q>0: bal+=q*O[a][s]*FEE; pos[a]-=q; trades+=1
        for a in ASSETS:
            closes[a].append(P[a][s])
            E=bal+sum(pos[x]*P[x][s] for x in ASSETS)
            act=decide(a,s,E,pos[a],pend.get(a),closes[a])
            if act is None: continue
            side,pct=act
            if side=="buy" and a not in pend:
                spend=E*pct/100
                reserved=sum(v[1] for v in pend.values() if v[0]=="buy")
                if spend<=bal-reserved+1e-12: pend[a]=("buy",spend)
            elif side=="sell" and a not in pend:
                amt=E*pct/100/P[a][s]
                pend[a]=("sell",amt)
        E=bal+sum(pos[x]*P[x][s] for x in ASSETS)
        E_hist.append(E)
    F=bal+sum(pos[x]*P[x][hi-1]*FEE for x in ASSETS)
    E_hist.append(F)
    peak=1.0; worst=0.0
    for e in E_hist:
        peak=max(peak,e); worst=max(worst,(peak-e)/peak)
    return {"F":F,"DD":worst,"score":F*(1-worst),"trades":trades,"E":E_hist}
