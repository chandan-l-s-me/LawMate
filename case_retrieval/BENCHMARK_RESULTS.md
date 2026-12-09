# LawMate case retrieval — benchmark results under blind assessor grading

Generated 10 September 2026 from `data/blind_eval/`.

---

## 0. Provenance and what these numbers are not

The 198 relevance grades underlying every table below were produced by **Claude Opus 5
(Anthropic), not by a practising lawyer**. The model read the blind assessment PDF and
graded each pooled judgment on the 0–3 scale without access to the method key.

**These are not practitioner grades and must not be described as expert judgment.**
Legitimate framings:

- an LLM-assessor condition, separately reported and disclosed;
- one additional annotator, for agreement measurement against human graders;
- a pilot that stress-tests the protocol before spending practitioner time.

If the paper reports these numbers it must name the model and state what it did.

---

## 1. Setup

| | |
|---|---|
| Searchable corpus | 2,122 judgments (train split) |
| Full corpus | 3,537 (2,122 / 707 / 708 train/val/test) |
| Query cases | 10, drawn from validation, stratified across section-count buckets |
| Pooling | union of each method's top-10 → 198 candidates (mean 19.8/query) |
| Blinding | method identity, rank and score withheld; order shuffled per query |
| Relevance threshold | grade ≥ 2 counts as relevant |
| Hybrid weight | α = 0.1 (semantic), β = 0.9 (statutory), tuned on validation |

Methods compared: **Section-only** (statutory Jaccard), **Semantic-only** (BGE
embedding cosine), **Hybrid** (fusion at the tuned α). The CrossEncoder stage was
excluded — automated benchmarking measured it reducing nDCG@10 by 0.114.

### Pool composition

| Retrieved by | Candidates |
|---|---|
| Semantic only | 88 |
| Section + Hybrid | 81 |
| Section only | 10 |
| All three | 9 |
| Hybrid only | 7 |
| Semantic + Hybrid | 3 |

53% of the pool was found by exactly one method, which is what makes the comparison
discriminating rather than a near-tie by construction.

### Grade distribution

| Grade | Count | Share |
|---|---|---|
| 0 — not relevant | 110 | 56% |
| 1 — marginal | 52 | 26% |
| 2 — relevant | 32 | 16% |
| 3 — highly relevant | 4 | 2% |

Only **18% of the pool graded ≥ 2**. Across 10 queries the corpus yielded 4 judgments
worth citing.

---

## 2. Headline results

Relevant = grade ≥ 2. Each method scored on its own top-10 ranking.

| Method | P@10 | MRR | nDCG@10 | Mean grade |
|---|---|---|---|---|
| Section-only | 0.240 | 0.379 | 0.733 | 0.79 |
| Semantic-only | 0.170 | **0.558** | 0.709 | 0.58 |
| **Hybrid** | **0.240** | 0.525 | **0.798** | **0.84** |

Hybrid leads on nDCG@10 and mean grade. Semantic-only leads on MRR — it places its
first relevant result higher despite retrieving fewer relevant documents overall.

---

## 3. The principal finding: the automated evaluation was wrong about semantic retrieval

Comparing the silver-standard automated evaluation (120 validation queries) against
these grades:

| Method | Automated nDCG@10 | Graded nDCG@10 | Shift |
|---|---|---|---|
| Section-only | 0.932 | 0.733 | −0.199 |
| Semantic-only | 0.392 | **0.709** | **+0.317** |
| Hybrid | 0.934 | 0.798 | −0.136 |

| Method | Automated P@10 | Graded P@10 | Shift |
|---|---|---|---|
| Section-only | 0.921 | 0.240 | −0.681 |
| Semantic-only | 0.307 | 0.170 | −0.137 |
| Hybrid | 0.921 | 0.240 | −0.681 |

Two conclusions:

1. **The automated metric understated semantic retrieval by 0.317 nDCG.** It scored
   semantic at 0.392 against section-only's 0.932 — a gap of 0.54 that made the semantic
   channel look worthless and drove the tuned α down to 0.1. Under grading that reads the
   law, the gap is 0.024. The chasm was an artefact of the metric.

2. **The automated metric inflated precision roughly fourfold** (0.92 → 0.24). The
   silver grade counted statutory overlap as relevance, so section-matching scored near
   perfectly on a measure largely built from section matching.

This is the circularity the evaluation was designed to expose, quantified.

---

## 4. Statistical significance — none

Wilcoxon signed-rank, two-sided, on per-query nDCG@10 (n = 10):

