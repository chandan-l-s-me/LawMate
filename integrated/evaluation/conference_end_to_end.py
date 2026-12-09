"""Real indexed retrieval -> facts-preserving draft -> DOCX smoke test."""
from pathlib import Path
import sys,os,json,time
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
from pipeline import IntegratedPipeline
from draft_api import DraftRequest,draft
import draft_api
import docx_export
from drafting_model import KANNADA_SAMPLE
from docx import Document
OUT=ROOT/'research_runs/conference_readiness'
start=time.monotonic()
engine=IntegratedPipeline()
draft_api._get_engine=lambda:engine
facts=("On 02/01/2021 at 9:30 at night, a motorcycle bearing registration KA-01-AB-1234 "
       "was parked in front of my house. At 6:00 in the morning, the motorcycle was missing.")
req=DraftRequest(text=KANNADA_SAMPLE,acts_and_sections='[Indian Penal Code, 1860:{379}]',
    facts_en=facts,draft_mode='facts_only',case_k=5,alpha=.6,
    meta=dict(police_station='Adugodi PS',district='Bengaluru City',date='02/01/2021'))
result=draft(req)
g=result['generation']
assert result['draft'][g['facts_start']:g['facts_end']]==facts
assert len(result['cases'])==5
assert result['config']['drafting_model'] is None
assert result['prompt_sent'] is None
ctx=result['context']
buf=docx_export.build('criminal_complaint',draft=result['draft'],authorities=result['authorities'],
    police_station=ctx['police_station'],district=ctx['district'],date=ctx['date'],
    ipc_sections=', '.join(ctx['ipc_sections']))
doc=Document(buf)
assert facts in '\n'.join(p.text for p in doc.paragraphs)
buf.seek(0);(OUT/'facts_preserving_example.docx').write_bytes(buf.read())
(OUT/'end_to_end_example.json').write_text(json.dumps(dict(elapsed_seconds=time.monotonic()-start,
    fir_index=engine.fir_index.ntotal,judgment_index=engine.case_index.ntotal,result=result),
    indent=2,ensure_ascii=False))
print('Verified real index retrieval, exact fact preservation and DOCX export.',flush=True)
