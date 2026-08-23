# FIR-to-Legal-Draft Pipeline

**An end-to-end system that turns FIRs (First Information Reports) into drafted legal documents**, using OCR + legal signal extraction, semantic case retrieval, and LLM-based contextual drafting.

> Capstone project — PES University, Dept. of Computer Science & Engineering

---

## Table of contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Pipeline stages](#pipeline-stages)
- [Tech stack](#tech-stack)
- [Repository structure](#repository-structure)
- [My contribution: FIR Similarity Retrieval Module](#my-contribution-fir-similarity-retrieval-module)
- [Evaluation methodology](#evaluation-methodology)
- [Results](#results)
- [Getting started](#getting-started)
- [Known issues fixed during development](#known-issues-fixed-during-development)
- [Roadmap](#roadmap)
- [Publication](#publication)
- [Team](#team)
- [License](#license)

---

## Overview

Police FIRs are filed as free-text complaints (in this project, Kannada-language text) and manually cross-referenced against IPC (Indian Penal Code) sections, prior similar cases, and legal precedent before a formal legal document can be drafted. This project automates that workflow end to end:

1. Digitize and normalize scanned/handwritten FIRs
2. Extract structured legal signals (IPC sections, crime type, key events)
3. Retrieve similar past FIRs using a hybrid semantic + legal-signal retrieval model
4. Retrieve and rerank relevant case files / precedent based on those signals
5. Generate a contextually-grounded draft legal document

The goal is to reduce manual drafting time while keeping a human (advocate) in the loop for review at the point where legal signals are extracted.

## Architecture

![Project architecture](docs/architecture.png)

The pipeline has four stages, each owned by a different team member/sub-team:

## Pipeline stages

### 1. Document Processing
- **OCR and Text Normalization** — digitizes FIR documents into clean text
- **Legal Signal Extraction** — extracts IPC sections, crime type, and key events from the normalized text
- **Advocate Review** — human-in-the-loop verification of extracted legal signals before they flow downstream


### 2. Embedding and Retrieval — *this repo section*
- **Semantic Embedding Generation** — embeds FIR text using a multilingual sentence embedding model
- **Similarity-Based FIR Retrieval** — hybrid retrieval combining IPC-section overlap with semantic similarity
- **Legal Signal Aggregation** — aggregates retrieved FIRs' legal signals for downstream use


### 3. Case File Processing
- **Case File Dataset** — corpus of case files / precedent documents
- **Case File Retrieval** — retrieves candidate case files relevant to the aggregated legal signals
- **Reranking and Relevance Scoring** — reranks retrieved case files by relevance



### 4. Legal Drafting Module
- **Drafting Input Interface** — takes case-guided context (from stage 3) and independent factual input (the new FIR)
- **Contextual Draft Generation** — generates the drafted legal document grounded in retrieved case files and the new FIR's facts



## Tech stack

| Layer | Tools |
|---|---|
| Embeddings | `intfloat/multilingual-e5-large` (sentence-transformers) |
| Vector search | FAISS (`IndexFlatIP`) |
| Data handling | pandas, numpy, scikit-learn |
| Evaluation / viz | matplotlib, seaborn |
| Runtime | Google Colab (GPU), Google Drive for artifact storage |
| Language | Python 3 |

*(Add the stack used by Document Processing, Case File Processing, and Legal Drafting once those sub-teams fill in their sections.)*

## Repository structure

```
CAPSTONE/
├── docs/
│   ├── architecture.png
│   └── benchmark_results.png
├── 1_document_processing/        # OCR, legal signal extraction, advocate review
│   └── README.md
├── 2_embedding_retrieval/        # FIR similarity retrieval — this module
│   ├── FIR_Retrieval_Final.ipynb
│   ├── outputs/
│   │   ├── benchmark_v4_decoupled_MAIN.csv
│   │   ├── benchmark_v4_diagnostic_circular.csv
│   │   ├── benchmark_v4_unlabeled.csv
│   │   ├── grid_search_v4.csv
│   │   └── per_section_v4.csv
│   └── README.md
├── 3_case_file_processing/       # case file retrieval + reranking
│   └── README.md
├── 4_legal_drafting/             # contextual draft generation
│   └── README.md
├── data/                         # not committed — see Data section below
├── paper/                        # research paper drafts
└── README.md                     # this file
```

## FIR Similarity Retrieval Module

Given a new FIR's text (and optionally its known IPC sections), retrieve the most similar past FIRs from the indexed corpus.

**Scoring function:**

```
hybrid_score = X · section_jaccard_similarity + Y · semantic_cosine_similarity
```

- **Section similarity** — Jaccard overlap between the query's IPC sections and a candidate's IPC sections.
- **Semantic similarity** — cosine similarity between mE5 embeddings of the FIR text, **min-max normalized per query** before blending (see [Known issues](#known-issues-fixed-during-development) — this normalization is a correctness fix, not an optional tweak).
- **Retrieval flow:** FAISS returns a candidate pool of the top-`k_semantic` semantically similar FIRs → each candidate's hybrid score is computed → the pool is re-ranked and truncated to the top-`k` results returned to the caller.

**Dataset:** FIR text (Kannada language) + IPC sections extracted from `acts_and_sections`, stratified 80/20 train/test split by the top-10 most frequent IPC sections (rare sections forced into train to keep every test stratum non-empty). ~2,193 FIRs total (1,756 train / 437 test) in the reference run below.

## Evaluation methodology

Three experiments are run on the held-out test set, comparing four systems — **Random** (no signal baseline), **Section-only** (`X=1, Y=0`), **Semantic-only** (`X=0, Y=1`), and **Hybrid** (`X=0.4, Y=0.6`):

| Experiment | What it tests |
|---|---|
| **Exp 0 — Diagnostic (circular)** | Reproduces an earlier, flawed evaluation method for comparison. **Not a reportable result** — kept only to quantify the leakage that was fixed (see below). |
| **Exp 1 — Decoupled (main result)** | Each test FIR's true IPC sections are split into a *visible* half (given to the retriever) and a *held-out* half (used only to judge relevance). The retriever never sees what it's graded against. **This is the number to cite.** |
| **Exp 2 — Unlabeled (cold start)** | Simulates a brand-new FIR with no IPC sections assigned yet (`query_sections = ∅`) — the real-world scenario for a fresh incoming complaint before legal-signal extraction has run. |

**Metrics:**

| Metric | Meaning |
|---|---|
| Precision@10 | Fraction of the top 10 retrieved FIRs that are relevant |
| MRR | Mean Reciprocal Rank — how high up the first relevant result appears, averaged across queries |
| Hit@10 | Fraction of queries where at least one relevant FIR appears in the top 10 |

"Relevant" = candidate shares IPC-section Jaccard overlap ≥ 0.3 with the query's held-out sections — a proxy for "similar case," not a human-annotated similarity judgment (worth stating explicitly as a limitation).

## Results

![Benchmark results](docs/benchmark_results.png)

### Experiment 1 — Decoupled (main result)

| System | Precision@10 | MRR | Hit@10 |
|---|---|---|---|
| Random | 0.080 | 0.202 | 0.471 |
| Section-only | 0.529 | 0.542 | 0.793 |
| Semantic-only | 0.471 | 0.645 | 0.828 |
| **Hybrid** | **0.504** | **0.666** | **0.833** |

Hybrid outperforms both individual signals on MRR and Hit@10 under the fair (decoupled) evaluation — combining IPC-section overlap with semantic embeddings adds real value beyond either signal alone.

### Experiment 0 — Diagnostic (circular, invalid — shown only to quantify the bug)

| System | Precision@10 | MRR | Hit@10 |
|---|---|---|---|
| Random | 0.095 | 0.196 | 0.568 |
| Section-only | 0.856 | 0.948 | 0.948 |
| Semantic-only | 0.568 | 0.747 | 0.908 |
| Hybrid | 0.769 | 0.865 | 0.936 |

### Experiment 2 — Unlabeled / cold start

| System | Precision@10 | MRR | Hit@10 |
|---|---|---|---|
| Random | 0.094 | 0.220 | 0.524 |
| Section-only | 0.568 | 0.747 | 0.908 |
| Semantic-only | 0.568 | 0.747 | 0.908 |
| Hybrid | 0.568 | 0.747 | 0.908 |

## Getting started

The retrieval module runs in Google Colab.

1. Open `2_embedding_retrieval/FIR_Retrieval_Final.ipynb` in Colab.
2. Run the install/mount cell — it installs `faiss-cpu`, `sentence-transformers`, and mounts Google Drive.
3. In the config cell, point `INPUT_CSV` at the **enriched** dataset (the one with an `acts_and_sections` column, produced by the Document Processing stage) — not the raw OCR export.
4. Run all cells top to bottom: builds the train/test split, embeds and indexes the train set, runs all three experiments, grid-searches the hybrid weights, and saves results/plots to `OUTPUT_DIR`.
5. Use the `FIRRetriever` class near the end of the notebook for ad hoc or batch querying.

```python
retriever = FIRRetriever(x=best_x, y=best_y)
results = retriever.search(query_text="...", query_sections={"420", "379"})
retriever.display(results)
```

## Known issues fixed during development

Documented here for transparency and for the paper's methodology/limitations section.

| Bug | Symptom | Fix |
|---|---|---|
| **Circular evaluation** | "Relevance" was graded using the same section-overlap formula used to *rank* results, so the system was partly graded against its own scoring function → inflated Precision/MRR (see Exp 0 vs Exp 1 above). | Held-out section masking (Experiment 1 methodology) — ranking input and eval label are provably disjoint. |
| **Scale mismatch** | mE5 cosine scores cluster tightly (~0.85–0.95) vs. Jaccard's full [0,1] range, so the semantic term barely moved the ranking — Hybrid silently collapsed into Section-only. | Per-query min-max normalization of cosine scores before blending with the Jaccard term. |

## Roadmap

- [ ] Re-run the weight grid search on the full test set (not a subsample) to confirm `X=0.4, Y=0.6` is truly optimal
- [ ] Switch FAISS index to `IndexIVFFlat` once the corpus exceeds ~50k FIRs
- [ ] Integrate retrieval output with the Case File Processing stage
- [ ] End-to-end evaluation once all four stages are connected

## Publication

This project is being written up as a research paper; each module's results and methodology (including the evaluation fix documented above) are intended to be reported directly.



## License

`[add license]`