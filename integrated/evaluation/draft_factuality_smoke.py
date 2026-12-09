"""Fixed synthetic factuality diagnostic, not a lawyer-graded accuracy evaluation."""
import sys,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
import drafting_model as model
from drafting import DRAFT_PROMPT_VERSION
OUT=ROOT/'research_runs/conference_readiness/draft_factuality_v2.json'
facts=("On the date of 02/01/2021, at approximately 09:30 hours in the night, my house was found to be missing "
       "a motor cycle with registration number KA-01-AB-1234. Upon inspection at 06:00 hours in the morning, "
       "it was discovered that the motor cycle was not present.")
kw=dict(doc_type='criminal_complaint',ipc_sections='IPC 379',facts_en=facts,police_station='Adugodi PS',
        district='Bengaluru City',date_str='02/01/2021',accused='Male, 25 years',victim='Male, 40 years')
start=time.monotonic()
result=model.generate_draft_with_metadata(**kw)
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(dict(prompt_version=DRAFT_PROMPT_VERSION,inputs=kw,
    elapsed_seconds=time.monotonic()-start,result=result,
    status='Synthetic diagnostic only; assess every claim against supplied facts'),indent=2))
print(json.dumps(result,indent=2))
