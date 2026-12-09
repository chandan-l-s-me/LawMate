import pandas as pd, numpy as np, sys
from collections import Counter
sys.path.insert(0,"."); from common import *
df=pd.read_pickle("features.pkl"); n0=len(df)
def step(name,mask):
    global df; before=len(df); df=df[mask]; print(f"{name:55} {before:7} -> {len(df):7}")
print(f"{'all rows':55} {n0:7}")
step("drop tribunals (tax, consumer, customs, CIC, ...)", ~df.court.isin(TRIBUNALS))
df["pref"]=df.court.map(lambda c: COURT_PREF.index(c) if c in COURT_PREF else 99)
df=df.sort_values(["pref","row"])
step("drop exact duplicate texts", ~df.full_hash.duplicated())
step("drop near-duplicates (same opening 3,000 chars)", ~df.head_hash.duplicated())
df["crim_cites"]=df.cites.map(lambda c: {(a,s):n for a,secs in c.items() if a in CRIMINAL_ACTS for s,n in secs.items()})
step("cites >=1 section of a criminal Act (Act-bound)", df.crim_cites.map(len)>0)
step("criminal vocabulary (>=8 terms: accused, FIR, ...)", df.n_crim_terms>=8)
step("length 2,000-100,000 chars", df.chars.between(2000,100000))
step("English text (>=97% ASCII)", df.ascii_ratio>=0.97)
print("\ngap/1k percentiles in remaining pool:",np.percentile(df.gap_per_1k,[10,25,50,75,90]).round(2))
for q in (4,6,8,10): print(f"  gap <= {q}: {(df.gap_per_1k<=q).sum()}")
df.to_pickle("pool0.pkl")
