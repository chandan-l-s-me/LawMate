LawMate - 30 synthetic Kannada FIRs for evaluation
Generated 08 Oct 2026. All persons and events are fictitious; every PDF says so in its footer.

pdf/                 30 FIRs in the Karnataka State Police FIR layout (sections 1-14), Kannada facts in section 10.
synthetic_firs.csv   The same FIR fields as one table (feed this or the PDFs to the pipeline). No answers in it.
answer_key.csv       Offence type, CORRECT/WRONG flag, the correct sections, and what is wrong in the 6 WRONG ones.

Split (same ratio as the judgment corpus):
  Murder / attempt to murder        12   (SYN01-SYN12)
  Cheating / breach of trust         6   (SYN13-SYN18)
  Cheque dishonour (NI Act s.138)    5   (SYN19-SYN23)
  Cruelty / dowry                    4   (SYN24-SYN27)
  Theft / house-breaking / robbery   3   (SYN28-SYN30)

Wrong 'Act & Section' field (facts still describe the true offence): SYN04, SYN06, SYN14, SYN22, SYN25, SYN28.
The narratives never mention section numbers, so the wrong field cannot be corrected from the text.
All FIRs are dated before 1 July 2024, so they use IPC (no BNS mapping needed).
