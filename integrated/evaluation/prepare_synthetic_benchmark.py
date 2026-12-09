"""Scenario specs for a SEPARATE synthetic benchmark (never mixed with the real judgment corpus or
the lawyer-graded evaluation). Scenario counts follow offence-type frequency in the 1,725 corpus FIRs.
Each scenario will get one Kannada FIR, five matching case summaries (grades 3,3,2,2,2) and one
same-law/different-facts decoy (grade 1); relevance is fixed by construction."""
import sys, json, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_synthetic_training import ROOT, weights
OUT = ROOT / 'research_runs/synthetic_benchmark'
N, PER_BATCH = int(sys.argv[1]), 20
HINTS = {
 'Road accident / negligence': ['two-wheeler hits pedestrian', 'bus overturns, passengers injured', 'lorry hits bike, rider dies',
     'hit and run at night', 'car hits child crossing road', 'auto-rickshaw collision', 'tractor reversing kills labourer', 'drunk driving crash'],
 'Theft / burglary / robbery': ['house break-in, gold stolen', 'chain snatching on two-wheeler', 'bike theft from parking',
     'shop shutter broken, cash stolen', 'highway robbery with knife', 'temple hundi theft', 'mobile phone snatching', 'cattle theft'],
 'Hurt / assault': ['land boundary quarrel, beaten with stick', 'drunk neighbour assaults with stone', 'family property dispute, attack with sickle',
     'wrongful restraint and abuse on road', 'water dispute fight', 'assault over money owed', 'threat and abuse to woman neighbour', 'group attack at village fair'],
 'Cheating / breach of trust / forgery': ['fake job offer, money taken', 'site sale with forged documents', 'chit fund collapse',
     'online loan app fraud', 'agent misappropriates deposit', 'fake gold pledged at bank', 'cheating in vehicle sale', 'forged signature on cheque'],
 'Excise / liquor': ['illicit arrack seized from house', 'liquor sold without licence at shop', 'transport of liquor in car', 'illicit distillation in field'],
 'Narcotics (NDPS)': ['ganja seized from person at bus stand', 'ganja cultivation in farm', 'drug sale near college', 'transport of ganja in bags'],
 'Murder / attempt': ['husband kills wife over suspicion', 'murder over land dispute', 'attempt to murder with machete', 'murder after drinking quarrel'],
 'Cruelty / dowry': ['wife harassed for dowry', 'dowry death by burns', 'abetment of suicide by in-laws', 'cruelty and expulsion from home'],
 'Kidnapping': ['minor girl taken away', 'child kidnapped for ransom', 'woman abducted for marriage'],
 'Sexual offences': ['outraging modesty at bus stop', 'stalking and harassment', 'sexual assault on minor'],
 'Rioting': ['clash between two groups at festival'],
}
rng = random.Random(20261119)
counts = {t: max(1, round(w * N)) for t, w in weights.items()}
specs = []
for t, k in counts.items():
    h = HINTS[t]
    for i in range(k):
        specs.append(dict(type=t, hint=h[i % len(h)] + (f' (variant {i // len(h) + 1})' if i >= len(h) else '')))
rng.shuffle(specs)
for i, s in enumerate(specs): s['sid'] = f'X{i:04d}'
(OUT / 'specs.jsonl').write_text(''.join(json.dumps(s, ensure_ascii=False) + '\n' for s in specs))
for b in range(0, len(specs), PER_BATCH):
    (OUT / 'batches' / f'b{b // PER_BATCH:02d}.jsonl').write_text(''.join(json.dumps(s, ensure_ascii=False) + '\n' for s in specs[b:b + PER_BATCH]))
print(counts, 'scenarios', len(specs), 'batches', (len(specs) + PER_BATCH - 1) // PER_BATCH)
