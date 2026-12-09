# Synthetic training complaints: pilot result (18 Nov 2026)

Exploratory. Synthetic data was used for TRAINING ONLY. The retrieval corpus (4,210 real judgments)
and the evaluation labels (Lawyergrading.xlsx::GRADE; Rating for F01-F10) are unchanged.

- 399 real judgments sampled by offence-type frequency in the 1,725-FIR corpus, excluding every
  judgment in the 30 evaluation FIRs' pools. Claude Haiku wrote a short Kannada complaint + sections
  for each; 177 were skipped (excerpt had no incident), leaving 222 complaints, 4,961 training rows.
- Max similarity of any complaint to an evaluation FIR: 0.874 (none dropped at the 0.92 cutoff).
- Recomputed A/B/D rankings match the graded ones on 30/30 FIRs.
- Nested FIR-level CV (5 outer, 4 inner folds); inner folds choose none / source-label / silver-label
  synthetic augmentation, weight, model and features.

| Held-out result (GRADE >= 2) | Value | 95% CI | vs legacy |
|---|---|---|---|
| Full FIR, nDCG@5-selected policy, P@3 | 0.811 | 0.711-0.900 | +0.100 (CI -0.022 to 0.222) |
| Full FIR, nDCG@5-selected policy, P@5 | 0.773 | 0.680-0.860 | +0.113 (CI 0.013 to 0.207) |
| Masked, P@5-selected policy, P@5 | 0.693 | 0.587-0.800 | +0.067 (CI -0.007 to 0.147) |

The full-FIR nDCG@5 policy chose NO synthetic data in all 5 folds, so its gain is the real-label
reranker, not the synthetic complaints. Synthetic (silver) data was chosen mainly in the masked
condition, with small gains. On Rating (F01-F10) the best P@5 is 0.54 (legacy 0.40).
P@3 0.811 is the highest of 16 reported cells; selecting it is post hoc.

## Round 2 (513 complaints) and FIR-index test, 18 Nov 2026

- Round 2 added 291 complaints (type-weighted, incident-filtered; 121 sources reuse a round-1 judgment);
  total 513. The corpus cannot supply more under frequency weighting: the common FIR types (road,
  theft, assault) have only ~150-190 judgments each, few with incident facts.
- Similar-FIR index augmented with all 513 (in memory): rankings changed on 0 of 60 FIR-conditions.
  No synthetic complaint entered any test FIR's top-5 neighbours: real neighbours sit at 0.90-0.93
  similarity, the closest synthetic complaint at 0.87 (short statements embed unlike full FIRs).
- Nested CV with 513: unchanged headline (full P@3 0.811, P@5 0.773, chosen policy used no synthetic
  data in any fold). Synthetic data again chosen mainly in the masked condition, small/ns gains.
  Round-1 results are kept in nested_results_round1_222/.
