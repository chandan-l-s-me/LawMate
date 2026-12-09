# LawMate — FIR → similar FIRs → weighted sections → judgments

LawMate joins the two retrieval modules and the drafting model into one service. An
FIR goes in; ranked judgments and a court draft come out, with every intermediate
stage exposed rather than hidden.

```
FIR PDF  (or pasted text)
   │
   ├─ 0. INGEST       Act & Section, parties, station, dates from the text layer
   │                  Kannada narrative by OCR  (see "The Kannada problem")
   ├─ 1. EXTRACT      statutory sections, Acts, facts, dates, crime numbers
   ├─ 2. RETRIEVE     K most similar FIRs          (1,725-FIR corpus)
   ├─ 3. WEIGHT       each section by recurrence across those K
   └─ 4. RETRIEVE     judgments from weighted sections + the FIR's facts
                                                    (4,210-judgment corpus)
```

## Feeding it an FIR PDF

Drop a Karnataka State Police FIR PDF into the UI, or:

```bash
curl -X POST localhost:8000/api/upload_pipeline \
  -F "file=@YEARWISE-FIR/FIRS-2021/1770819636ac373351d98c65fa.pdf" \
  -F "fir_k=5" -F "case_k=10" -F "alpha=0.5"
```

`POST /api/upload` parses without retrieving, so the UI can show what was read and
let you correct it before committing. Extraction takes ~2.5 s, almost all of it OCR.

### The Kannada problem

These PDFs cannot be read by ordinary text extraction. They embed a legacy Kannada
font whose ToUnicode map is broken, so the text layer comes back with **every vowel
sign stripped**:

| | Text layer | After OCR | Training corpus |
|---|---|---|---|
| Vowel-sign (matra) ratio | **0.002** | **0.360** | 0.371 |

`ಫಿರ್ಯಾದುದಾರರಾದ ಪೌಲ್` extracts as `ಪರರರದದದರರರರದ ಪಪಲ` — the right script, none of the
meaning. Embedding that produces noise that matches nothing in the index.

So ingestion splits by script:

- **Latin-script fields** — Act & Section, district, PS, crime number, dates, and the
  accused/victim tables — come from the text layer via the project's existing
  `YEARWISE-FIR/extract_acts_sections.py`. That is the same code that produced the
  corpus's `acts_and_sections` column, so a PDF upload and a corpus row are
  interchangeable.
- **The Kannada narrative** (§10) is rendered at 300 DPI and OCR'd with Tesseract
  `-l kan`, which recovers it at parity with the training corpus.

OCR'ing a page that also carries English headings returns Kannada *digits* and stray
glyphs where the headings were. Three filters remove that without needing the headings
to survive: script ratio, a minimum vowel-sign ratio (noise has almost none, prose sits
near 0.37), and a minimum line length (narrative lines run 80–120 characters; misread
stamps and signatures are short).

**Requires** the `pdftoppm` (poppler) and `tesseract` binaries, with Kannada
traineddata, plus `pypdf` and `python-multipart` in the venv.

## Running it

