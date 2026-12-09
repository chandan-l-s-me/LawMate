# How the evaluation FIRs were chosen

Written by `build_lawyer_packet.py`; rerunning it reproduces the same packet (seed 2026).

**Source.** The 430 FIRs of the held-out FIR test split. None of them is in the
similar-FIR index, so no FIR can retrieve itself.

**Eligibility, fixed before any retrieval was run.** An FIR qualified if:

- **Narrative:** it has at least 400 Kannada characters, and legible OCR, meaning at
  least 0.25 Kannada vowel signs per Kannada character (garbled text scores near 0).
- **Sections:** it states at least one IPC section, or a BNS section with an IPC equivalent.
- **Coverage:** every one of its sections is cited by at least one judgment in the
  2,122-judgment corpus.
- **Main offence:** its main offence section, ignoring 109, 114, 120B, 149, 201, 34, 511, is cited by at least
  20 judgments.
- **Offence type:** it falls into one of the offence types below.

These are corpus-coverage and text-quality conditions. They scope the evaluation to FIRs
the corpus can serve, and they say nothing about how any retrieval method performs on an
FIR. Within each offence type, FIRs were drawn at random, with at most two from any one
police station.

| Offence type | Eligible | Chosen |
|---|---|---|
| Murder / attempt to murder | 10 | 3 |
| Cruelty / dowry | 7 | 3 |
| Sexual offences against women | 5 | 3 |
| Cheating / breach of trust | 32 | 4 |
| Theft / house-breaking / robbery | 44 | 5 |
| Rioting / unlawful assembly | 5 | 3 |
| Road accident | 94 | 5 |
| Hurt / intimidation | 35 | 4 |

**Retrieval.** Each FIR was run through four variants, and each variant's top 5 judgments were
pooled:

- A: Sections only
- B: Facts only
- C: FIR sections + facts
- D: LawMate: similar-FIR weighting + facts

Bare statute entries, which are not judgments, were excluded from every variant.

**The pool.** It has 422 FIR–judgment pairs, involving 231 distinct judgments, graded blind
on a 0–3 scale. Variant labels are in `_reveal_key_DO_NOT_SHARE.csv`.

**For the paper.** Report these criteria as the scope of the evaluation. The results apply
to FIRs of these offence types with adequate corpus coverage, not to every FIR.
