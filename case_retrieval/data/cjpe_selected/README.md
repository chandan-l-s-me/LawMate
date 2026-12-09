> **Superseded** by `../selected_additions/` (CJPE + AILA 2019, 662 judgments), which the service now loads. Kept for comparison.

# CJPE_SELECTED — 587 judgments chosen to fill the FIR corpus's gaps

`CJPE_SELECTED.csv` adds 587 criminal judgments to the case corpus. They were picked
from the 527,208-row CJPE dump (`CJPE_ext_SCI_HCs_Tribunals_daily_orders_multi.csv`,
6.3 GB) by what the 2,160 FIRs actually charge, not taken in bulk. The current ILPCSR
corpus is unchanged. This file is meant to be added to it, so the existing benchmarks and
lawyer evaluations stay valid.

| File | Contents |
|---|---|
| `CJPE_SELECTED.csv` | `title`, `text`, `acts_sections`: the same columns as `raw/ILPCSR_COMBINED.csv`, so `01_data_pipeline.ipynb` reads it unchanged |
| `CJPE_SELECTED_meta.csv` | provenance per row: CJPE filename, court, year, outcome, document type, the sections it was chosen for, quality scores |
| `coverage.json` | per FIR section: how many judgments were needed and how many were found |
| `build/` | the scripts that produced it |

## How the 587 were chosen

```
527,208  all rows, every one read
404,318  minus tribunals (income tax, consumer, customs, CIC, ...)
366,644  minus exact and near-exact duplicate texts (the dump scrapes some courts twice)
 89,156  cites at least one section of a criminal Act, bound to the Act by name
 64,768  criminal vocabulary; 2,000-100,000 chars; English
 20,800  missing-word rate <= 12/1k and charges a section the FIRs need
     587  final greedy selection, after removing near-duplicates of the current corpus
```

- **Sections are read from the text, not from a label.** CJPE has no section column. A
  section counts only when the citation names its Act ("Sections 279, 337 IPC",
  "u/s 20(b)(ii)(C) NDPS Act" -> NDPS 20). Case numbers, fine amounts and bare
  "Section 32(3) of the Act" are ignored. The `_multi_ipc.csv` subset's `ipc_sections`
  column was **not** used: it counts case numbers and CrPC sections as IPC.
- **Demand comes from the FIRs.** Each FIR-charged section gets a target of about
  6·√(FIRs charging it), capped at 140. Judgments the current corpus already has count
  against the target. BNS charges are translated to IPC.
- **Greedy pick.** Each step takes the judgment that fills the most unmet need, weighted by
  quality: few missing words, a facts narrative, Karnataka origin, 1990 or later, and
  court variety. 157 of the 587 are Karnataka cases (Karnataka HC 94, Bengaluru District
  Court 53, and others set in Karnataka).
- **Excise is Karnataka-only.** Each state numbers its Excise Act independently, so
  179 non-Karnataka excise judgments were kept out of the Karnataka excise sections.
- **Near-duplicates are removed.** Any judgment sharing 30% or more of its 8-word phrases
  with one already in the corpus, or with a better-ranked pick, was dropped. That removes
  true duplicates and also collapses template orders (for example, Punjab & Haryana
  compromise-quashing orders) to one representative each.

## Known limitations of the text

- **CJPE deleted words from every document.** For example: "send money for the in the
  house", where "household expenses" is missing. The rate is measured per document as
  `missing_word_traces_per_1k`: clean text scores about 0, the selection's median is 5.0,
  and the pool's median is 7.8. Words are not reconstructed.
- Cleaning is layout-only: page headers and "Uploaded on / Downloaded on" stamps are
  removed, and glued sentences ("court.The") are split.
- 89 titles carry a case number. The rest are labelled by proceeding and court, for
  example "Criminal appeal · Karnataka High Court, 2014".

## What CJPE cannot supply

The dump ends in 2019, so it has no Epidemic Diseases Act or Disaster Management Act
prosecutions (Covid era), almost no IT Act 66C/66D online fraud (4 and 5 found), no
Karnataka Police Act s.87 gaming cases, and very few Karnataka Excise cases. These FIRs
still retrieve on their facts, but their section channel has little to match.

## Using it

`01_data_pipeline.ipynb` reads `title`, `text`, `acts_sections`. Before ingesting, add
these to its `ACT_ALIASES`, or their sections parse with no Act attached:
`"Karnataka Excise Act": ["karnataka excise act"]`,
`"Karnataka Police Act": ["karnataka police act"]`,
`"SC/ST Act": ["prevention of atrocities"]`,
`"NI Act": ["negotiable instruments act"]`,
`"Explosives Act": ["explosives act", "explosive substances act"]`.
