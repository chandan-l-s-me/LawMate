import sys, json, re, pandas as pd
from collections import Counter
sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/integrated/backend")
from pipeline import BNS_TO_IPC, normalise_section
R=str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/"
f=pd.read_csv(R+"fir_retrieval/fir_retrieval/raw/Fir_dataset_complete.csv")
def canon(a):
    a=a.upper()
    for k,v in [("PENAL CODE","IPC"),("NYAYA","BNS"),("NAGARIK","BNSS"),("CRIMINAL PROCEDURE","CrPC"),("MOTOR VEHICLES","Motor Vehicles Act"),
                ("NARCOTIC","NDPS Act"),("EXCISE","Excise Act"),("KARNATAKA POLICE","Karnataka Police Act"),("INFORMATION TECHNOLOGY","IT Act"),
                ("DOWRY","Dowry Prohibition Act"),("SC & ST","SC/ST Act"),("SC/ST","SC/ST Act"),("ATROCITIES","SC/ST Act"),("ARMS ACT","Arms Act"),
                ("EPIDEMIC","Epidemic Diseases Act"),("DISASTER","Disaster Management Act"),("MINES AND MINERALS","MMDR Act"),("MMDR","MMDR Act"),
                ("PROTECTION OF CHILDREN","POCSO Act"),("POCSO","POCSO Act"),("GAMBLING","Gambling Act"),("FOREST","Forest Act"),("WILD","Wildlife Act"),
                ("SLAUGHTER","Cattle Act"),("CATTLE","Cattle Act"),("IMMORAL","Immoral Traffic Act"),("JUVENILE","Juvenile Justice Act"),
                ("EXPLOSIVE","Explosive Substances Act"),("ESSENTIAL COMMODITIES","Essential Commodities Act"),("NEGOTIABLE","NI Act")]:
        if k in a: return v
    return "OTHER:"+a
demand=Counter(); act_demand=Counter(); other=Counter(); unmapped_bns=Counter()
for blob in f.acts_and_sections.fillna(""):
    seen=set(); acts=set()
    for a,secs in re.findall(r"([^\[\]{}:]+?)\s*:\s*\{([^}]*)\}",blob):
        a=canon(a.strip().lstrip(", ")); acts.add(a)
        for x in secs.split(","):
            s=normalise_section(x)
            if not s or s=="00MP": continue
            if a=="IPC": seen.add(("IPC",s))
            elif a=="BNS":
                if s in BNS_TO_IPC: seen |= {("IPC",t) for t in BNS_TO_IPC[s]}
                else: unmapped_bns[s]+=1
            elif a in ("CrPC","BNSS"): pass
            else: seen.add((a,s))
    demand.update(seen); act_demand.update(acts)
    for a in acts:
        if a.startswith("OTHER"): other[a]+=1
c=pd.read_json(R+"integrated/artifacts/case_meta.json")
supply=Counter()
for secs,acts in zip(c.sections,c.acts):
    # current corpus: sections are bare numbers; attribute to IPC if IPC is among its acts
    if "IPC" in acts: supply.update(("IPC",s.upper()) for s in set(secs))
out={"demand":{f"{a}|{s}":n for (a,s),n in demand.items()},"supply_current":{f"{a}|{s}":n for (a,s),n in supply.items()},
     "act_demand":dict(act_demand)}
json.dump(out,open("demand.json","w"),indent=1)
print("distinct (act,section) demanded:",len(demand),"| FIRs total",len(f))
print("acts by FIR count:",act_demand.most_common(25))
print("unmapped BNS (no IPC equivalent in table):",unmapped_bns.most_common(15))
print("unrecognised acts:",other.most_common(10))
print("\ntop demand vs current supply:")
for (a,s),n in demand.most_common(45): print(f"  {a:22} {s:6} FIRs {n:4}  current judgments {supply.get((a,s),0)}")
