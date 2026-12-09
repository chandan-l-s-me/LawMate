# Selected additions: 2,088 criminal judgments added to the case corpus

`ADDITIONS.csv` adds **2,088 criminal judgments** to the case corpus. They come in two parts,
told apart by the `selection` column of `ADDITIONS_meta.csv`:

| `selection` | Rows | What |
|---|---|---|
| `gap-fill` | 660 (632 CJPE + 28 AILA) | chosen by what the 2,160 FIRs actually charge, to fill the sections the corpus lacked |
| `AILA (all criminal)` | 1,428 | every other AILA 2019 criminal judgment not already in the corpus: clean full text, mostly serious violent crime |

The ILPCSR corpus is unchanged and these rows are added to it, so the existing benchmarks
and lawyer evaluations stay valid. This folder supersedes `../cjpe_selected/` (CJPE only,
587 rows), which is kept for comparison.

| File | Contents |
|---|---|
| `ADDITIONS.csv` | `title`, `text`, `acts_sections`: the same columns as `raw/ILPCSR_COMBINED.csv` |
| `ADDITIONS_meta.csv` | per row: `source` (CJPE / AILA), `selection`, source id, court, year, outcome, document type, sections it was chosen for, quality scores |
| `coverage.json` | per FIR section: judgments needed vs found |
| `build/` | the scripts that produced it |

The service loads these rows through `integrated/build_case_corpus.py`, which gives them the
ids `cjpe_<filename>` and `aila_<C-number>`.

## Sources

| | CJPE | AILA 2019 |
|---|---|---|
| What | 527,208 rows: Supreme Court, High Courts, tribunals, district courts | 2,914 Supreme Court judgments |
| Text | words deleted throughout (median 5 traces per 1k words in the selection) | clean and complete, with party-name titles |
| Criminal and usable | 20,800 candidates | 1,622 candidates (130 already in ILPCSR) |
| Offence mix | broad, including Karnataka HC and Bengaluru district courts | mostly murder appeals (IPC 302 in 1,042 docs) |
| Added | 632 | 1,456 (947 mainly murder, 509 other offences) |

AILA is cleaner, and it wins whenever it covers the same need as a CJPE judgment. But it has
almost nothing on what the FIRs mostly charge: 1 judgment each for rash driving
(279/337/338) and house-breaking (454/457). So only 28 AILA judgments fill gaps. The other
1,428 are added on their own merits: the FIR sample rarely charges murder (302),
attempt (307), dowry death (304B), sexual offences (376) or large-scale cheating and
forgery, but a deployed system will meet them, and AILA covers them with clean text.

**Murder is 947 of the 4,210 judgments (about 22%).** Section weighting keeps a petty-offence
FIR from drifting to murder judgments, since they share no sections, but it is worth watching
in evaluation. Any synthetic murder FIRs written to test this should not be added to the FIR
search index (stage 2 would take their sections as votes for real FIRs), and should not be
written from these same judgments (each would retrieve its own source, inflating scores).

## How they were chosen

1. **Every row was read.** Tribunals and duplicate texts were dropped, keeping criminal
   judgments whose citations name the Act ("Sections 279, 337 IPC",
   "u/s 20(b)(ii)(C) NDPS Act" -> NDPS 20). Case numbers, fines and unnamed "of the Act"
   references are ignored. Numbers beyond an Act's last section are dropped as
   misattributed. The `_multi_ipc.csv` `ipc_sections` labels were not used: they count case
   numbers and CrPC sections as IPC.
2. **Demand comes from the FIRs.** Each charged section gets a target of about
   6 × √(FIRs charging it), capped at 140. The current corpus's judgments count toward it.
   BNS charges are translated to IPC.
3. **State-law offences are pooled by offence type.** States number their Excise and
   Gambling Acts independently, so section numbers never cross states. An illicit-liquor
   or gaming judgment from any state is still a valid factual neighbour, so these fill
   pooled targets: excise 58 (94 FIRs), gaming 79 (175 FIRs). Each keeps its true Act
   name: "State Excise Act (not Karnataka)", "Gambling Act". The service matches on IPC
   sections only, so this cannot create false section matches.
4. **Greedy pick by quality.** Each step takes the judgment that fills the most unmet need,
   weighted by text cleanliness (full weight only at ≤1.5 traces/1k, the band intact text
   occupies), a facts narrative, Karnataka origin (×1.25), 1990 or later, and court variety.
5. **Near-duplicates are removed.** Any judgment sharing 30% or more of its 8-word phrases
   with one already in the corpus, or with a better-ranked pick, was dropped, including
   template orders collapsed to one representative each. Where AILA and CJPE hold the
   same Supreme Court judgment, the clean AILA copy is kept.

## Coverage of the main FIR offences (gap-fill rows)

| Section | FIRs | Before | Added | After |
|---|---|---|---|---|
| IPC 279 rash driving | 507 | 93 | 66 | 159 |
| IPC 337 hurt by rash act | 353 | 54 | 60 | 114 |
| IPC 504 intentional insult | 349 | 53 | 59 | 112 |
| IPC 324 hurt by weapon | 201 | 79 | 33 | 112 |
| IPC 379 theft | 179 | 49 | 33 | 82 |
| IPC 338 grievous hurt by rash act | 150 | 45 | 29 | 74 |
| IPC 341 wrongful restraint | 100 | 49 | 29 | 78 |
| IPC 380 theft in dwelling | 85 | 26 | 36 | 62 |
| MV Act 187 | 83 | 0 | 40 | 40 |
| IPC 143 unlawful assembly | 71 | 11 | 40 | 51 |
| IPC 457 house-breaking by night | 45 | 12 | 28 | 40 |
| IPC 454 house-breaking | 30 | 7 | 26 | 33 |
| SC/ST Act 3 | 31 | 0 | 42 | 42 |
| Dowry Prohibition Act 4 | 19 | 0 | 30 | 30 |
| IT Act 66D | 127 | 0 | 5 | 5 |
| IT Act 66C | 79 | 0 | 3 | 3 |
| Excise (any state) | 94 | 0 | 58 | 58 |
| Gaming (any state) | 175 | 0 | 32 | 32 (all that exist) |

## What neither source can supply

CJPE ends in 2019 and AILA in 2018. So there are no Epidemic Diseases Act or Disaster
Management Act prosecutions (Covid era), almost no IT Act 66C/66D online fraud, and only 32
gaming judgments for 175 gaming FIRs. These FIRs still retrieve on their facts.

## Cleaning

Layout only. Page headers and "Uploaded on / Downloaded on" stamps are removed, glued
sentences ("court.The") are split, and AILA paragraph numbering is kept. CJPE text arrives as
one block per judgment, so its paragraphs are rebuilt at sentence boundaries: at the
source's surviving paragraph numbers, at cue sentences, or at ~650 characters. No word is
changed. CJPE's deleted words are not reconstructed. 89 CJPE titles carry a case number; the rest are labelled by
proceeding, e.g. "Criminal appeal · Karnataka High Court, 2014".
