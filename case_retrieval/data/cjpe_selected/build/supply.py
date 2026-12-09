import pandas as pd, sys, json, math
from collections import Counter, defaultdict
sys.path.insert(0,"."); from common import *
df=pd.read_pickle("pool0.pkl")
def primary(c):
    c={k:v for k,v in c.items() if k not in GENERIC}
    if not c: return set()
    top=max(c.values())
    return {k for k,v in c.items() if v>=2 or v==top}
df["primary"]=df.crim_cites.map(primary)
df["kar"]=(df.court.isin(["karnataka_HC","Bangalore_District_Court"])) | (df.n_karnataka>=3)
supply=Counter(); clean=Counter(); kar=Counter()
for p,g,k in zip(df.primary,df.gap_per_1k,df.kar):
    for key in p:
        supply[key]+=1
        if g<=6: clean[key]+=1
        if k: kar[key]+=1
demand=load_demand()
demand.update(bns_extra_demand(str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/fir_retrieval/fir_retrieval/raw/Fir_dataset_complete.csv"))
cur=Counter({tuple(k.split("|")):v for k,v in json.load(open("demand.json"))["supply_current"].items()})
res=Counter()
for k,n in demand.items(): res[resolve(k,supply)]+=n
print(f"{'act':22}{'sec':7}{'FIRs':>6}{'current':>8}{'CJPE cand':>10}{'gap<=6':>8}{'Karnataka':>10}")
for k,n in res.most_common(70):
    if k in GENERIC: continue
    print(f"{k[0]:22}{k[1]:7}{n:6}{cur.get(k,0):8}{supply.get(k,0):10}{clean.get(k,0):8}{kar.get(k,0):10}")
nocand=[(k,n) for k,n in res.items() if supply.get(k,0)==0 and k not in GENERIC]
print("\ndemanded with NO candidates:",sorted(nocand,key=lambda x:-x[1])[:30])
df.to_pickle("pool1.pkl"); json.dump({f"{a}|{s}":n for (a,s),n in res.items()},open("demand_resolved.json","w"))