For a fresh clone, follow the [installation guide](../README.md#install-and-run).
It covers model downloads, system packages and the Python/frontend environments.
After setup:

```bash
# From the repository root:
sh integrated/demo/start_demo.sh
# Or, without the drafting model:
sh integrated/demo/start_demo.sh --retrieval-only
```

The UI opens with five real FIRs from the corpus loaded as one-click samples, so the
pipeline can be exercised without sourcing an FIR first.

### Endpoints

| Route | Purpose |
|---|---|
| `GET /api/health` | readiness, device, corpus sizes |
| `GET /api/sample?n=5` | real FIRs from the corpus, for the UI |
| `POST /api/extract` | stage 1 only — sections, Acts, facts, metadata |
| `POST /api/pipeline` | all four stages |
| `GET /api/judgment/{doc_id}` | one judgment in full, cleaned for reading |
| `POST /api/report` | the case as a PDF — see below |

### The case report

The **Download full report** button in the case header saves the whole case as one
PDF: a cover with the case at a glance, a linked contents page, the input FIR with its
full Kannada narrative, every similar FIR in rank order with its full narrative, the
section weights, and each retrieved judgment in full, one per page. The browser sends
`/api/report` what it is showing (the pipeline result plus the uploaded document or
sample), and the backend adds the full texts and typesets the PDF with fpdf2
(`backend/report_pdf.py`) in about five seconds for 5 FIRs and 10 judgments.

It needs `fpdf2` and `uharfbuzz`. HarfBuzz does the text shaping Kannada depends on:
without it, conjuncts and vowel signs come apart. The fonts are bundled in
`backend/assets/fonts` (SIL Open Font License, see `OFL.txt` there).

```bash
curl -X POST localhost:8000/api/pipeline -H 'Content-Type: application/json' -d '{
  "text": "<FIR body>",
  "acts_and_sections": "[Indian Penal Code, 1860:{379,427}]",
  "fir_k": 5, "case_k": 10, "alpha": 0.5
}'
```

`alpha` splits the judgment ranking between the semantic channel and the weighted
sections: `alpha * semantic + (1 - alpha) * section_coverage`. It is exposed as a
slider in the UI because the right value is an open question — see below.

## Setup

The corpus and indexes below are already committed. These steps are only needed
when rebuilding artifacts after changing the underlying data:

1. `build_case_corpus.py` writes `artifacts/case_corpus.pkl`, the judgment corpus the
   service searches: the case module's 2,122 searchable ILPCSR judgments plus 2,088 added
   (632 CJPE + 28 AILA chosen to fill the FIR corpus's gaps, and the other 1,428 AILA 2019 criminal judgments; see
   `../case_retrieval/data/selected_additions/README.md`). The added rows are processed
   with the case module's own notebook utilities. Its `train.pkl` and BGE index are not
   modified, so the case module's benchmark stays valid.
2. `build_bridge_index.py` writes `artifacts/case_me5.index`, the cross-lingual judgment
   index over those 4,210 judgments (~13 minutes on an M-series Mac).

The FIR corpus already has its index from its own module. The ILPCSR-only artifacts
are kept in `artifacts/backup_ilpcsr_only_2026-10-15/`.

## Three things worth understanding

### The corpora are in different languages, so the bridge is a second index

FIRs are Kannada; judgments are English. The case module's own index uses BGE, which is
English-only and cannot be queried in Kannada. `build_bridge_index.py` re-embeds the
same judgment corpus with `multilingual-e5-large` — the model the FIR module already
uses — putting both corpora in one cross-lingual space.

Measured: Kannada FIR → English judgment retrieval scores **5.98× over random** on
statutory overlap, against 4.08× for BGE monolingual on the same corpus. The BGE index
is untouched, so the case module's own benchmark stays valid.

### Section weighting is the primary inference path, not a refinement

Only ~28% of FIRs carry a parseable section marker (`ಕಲಂ`) in the body text. Where the
structured `acts_and_sections` field is absent, the retrieved FIRs' sections *are* the
section signal. Stage 1 reports which happened, as `section_source`:

| Value | Meaning |
|---|---|
| `declared` | from the FIR's own structured statutory field |
| `text` | parsed from the FIR body — accurate, but only ~28% carry a marker |
| `inferred` | not stated; sections come entirely from the retrieved neighbours |

Sections stated in the FIR itself are pinned at weight 1.0 — direct evidence about this
incident outranks an inference from its neighbourhood.

### Two statutory schemes, and they do not share numbering

23% of the FIR corpus is charged under the **Bharatiya Nyaya Sanhita 2023**, which
replaced the IPC. The judgment corpus is entirely pre-BNS. BNS 125 is not IPC 125, so
matching on the bare number manufactures false hits. `BNS_TO_IPC` in `pipeline.py`
translates the common offences; unmapped BNS sections are excluded from section matching
but still retrieve on the facts. The UI shows every substitution rather than applying it
silently.

> **The BNS→IPC table needs review by someone legally qualified before any published
> result depends on it.** It covers the offences common in this corpus, not the statute.

The table originally left out several BNS sections that are frequent in the FIRs: 125(a)/(b),
109, 189, 190, 191, 305, 319 and others. Those FIRs got no section matching at all. With
them added, 178 of the 490 BNS FIRs gain sections, and the number with none matchable
falls from 41 to 23. One existing entry should be checked: `"331": ["448"]`. House-trespass
appears to be BNS 329(4), and BNS 331 house-breaking (IPC 453–460).

## Two parsing bugs this integration had to fix

Both were silent false-match generators found while testing:

1. **Numeric sub-sections.** `304(A)` → `304A` is right (letter sub-sections are part of
   the section's identity), but the same rule turned `318(4)` into `3184` and — worse —
   `32(3)` into `323`, silently matching IPC 323, voluntarily causing hurt. 720 mentions
   in the FIR corpus were affected. Numeric sub-sections are now dropped, letter
   sub-sections still merged.
2. **`00MP`**, a junk token from the upstream FIR parser, appeared 109 times and is now
   blocklisted.

## Open question: what should alpha be?

The case module tuned α = 0.1 (90% statutory) against its automated silver metric. The
blind assessor evaluation later showed that metric **understated semantic retrieval by
0.317 nDCG** — see `../case_retrieval/BENCHMARK_RESULTS.md`. That α is very likely wrong,
so this service defaults to **0.5** and exposes the slider rather than shipping a weight
fitted to a metric known to be biased. Re-tuning against human grades is the outstanding
experiment.

## Layout

```
integrated/
├── build_case_corpus.py      one-off: judgment corpus (ILPCSR + selected CJPE/AILA)
├── build_bridge_index.py     one-off: cross-lingual judgment index
├── artifacts/                the index, matrix, metadata, config
├── backend/
│   ├── pipeline.py           extraction, retrieval, weighting, fusion
│   ├── judgment_text.py      cleans judgment text for excerpts and reading
│   ├── report_pdf.py         the downloadable case report
│   ├── assets/               report fonts and logo
│   └── app.py                FastAPI service
└── frontend/                 Vite + React
    └── src/App.jsx
```