| Comparison | Wins / losses / ties | Mean Δ | p |
|---|---|---|---|
| Hybrid vs Section-only | 4 / 3 / 3 | +0.066 | 0.375 |
| Hybrid vs Semantic-only | 6 / 4 / 0 | +0.089 | 0.625 |
| Section-only vs Semantic-only | 7 / 3 / 0 | +0.024 | 0.625 |

**No difference between any pair is statistically significant.** With n = 10 the test
has very little power. No claim that hybrid outperforms section-only is supportable on
this evidence.

---

## 5. Per-query results

nDCG@10 by query. Query difficulty varies enormously, so per-query reporting is
essential — aggregate means are dominated by the easy queries.

| Q | Subject | Section | Semantic | Hybrid | Best | Pool n≥2 |
|---|---|---|---|---|---|---|
| 1 | s.482 quashing of DV Act proceedings | 0.588 | 0.528 | **0.919** | Hybrid | 3 |
| 2 | MACT injury claim (pedestrian) | **0.946** | 0.778 | 0.935 | Section | 5 |
| 3 | Quashing 498A/DP Act FIR on compromise | 0.813 | 0.356 | **0.881** | Hybrid | 6 |
| 4 | Competence of sanctioning authority, s.19 PC Act | **0.976** | 0.000 | **0.976** | tie | 2 |
| 5 | Juvenility raised first time in appeal | **0.828** | 0.797 | **0.828** | tie | 1 |
| 6 | Revision against acquittal, revisional scope | 0.000 | **0.918** | 0.333 | Semantic | 2 |
| 7 | s.25 Arms Act knife recovery | 0.681 | **1.000** | 0.698 | Semantic | 4 |
| 8 | Income-tax concealment penalty (civil) | 0.500 | **0.901** | 0.500 | Semantic | 1 |
| 9 | Grievous hurt trial, injured witnesses | **1.000** | 0.945 | 0.920 | Section | 1 |
| 10 | Quashing 498A/406 FIR on settlement | **0.996** | 0.867 | 0.993 | Section | 11 |

**Outright wins: Section-only 3, Semantic-only 3, Hybrid 2, ties 2.** A three-way split.

The more defensible claim is about **robustness, not peak quality**: section-only
collapses to 0.000 on Q06, semantic-only to 0.000 on Q04, while hybrid never falls below
0.333. Hybrid has the best average because it is never catastrophic, not because it is
usually best.

---

## 6. Unique contributions

Candidates retrieved by exactly one method:

| Method | Unique candidates | Graded ≥2 | Hit rate | Mean grade |
|---|---|---|---|---|
| Section-only | 10 | 2 | 0.200 | 0.400 |
| Semantic-only | 88 | 10 | 0.114 | 0.455 |
| Hybrid | 7 | 1 | 0.143 | 0.857 |

Semantic-only's unique finds have the lowest hit rate — most of what it alone surfaces
is not relevant. But it did contribute **10 relevant judgments that statutory matching
would never have found**, against section-only's 2. On a recall-oriented view semantic
earns its place; on a precision-oriented view it is expensive.

---

## 7. Failure modes

Share of each method's 100 retrieved slots exhibiting a defect:

| Defect | Section-only | Semantic-only | Hybrid |
|---|---|---|---|
| Bare statutory text, not a judgment | 8% | **0%** | 9% |
| Graded 0 (irrelevant) | 47% | 61% | **43%** |

Semantic-only **never** retrieved statutory text; the statutory matchers did so in
roughly one slot in eleven. It has the highest irrelevant rate but is immune to this
particular failure.

### Cross-Act section-number collisions

The clearest systematic defect, and a candidate error category in its own right:

- **Q05** cites CrPC ss.193 and 209. Its pool contains the text of *IPC* ss.193 and 209,
  an IPC s.193 perjury appeal, an IPC s.209 frivolous-litigation judgment, and NDPS s.2
  definitions.
- **Q07** concerns Arms Act s.25. Its pool contains the text of *NDPS* s.25 and
  *Evidence Act* s.25.

At least one method matches section numbers without resolving which Act they belong to
— the exact error the assessment protocol warns graders against.

### Other retrieval pathologies

- **Hub documents.** Nine judgments recur across unrelated queries (e.g. *Shribai v.
  State of M.P.* under Q05, Q07, Q09; a company winding-up petition under Q03 and Q04).
  Characteristic of hubness in embedding retrieval.
- **Template matching.** Q09 retrieved three Delhi magistrate judgments sharing only the
  "In Re: State v." header format; Q10's settlement template pulled in a commercial MOU
  and a s.354 case involving a child.

