"""Pass 5: fetch texts of excise (any state) and gaming candidates for the pooled targets."""
import csv, pickle, sys
csv.field_size_limit(sys.maxsize)
S="/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad/"
want=pickle.load(open(S+"fetch5.pkl","rb")); p2=pickle.load(open(S+"pass2.pkl","rb")); n=0
with open("/Users/chandanls/Downloads/CJPE_ext_SCI_HCs_Tribunals_daily_orders_multi.csv",newline="",encoding="utf-8",errors="replace") as fh:
    r=csv.reader(fh); next(r)
    for fn,text,_ in r:
        if fn in want and fn not in p2["texts"]: p2["texts"][fn]=text; n+=1
pickle.dump(p2,open(S+"pass2.pkl","wb")); print("DONE fetched",n,"| texts",len(p2["texts"]),flush=True)
