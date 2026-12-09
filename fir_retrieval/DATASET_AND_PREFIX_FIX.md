# FIR retrieval: district-qualified IDs and symmetric embeddings

*5 October 2026.* Two fixes changed the FIR dataset and index, so every FIR-retrieval
number produced before this date belongs to the old data. The old files are kept in
`fir_retrieval/backup_station_ids/` for comparison.

## 1. FIR IDs carry the district

An FIR ID was the police station name plus the crime number, for example
`APMCYardPS0002/2023`. Station names repeat across Karnataka: Ballari and Belagavi City
each have an "APMC Yard PS", and both registered crime 0002/2023.

The consolidation step grouped the per-PDF extraction by that ID. That merged 42 pairs of
different FIRs into single records, each keeping the first FIR's district and date and the
union of both FIRs' sections. The retrieval dataset then attached the merged record to both
FIRs' narratives. As a result:

- **82 narratives carried the wrong metadata.** Their district, date or sections were wrong,
  and the sections were wrong for 78 of them. For example, the Belagavi ATM-theft FIR was
  listed as a Ballari FIR of 25/01/2023 with sections 286, 336, 380, 457 and 511.
- **Merged sections fed the section weights.** Those wrong sections leaked into the
  section-overlap scores used for retrieval and evaluation.

IDs now include the district: `BelagaviCity_APMCYardPS0002/2023`. This is
`qualified_fir_id()` in `YEARWISE-FIR/extract_acts_sections.py`. The consolidation is now
code (`consolidate_split_rows`, or `--consolidated-csv-out`). Given the old IDs, it
reproduces the old consolidated file exactly.

`YEARWISE-FIR/rebuild_with_district_ids.py` re-keyed the existing per-PDF CSVs. It did not
re-extract the PDFs: the extractor has changed since those files were made and no longer
recovers addresses.

## 2. One row per FIR

The same FIR sometimes appears as two PDFs. The dataset now keeps one row per FIR:

| Change | Rows |
|---|---|
| Identical duplicates dropped | 35 |
| Same FIR read twice by OCR (97–99.5% identical text), fuller reading kept | 3 |
| Dataset before | 2,198 |
| Dataset after | 2,160 |
| With a narrative | 2,155 |
| Train / test split | 1,725 / 430 |

No two rows share a narrative any more. Before the rebuild, a test FIR could find its own
duplicate in the training index at rank 1, which inflated the semantic benchmark slightly.

## 3. `query:` on both sides

multilingual-e5 is trained with `query:` for searches and `passage:` for documents.
FIR-to-FIR search compares like with like, and for that symmetric case E5's guidance is
`query:` on both sides. The index is now built that way, and `model_config.json` records
the prefix.

- **Identical text:** an FIR identical to an indexed one now scores 1.0, where before it
  scored about 0.95.
- **Uploaded PDF:** an upload scores 0.99, because the app's OCR and the dataset's OCR
  differ slightly.

## Benchmark (notebook 04, labeled, top 10, relevance = IPC-section Jaccard ≥ 0.3)

The deterministic numbers in the table below were reproduced exactly by a standalone copy
of notebook 04's code. That copy also measured the two in-between rows, to separate the
data effect from the prefix effect.

| Data | Index prefix | Test FIRs | Semantic P@10 / MRR / Hit@10 | Hybrid P@10 / MRR / Hit@10 | Section-only MRR |
|---|---|---|---|---|---|
| old | `passage:` | 250 | 0.568 / 0.747 / 0.908 | 0.856 / 0.948 / 0.948 | 0.988 |
| old | `query:` | 250 | 0.563 / 0.756 / 0.908 | 0.851 / 0.956 / 0.956 | 0.988 |
| new | `passage:` | 257 | 0.570 / 0.753 / 0.918 | 0.869 / 0.949 / 0.949 | 0.992 |
| **new (current)** | **`query:`** | **257** | **0.571 / 0.769 / 0.895** | **0.856 / 0.949 / 0.949** | **0.992** |

**Prefix effect.** The symmetric prefix ranks the first relevant FIR higher: semantic MRR
rises on both datasets (+0.010 and +0.016). On the new data it also lowers semantic
Hit@10 by 0.023 and hybrid P@10 by 0.013. That is six of 257 queries no longer finding a
relevant FIR in the top 10. Overall it is roughly neutral for ranking.

**Data effect.** The test sets differ (250 vs 257 queries), so the old and new rows are not
strictly comparable. No metric fell.

**Unlabeled experiment.** Semantic-only and Hybrid coincide, as before, at the semantic
numbers above. Random numbers vary by run, since its sampling is unseeded.
