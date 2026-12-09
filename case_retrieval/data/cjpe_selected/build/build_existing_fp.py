import sys, pandas as pd, numpy as np, pickle
sys.path.insert(0,"."); from shingles import fingerprints
R=str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/case_retrieval/data/"
raw=pd.read_csv(R+"raw/ILPCSR_COMBINED.csv"); print("ILPCSR raw rows",len(raw))
docs=[]
for name in ["train","val","test"]:
    d=pd.read_pickle(R+f"processed/{name}.pkl"); docs+= list(zip(d.doc_id, d.text))
print("processed docs",len(docs))
# raw texts are list-literals of paragraphs; include them too so nothing in ILPCSR is re-added
docs += [(f"raw_{i}", str(t)) for i,t in enumerate(raw.text)]
owner={}; sizes={}
for did,t in docs:
    fp=fingerprints(t); sizes[did]=len(fp)
    for h in fp: owner.setdefault(h,did)
print("fingerprints",len(owner))
pickle.dump({"owner":owner,"sizes":sizes},open("existing_fp.pkl","wb"))
