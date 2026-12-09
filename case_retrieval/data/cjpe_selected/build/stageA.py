import json, pandas as pd, sys
from collections import Counter
sys.path.insert(0,"."); from selector import targets, select
df=pd.read_pickle("pool1.pkl").reset_index(drop=True)
df=df[df.gap_per_1k<=12].reset_index(drop=True)          # beyond this, ~1 in 80 words is missing
dem=Counter({tuple(k.split("|")):v for k,v in json.load(open("demand_resolved.json")).items()})
dem[("SC/ST Act","3")]+=dem.pop(("OTHER:SC AND THE ST (PREVENTION OF ATTROCITIES) ACT, 1989","3"),0)
cur=Counter({tuple(k.split("|")):v for k,v in json.load(open("demand.json"))["supply_current"].items()})
need1=targets(dem,cur,1.0); print("sections needing judgments:",len(need1),"total slots:",sum(need1.values()))
picked,rem=select(df,need1)
print("final-size estimate (1x):",len(picked),"| unmet slots:",sum(v for v in rem.values() if v>0))
needA=targets(dem,cur,2.5); pickedA,_=select(df,needA)
print("oversampled pool (2.5x):",len(pickedA))
pool=df.iloc[[i for i,_,_ in pickedA]].copy(); pool.to_pickle("poolA.pkl")
json.dump({f"{a}|{s}":n for (a,s),n in need1.items()},open("need1.json","w"))
short=sorted([(k,need1[k],need1[k]-v) for k,v in rem.items() if v>0],key=lambda x:-x[1])
print("\nsections that cannot be filled (need, got):"); [print(f"  {k[0]} {k[1]}: need {n}, got {g}") for k,n,g in short[:25]]