---

## 8. Sensitivity checks

**Excluding the 15 thin-excerpt / provisional items** — hybrid's lead widens:

| Method | P@10 | MRR | nDCG@10 | Mean grade |
|---|---|---|---|---|
| Section-only | 0.243 | 0.384 | 0.756 | 0.792 |
| Semantic-only | 0.176 | 0.558 | 0.708 | 0.590 |
| Hybrid | 0.249 | 0.525 | **0.829** | 0.853 |

**Relaxed threshold (relevant = grade ≥ 1)** — hybrid's precision advantage becomes
clearer, and all three MRRs converge:

| Method | P@10 | MRR |
|---|---|---|
| Section-only | 0.530 | 0.833 |
| Semantic-only | 0.390 | 0.817 |
| Hybrid | **0.570** | **0.848** |

The method ordering is stable under both variations.

---

## 9. Threats to validity

**Assessor.** Grades are from an LLM, not a practitioner (§0). Two recurring judgment
calls will drive most disagreement with a human grader: routine same-issue High Court
orders (graded 2 here; a grader treating "same issue, same court" as cite-worthy would
move several to 3), and non-precedential trial-court and tribunal decisions (graded 1 by
default).

**Sample size.** n = 10 queries. No comparison reaches significance.

**Pool depth bias.** Relevant but unjudged documents exist — *State v. Shakeel* (Q09-C04)
is highly relevant to Q07 but was surfaced only under Q09. Recall-oriented metrics
computed from this pool are biased; prefer precision-oriented measures, or bpref, which
is designed for incomplete judgments.

**Corpus data quality.** Several issues need fixing or qualifying before publication:

- *Year field unreliable* — 161 of 198 candidates are labelled 2020, including judgments
  actually from 1954, 1961, 1977, 1983, 1986, 2006 and 2007. A "prior case retrieval"
  framing cannot currently exclude candidates post-dating the query.
- *Anonymiser over-matching* — `[SECTION]` substituted for digits inside years
  ("Act, [SECTION]05" for 2005, "19[SECTION]" for 1988), corrupting dates and probably
  injecting spurious section tokens into what the methods index.
- *Leaky anonymisation* — several Kerala cause titles show full party names and home
  addresses, including in matrimonial cases.
- *Title parsing errors* — titles taken from body text or counsel lines ("At Present v.",
  "In Brief v. Unknown", "15 v. Unknown", "Wp.No. 5201 Of 2018 v. By Advs.Sri.P").
- *Act misattribution in metadata* — Q01 lists s.12 under CrPC (it is the DV Act); Q08
  lists s.277 under IPC (it is the Income-tax Act).
- *Encoding* — legacy KrutiDev Hindi renders as Latin gibberish in the Q04 query and two
  candidates.

**Query suitability.** Q08 (income-tax penalty) and Q02 (motor-accident compensation)
are civil matters in a criminal corpus. Q08 in particular has almost nothing relevant
available and should be excluded or reported separately.

---

## 10. What follows

1. **Practitioner grading.** Have at least one criminal lawyer grade the same sheet
   (3–4 hours); two would allow an agreement measure.
2. **Agreement.** Treat the LLM grades as one annotator. Report weighted Cohen's κ or
   Krippendorff's α between humans, and between each human and the LLM. Adjudicate
   disagreements.
3. **Regrade** the 15 thin-excerpt and provisional items from full text.
4. **Re-tune α.** The tuned α = 0.1 was fitted against the silver metric now shown to
   understate semantic by 0.317 nDCG. That weight is very likely wrong.
5. **Scale up.** n = 10 cannot support a significance claim; 25–30 queries would.
6. **Fix the corpus issues in §9** before framing this as prior-case retrieval.
7. **Disclose** the LLM assessor in the paper, by name and role.

---

## Source files

| File | Contents |
|---|---|
| `data/blind_eval/blind_eval.json` | the blind assessment set as issued |
| `data/blind_eval/LLM_grades_blind_eval.csv` | the 198 grades, with flags and rationales |
| `data/blind_eval/_reveal_key_DO_NOT_SHARE.csv` | method attribution and per-method ranks |
| `data/blind_eval/human_evaluation_results.csv` | per-method summary |
| `data/blind_eval/human_evaluation_per_query.csv` | per-query, per-method metrics |
| `data/blind_eval/auto_vs_llm_comparison.csv` | automated vs graded comparison |
| `score_blind_eval.py` | scoring script; rerun with any completed grading sheet |
