# Hallucination in Legal LLMs and Methods to Ground or Constrain Legal Generation (RAG, facts-preserving / extractive-constrained drafting, citation verification)

Scope note for the report writer: these notes back the "related work" for LawMate. LawMate's local 8B drafting model (4-bit GGUF) invented facts when drafting from an FIR (a known accused, no forced entry, prior sightings), even with a stricter facts-only prompt. It now runs in a facts-preserving mode: facts the user has reviewed go into the draft verbatim, and legal grounds and relief are left to the advocate. Research was done 18 Nov 2026. Some 2026 items come only from search-result summaries or secondary legal press. These are flagged "(secondary)" or "(search summary; not fetched)".

## 1. Measured hallucination rates in legal LLMs, and court sanctions (US, UK, India)

### Takeaway
Measured legal hallucination rates fall into three bands:
- **General chatbots:** 58–88% on verifiable case-law questions (Dahl et al., JLA 2024).
- **Commercial legal RAG tools:** 17–33% (Magesh et al., JELS 2025).
- **Single-shot citation generation by recent GPT models:** about 1–7%, and the rate is not falling steadily.

Court incidents have grown from one US case in 2023 (Mata v. Avianca) to about 2,000 tracked worldwide by late 2026. In 2026 the Supreme Court of India held that relying on unverified AI-generated precedent is misconduct.

### Cited Findings
**Benchmarks / measured rates**
- **Dahl, Magesh, Suzgun & Ho, "Large Legal Fictions: Profiling Legal Hallucinations in Large Language Models"**
  - Published in *Journal of Legal Analysis* 16(1):64–93 (2024), DOI 10.1093/jla/laae003. arXiv v1 2 Jan 2024; v2 21 Jun 2024.
  - On verifiable questions about random US federal court cases, hallucination rates range from about 58% (ChatGPT‑4) to 88% (Llama 2).
  - Models often fail to correct a user's false legal premise ("counterfactual bias").
  - Models cannot reliably tell when they are hallucinating.
  - The authors warn against unsupervised use, especially by pro se litigants.
  - Source: [arXiv 2401.01301](https://arxiv.org/abs/2401.01301)
- The Stanford HAI write-up of the follow-up study describes the earlier chatbot study as finding general-purpose chatbots hallucinated "between 58% and 82%" on legal queries. That upper bound differs from the 88% in the JLA abstract, so cite the paper, not the blog — [Stanford HAI, 23 May 2024, updated 30 May 2024](https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries)
- **Magesh, Surani, Dahl, Suzgun, Manning & Ho, "Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools"**
  - Preprint 30 May 2024. Published in *Journal of Empirical Legal Studies* 22(2):216–242 (2025), accepted 14 Mar 2025.
  - Described as the first preregistered evaluation of commercial legal RAG tools.
  - The tools "hallucinate between 17% and 33% of the time."
  - Vendor claims that RAG "eliminates" hallucinations or gives "hallucination-free" citations are "overstated."
  - Sources: [arXiv 2405.20362](https://arxiv.org/abs/2405.20362); [RePEc record of JELS article](https://econpapers.repec.org/RePEc:wly:empleg:v:22:y:2025:i:2:p:216-242)
- **Magesh et al. per-system breakdown** (202 queries: 80 general research, 70 jurisdiction/time-specific, 22 false-premise, 30 factual recall) — [arXiv HTML v1](https://arxiv.org/html/2405.20362v1):

  | System | Accurate | Incomplete | Hallucinated |
  |---|---|---|---|
  | Lexis+ AI | 65% | 18% | ~17% |
  | Westlaw AI-Assisted Research | 41–42% | 25% | ~33% |
  | Ask Practical Law AI | 19–20% | 62% | ~17–19% |

- GPT‑4 baseline in the same study: 43% hallucination — [LLRX, Feb 2026 (secondary)](https://www.llrx.com/2026/02/what-the-science-says-about-hallucinations-in-legal-research/). I could not confirm this figure in the primary text I fetched.
- **Causes of hallucination in the RAG tools** (share of hallucinated answers; categories not mutually exclusive) — [arXiv HTML v1](https://arxiv.org/html/2405.20362v1):

  | Cause | Lexis+ AI | Westlaw | Practical Law |
  |---|---|---|---|
  | Naive retrieval | 0.47 | 0.20 | 0.34 |
  | Inapplicable authority | 0.38 | 0.23 | 0.34 |
  | Reasoning error | 0.28 | 0.61 | 0.49 |
  | Sycophancy | 0.06 | 0.00 | 0.03 |

- **Vals Legal AI Report (VLAIR), legal research, Oct 2025**
  - 200 research questions.
  - Legal AI products (Alexi, Counsel Stack, Midpage) scored 78–81% accuracy and ChatGPT scored 80%. The lawyer baseline scored 71%.
  - Zero-shot design. Several major vendors did not take part.
  - Source: [Vals AI](https://www.vals.ai/industry-reports/vlair-10-14-25); summary in [LLRX](https://www.llrx.com/2026/02/what-the-science-says-about-hallucinations-in-legal-research/)
- **Liu, Stammbach & Henderson (Princeton), "Who Checks the Citations? Benchmarking Legal Hallucination Detection"** (arXiv, 19 Jun 2026)
  - Ran 92 legal-drafting prompts through 8 ChatGPT generations, from GPT‑3.5 to GPT‑5.1, producing more than 8,000 citations.
  - Citation hallucination rates:

    | Model | Citation hallucination rate |
    |---|---|
    | Early GPT‑3.5 | ~25% |
    | GPT‑4o (mid‑2024, lowest) | 1.23% |
    | GPT‑5.1 | 6.57% |

  - Rates are "not consistently declining" across generations, and newer models put more citations in each document, which adds to the checking workload.
  - The paper counts more than 1,000 court filings containing fabricated citations.
  - Source: [arXiv 2606.21155](https://arxiv.org/html/2606.21155v1)
- **LexAgentHallu** (HKUST; arXiv 9 Sep 2026; Chinese law; 3,414 instances)
  - Even the best configuration (Gemini‑3.1‑Pro with ReAct) produces at least one hallucination in 89.0% of agent rollouts.
  - Answers that are correct still contain substantive hallucinations in about 68% of cases ("right answer, wrong reason").
  - Source: [arXiv 2609.09754](https://arxiv.org/html/2609.09754v1)
- **Dantart, "Reliability by design…"** (arXiv 21 Jan 2026)
  - 2,700 judicial-style answers from 12 LLMs across 75 legal tasks, with double-blind expert review.
  - Standalone generative models had a False Citation Rate above 30%. Details of the mitigations are under Q3.
  - Source: [arXiv 2601.15476](https://arxiv.org/abs/2601.15476)

**Sanctions and court incidents — US / global**
- **Mata v. Avianca, Inc.** (S.D.N.Y. No. 22‑cv‑1461)
  - On 22 Jun 2023, Judge P. Kevin Castel imposed a $5,000 Rule 11 penalty, joint and several, on attorneys Schwartz and LoDuca and their firm.
  - At least six of the cited cases were "bogus judicial decisions with bogus quotes and bogus internal citations."
  - The judge found subjective bad faith because counsel "doubled down" after the problem was flagged.
  - The judge said there is "nothing inherently improper" about using a reliable AI tool.
  - Sources: [LawSites/LawNext](https://www.lawnext.com/2023/06/court-imposes-sanctions-on-lawyers-who-filed-bogus-cases-after-relying-on-chatgpt-for-legal-research.html); [Legal Dive](https://www.legaldive.com/news/lawyer-fake-chatgpt-cases-sanctions-fines-lawyers-chatgpt-fake-cases/653741/)
- **Damien Charlotin's AI Hallucination Cases database** (counts from secondary trackers; I did not fetch the database itself):
  - ~200 cases in mid‑2025
  - 719 by Jan 2026
  - 1,227 by early Apr 2026
  - 1,598 by 9 Jun 2026
  - 1,981 on 29 Aug 2026 (1,363 of them US)
  - US decisions involving lawyers: 14 in 2024, 207 in 2025, 361 in 2026 so far (vaquill tracker).
  - Sources: [UNC Law Library, Jun 2026](https://library.law.unc.edu/2026/06/handling-hallucinations-a-reflection/); [haqq.ai tracker](https://haqq.ai/blog/ai-legal-hallucination-audit.html); [vaquill.ai tracker](https://vaquill.ai/blog/ai-hallucination-sanctions-tracker); [vaquill.ai Charlotin guide](https://www.vaquill.ai/blog/hallucination-tracker-charlotin-risk-manager)
  - Caution: these figures come from search-result summaries that aggregate several trackers. A circulating figure of "2,184 sanctions against lawyers" appears unreliable.
- **UK: Ayinde v London Borough of Haringey [2025] EWHC 1383 (Admin), with Al‑Haroun** (Divisional Court, 6 Jun 2025)
  - Fake citations can be professional misconduct, leading to wasted-costs orders or regulatory referral.
  - The contempt threshold was not met because the solicitor did not know the citations were fake.
  - Referrals to the SRA (the solicitors' regulator) were made.
  - Sources: [National Archives judgment](https://caselaw.nationalarchives.gov.uk/ewhc/admin/2025/1383); [HSF Kramer note](https://www.hsfkramer.com/notes/insurance/2025-posts/professional-misconduct-and-ai-insights-from-ayinde-v-london-borough-of-haringey)

**India**
- **Delhi HC, Christian Louboutin SAS v. The Shoe Boutique (22 Aug 2023)**: "the responses generated by ChatGPT cannot be the basis of adjudication of legal or factual issues in a court of law" — [iPleaders (secondary)](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/)
- **ITAT Bengaluru, Buckeye Trust v. PCIT (order dated 30 Dec 2024)**: an order of about ₹669 crore cited three non-existent Supreme Court judgments and one non-existent Madras HC ruling. It was recalled under s.254(2) of the Income-tax Act — [iPleaders](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/)
- **Delhi HC, Greenopolis Welfare Association v. Narender Singh (Sep 2025)**: the petition was withdrawn after opposing counsel found invented paragraphs in a cited judgment — [search summary of iPleaders / Law Times Journal](https://lawtimesjournal.in/ai-hallucinations-in-the-courtroom-examining-lawyer-and-judicial-liability-for-ai-generated-fake-case-citations-in-india/)
- **Bombay HC (Oct 2025)**: a faceless tax assessment of about ₹27.91 crore was quashed because it relied on three non-existent, AI-generated precedents — [Law Times Journal](https://lawtimesjournal.in/ai-hallucinations-in-the-courtroom-examining-lawyer-and-judicial-liability-for-ai-generated-fake-case-citations-in-india/); [iPleaders](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/)
- **Bombay HC (Jan 2026)**: costs of ₹50,000 on a litigant whose AI-generated submissions relied on a non-existent judgment. The court said AI may aid research but output must be cross-verified — [CourtKutchehry (secondary)](https://www.courtkutchehry.com/pages/blog/bombay-high-court-fine-ai-generated-fake-case-laws/); [Free Press Journal](https://www.freepressjournal.in/mumbai/ai-generated-fake-judgments-under-fire-as-supreme-court-bombay-hc-warn-lawyers)
- **Supreme Court of India (17 Feb 2026)**: a bench led by CJI Surya Kant expressed concern over petitions drafted with AI tools that cite non-existent judgments — [Business Standard](https://www.business-standard.com/india-news/sc-flags-serious-concern-over-trial-court-citing-ai-generated-cases-126030201055_1.html); [LiveLaw headline: "Menace Of Citing AI-Generated Fake Judgments Rampant Not Just In India, Across World"](https://www.livelaw.in/top-stories/menace-of-citing-ai-generated-fake-judgments-rampant-not-just-in-india-across-world-supreme-court-527795)
- **Supreme Court of India (~2 Mar 2026, Andhra Pradesh property dispute)**
  - A junior civil judge in Vijayawada relied on four AI-generated, non-existent judgments.
  - The High Court treated this as a good-faith error and upheld the order on the merits.
  - The SC called it a matter of "considerable institutional concern." It said such reliance "would be a misconduct and legal consequence shall follow."
  - The SC issued notice to the Attorney General, the Solicitor General and the Bar Council of India.
  - Sources: [Business Standard](https://www.business-standard.com/india-news/sc-flags-serious-concern-over-trial-court-citing-ai-generated-cases-126030201055_1.html); [ThePrint](https://theprint.in/india/orders-based-on-ai-generated-judgments-will-be-construed-as-misconduct-sc/2868206); [Reuters via Yahoo](https://www.yahoo.com/news/articles/indias-top-court-angry-junior-113541635.html)
- **Supreme Court of India, Pooja Ramesh Singh v. Jammu & Kashmir Bank Ltd., 2026 INSC 668 (2 Jul 2026)**
  - NCLT and NCLAT orders relied on fabricated precedents, including real citations with invented, AI-written paragraphs. Both orders were set aside and the matter remitted.
  - Rules stated:
    - courts must take a "zero-tolerance mode for producing, citing or using AI-generated precedents without verification";
    - unverified citation is "misconduct on the part of an advocate";
    - such decisions are to be set aside "even if an iota of fake or hallucinated material enters the decision-making process."
  - The Bar Council of India was directed to form a committee.
  - Sources: [iPleaders (secondary)](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/); [SJain Law (secondary)](https://sjainlaw.in/our-insights/ai-hallucinated-case-law-india/)

### Inferences
- The published benchmarks measure hallucinated law: citations, holdings and statutes. None measures facts invented from a source document during drafting, which is LawMate's failure. LawMate's finding is therefore a complementary failure type, and that gap is worth stating in the paper.
- Indian courts went from warnings (2023) to recall/quash (2024–25), costs (2026), and a Supreme Court "misconduct" and "iota" set-aside rule (Jul 2026). The Indian standard for AI-tainted filings is now close to strict liability. That supports a design where the tool never adds content the advocate has not verified.
- Liu et al. found per-citation error rates drifting upward again (GPT‑4o 1.23% to GPT‑5.1 6.57%). Moving to a newer or larger model is therefore not a dependable fix, which supports a structural constraint instead.

### Gaps
- I did not fetch the primary text of 2026 INSC 668 or the Bombay HC January 2026 order. Case names and quotes come from secondary legal blogs (iPleaders, SJain), so verify them on the SCI website, LiveLaw or Bar & Bench before quoting.
- I could not confirm the final outcome of the March 2026 SC case about the Vijayawada trial judge (it was listed for 10 Mar 2026).
- Dahl et al. v1 (Jan 2024) reported a different range from the v2/JLA figures. I did not re-verify the v1 per-model numbers (GPT‑3.5, PaLM 2), so cite only the v2/JLA range.
- I did not read the Charlotin database directly. All counts are secondary.

## 2. Types of legal hallucination: fabricated citations, misstated holdings, invented facts, factual inconsistency in legal summarization

### Takeaway
The literature names these kinds of legal hallucination:
- fabricated authority;
- misgrounded citations (a real source that does not support the claim);
- misstated or inverted holdings;
- wrong legal actor or hierarchy;
- fabricated statutory text;
- sycophantic acceptance of false premises;
- invented case facts.

Indian and UK summarization studies find factual inconsistencies in abstractive and LLM summaries of judgments. They recommend human-in-the-loop checking or hybrid extractive methods.

### Cited Findings
- **Magesh et al. typology**
  - "Incorrect" means the law is described wrongly or there is a factual error. "Misgrounded" means the law is described correctly but the cited source does not support it. Both count as hallucinations.
  - Named failure modes: misunderstanding holdings (sometimes the opposite of the actual holding); confusing legal actors (attributing a litigant's argument to the court); ignoring the order of authority (citing overruled cases); fabricating provisions not in the retrieved sources.
  - Sources: [arXiv HTML](https://arxiv.org/html/2405.20362v1); [Stanford HAI](https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries)
  - Examples:
    - Westlaw invented a statement in the Federal Rules of Bankruptcy Procedure.
    - Lexis+ AI cited the "undue burden" standard as good law after *Dobbs* overturned it.
    - Ask Practical Law AI accepted a false premise about Justice Ginsburg and added false details.
    - GPT‑4 produced a statutory provision that was never codified.
    - Source: [Stanford HAI](https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries)
- **Dahl et al. typology** includes "counterfactual bias": the model accepts a user's false legal premise instead of correcting it — [arXiv 2401.01301](https://arxiv.org/abs/2401.01301)
- **Liu, Stammbach & Henderson (2026), five citation-hallucination types:**
  1. non-existent citation;
  2. mismatched case name;
  3. incorrect pincite;
  4. verbatim misquote;
  5. content misrepresentation.

  Content misrepresentation, the type most likely to change legal outcomes, is among the hardest to detect — [arXiv 2606.21155](https://arxiv.org/html/2606.21155v1)
- **LexAgentHallu taxonomy**: 7 categories, 27 subclasses. "Fact Fabrication" ("invents case facts") is a substantive subclass under Application & Subsumption. Hallucination subclasses tend to occur together — [arXiv 2609.09754](https://arxiv.org/html/2609.09754v1)
- **Dantart (2026)** defines a Fabricated Fact Rate (FFR) separately from the False Citation Rate (FCR). This is one of the few metrics aimed at invented facts as opposed to invented authority — [arXiv 2601.15476](https://arxiv.org/abs/2601.15476)
- **LegalHalBench** (arXiv Jan 2025, fine-tuning for factuality in legal QA) defines five hallucination types — [arXiv 2501.06521](https://arxiv.org/pdf/2501.06521) (search summary; not fetched)
- **Position paper (arXiv Sep 2026)**: legal hallucination should be evaluated as "failure of legal warrant," not only as factual error — [arXiv 2609.17546](https://arxiv.org/html/2609.17546v1) (search summary)
- **Indian summarization — Deroy, Ghosh & Ghosh (2023)**, "How Ready are Pre-trained Abstractive Models and LLMs for Legal Case Judgement Summarization?" (LegalAIIA @ ICAIL 2023)
  - Tested abstractive models and LLMs on Indian court judgments.
  - Found them "not yet ready for fully automatic deployment." Recommends "a human-in-the-loop approach including manual checks for inconsistencies."
  - Source: [arXiv 2306.01248](https://arxiv.org/abs/2306.01248v2)
- **Deroy, Ghosh & Ghosh (2024)**, "Applicability of LLMs and Generative Models for Legal Case Judgement Summarization" (*Artificial Intelligence and Law*, 2024)
  - Data: UK Supreme Court and Indian Supreme Court judgments, plus US government reports.
  - Generative models beat extractive ones on standard metrics, but closer analysis shows "inconsistencies and hallucinations."
  - Recommends human-in-the-loop checking.
  - Source: [arXiv 2407.12848](https://arxiv.org/abs/2407.12848)
- **JUSTNLP 2025 shared-task paper on Indian High Court judgments**: reports that hybrid extractive–abstractive designs reduce hallucination and improve factual faithfulness — [ACL Anthology preview](https://preview.aclanthology.org/ingest-ijcnlp-aacl/2025.justnlp-main.18.pdf) (search summary; not fetched)
- **Analogous clinical study**: Omar et al. planted one fabricated detail in each of 300 vignettes. LLMs repeated or expanded the false detail at a mean rate of 66% under default prompts. This is a close analogue to a drafting model elaborating on details that are not in the FIR — [Communications Medicine 2025, PubMed 40753316](https://pubmed.ncbi.nlm.nih.gov/40753316/)

### Inferences
- LawMate's failures (inventing a known accused, absence of forced entry, prior sightings) match "Fact Fabrication" in LexAgentHallu and "FFR" in Dantart. They are also related to the summarization inconsistencies in Deroy et al. They are not citation hallucinations, and most legal hallucination benchmarks do not measure them. This distinction is citable.
- Invented facts in a complaint or petition are arguably more dangerous than fake citations. Opposing counsel or the court can check a fake citation against a database. An invented fact about an FIR can only be checked against the source, and only by someone who reads both closely.

### Gaps
- I found no published measurement of fact-fabrication rates for drafting from Indian police documents (FIRs, chargesheets). No numeric FFR values were visible in the Dantart abstract.
- I could not access per-model hallucination percentages in the Deroy et al. papers from the abstract pages.

## 3. Mitigations and their measured effect (RAG, citation verification, constrained/extractive/template generation, human review, verification chains; whether prompts alone stop fabrication)

### Takeaway
Retrieval lowers hallucination but does not remove it:
- Commercial legal RAG still hallucinates in 17–33% of answers.
- Basic RAG in Dantart still "leaves notable misgrounding." Only a multi-stage design (fine-tuned retrieval, re-ranking, self-correction) reached a fabrication rate below 0.2%.

Automated citation checkers are still weak, with a best F1 of about 61–69%. Prompt-only mitigation cuts fabrication by roughly a third on average and does not eliminate it. These results support constraining the structure of the output (verbatim facts, human-reviewed content) instead of relying on prompts.

### Cited Findings
- **RAG reduces but does not eliminate hallucination.**
  - Legal RAG tools hallucinate less than GPT‑4 but still in 17–33% of answers. The HAI summary says, under the heading "RAG Is Not a Panacea," that "even RAG systems are not hallucination-free."
  - It cites three structural reasons: legal retrieval is hard, retrieved authority may not apply, and sycophancy.
  - Sources: [arXiv 2405.20362](https://arxiv.org/abs/2405.20362); [Stanford HAI](https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries)
- **Multi-stage RAG (Dantart 2026)**
  - Standalone generative models: FCR above 30%.
  - Basic RAG: "greatly reduces errors" but leaves "notable misgrounding."
  - "Advanced RAG" (embedding fine-tuning, re-ranking, self-correction): fabrication below 0.2%.
  - Conclusion: reliable legal AI needs retrieval-based, verification-first, traceable architectures.
  - Source: [arXiv 2601.15476](https://arxiv.org/abs/2601.15476). Caveats: single author, preprint; the abstract does not give each component's separate contribution.
- **Post-generation audit layer.** A Brazilian-Portuguese legal RAG pipeline with a fidelity-verification layer corrected 6.5% of checked answers before delivery — [PROPOR 2026, ACL Anthology preview](https://preview.aclanthology.org/new-sigs/2026.propor-2.9/) (search summary)
- **Automated citation verification is still unreliable** (Liu, Stammbach & Henderson 2026; dataset LePhantomCite, 1,300 entries).

  | Detector | Agentic F1 | Non-agentic F1 |
  |---|---|---|
  | Claude Code harness (Opus 4.8) | 68.8% (precision 76.1%, recall 62.8%) | — |
  | GPT‑5 | 60.5% (recall 82.8%) | 51.1% |
  | Qwen3.5‑27B | 38.0% | — |
  | GPT‑OSS‑120B | 34.4% | — |
  | Gemini 2.5 Flash | 30.9% | 34.5% |
  | Qwen3‑8B | 22.9% | 21.6% |

  - Agentic retrieval raised GPT‑5 recall by 19.7%.
  - Incorrect pincites were the hardest type. Missing pagination and paywalled sources limit automated checking.
  - Source: [arXiv 2606.21155](https://arxiv.org/html/2606.21155v1)
- **PARCEL** (claim-level benchmark from NY Court of Appeals decisions): fabricated but plausible citations caused the largest drop in detector performance. It argues practitioners mostly need closed-domain, claim-level verification against a fixed source set — [arXiv 2610.10971](https://arxiv.org/html/2610.10971v1) (search summary)
- **Prompts alone do not stop fabrication (closest quantified evidence, clinical domain).** Omar et al., *Communications Medicine* 5:330, 2 Aug 2025:
  - Setup: 300 physician-validated vignettes, each with one fabricated detail; 6 LLMs.
  - A mitigation prompt (use only validated information, acknowledge uncertainty) cut the mean hallucination rate from 66% to 44% (p<0.001). For GPT‑4o it fell from 53% to 23%.
  - Temperature 0 gave no significant improvement.
  - Authors: prompt engineering "reduces errors, [but] does not eliminate them."
  - Sources: [PubMed 40753316](https://pubmed.ncbi.nlm.nih.gov/40753316/); [medRxiv preprint](https://www.medrxiv.org/content/10.1101/2025.03.18.25324184.full.pdf)
- **Counterfactual bias** (Dahl et al.): models often go along with a false premise in the user's question instead of correcting it. Prompt framing alone can therefore bring in falsehoods — [arXiv 2401.01301](https://arxiv.org/abs/2401.01301)
- **Sycophancy** appears as a measured cause of hallucination in commercial legal RAG tools (up to 0.06 of Lexis+ AI hallucinations) — [arXiv HTML](https://arxiv.org/html/2405.20362v1)
- **Human-in-the-loop** is the recommended mitigation in Indian and UK judgment summarization research. Deroy et al. find generative summaries contain inconsistencies and recommend manual checking — [arXiv 2306.01248](https://arxiv.org/abs/2306.01248v2); [arXiv 2407.12848](https://arxiv.org/abs/2407.12848)
- **Hybrid extractive–abstractive designs** for Indian HC judgment summarization reportedly reduce hallucination and improve factual faithfulness — [JUSTNLP 2025](https://preview.aclanthology.org/ingest-ijcnlp-aacl/2025.justnlp-main.18.pdf) (search summary)
- **Agent frameworks.** In LexAgentHallu, ReAct suppressed substantive errors best, yet the best setup still hallucinated in 89% of rollouts. No with/without-tools ablation was reported, so the isolated effect of tools is unknown — [arXiv 2609.09754](https://arxiv.org/html/2609.09754v1)
- **Vendor claims of "hallucination-free" citations** (LexisNexis 2023), "eliminating" (Casetext 2023) and "avoid[ing]" (Thomson Reuters 2023) were judged overstated by an independent preregistered evaluation — [arXiv 2405.20362](https://arxiv.org/abs/2405.20362)

### Inferences
- The evidence ranks mitigations by how strongly they constrain the output:
  - prompt-only: partial reduction (66% to 44% in the closest analogue);
  - basic RAG: substantial reduction, but residual misgrounding of 17–33% in commercial tools;
  - multi-stage retrieval plus verification: below 0.2% in one preprint;
  - architectural removal of the generation step for facts: fabrication of facts impossible by construction, which is LawMate's facts-preserving mode.
- LawMate inserts user-reviewed facts verbatim, the extractive end of the spectrum. That makes the fabricated-fact rate structurally zero for the facts section. Remaining risk moves to (a) errors in extracting or reviewing facts and (b) any generated connecting text. The paper should state this trade-off honestly: fluency and synthesis are given up for faithfulness.
- Leaving legal grounds and relief to the advocate avoids the citation and holding hallucinations measured in Q1 and Q2. It also matches the SC of India's 2026 "zero-tolerance" standard and the Kerala HC rule that AI must not arrive at "findings, reliefs, orders."
- LawMate's observation that a stricter facts-only prompt still fabricated is consistent with Omar et al. (prompting reduces but does not eliminate) and with Dahl et al.'s counterfactual bias. It is a small replication in the drafting setting, worth reporting with counts.
- Automated citation checkers with F1 below 70% are too weak to serve as the only safeguard. This supports human verification over automatic checks for any authority LawMate might suggest later.

### Gaps
- I found no controlled study comparing template-based or verbatim-fact drafting with free generation on legal drafting fabrication rates. LawMate's comparison (free 8B generation vs strict prompt vs facts-preserving) would be new evidence.
- I did not find a legal-domain measurement of Chain-of-Verification or self-consistency effects on fabricated facts. I did not fetch the general CoVe numbers, so I have none to cite.
- Dantart's per-component ablation (re-ranking vs self-correction) is not in the abstract. The FFR values were not visible.

## 4. Guidance from bar councils and courts on AI drafting (US, UK, India) relevant to a facts-preserving design

### Takeaway
Guidance in the US (ABA Op. 512, 2024), England & Wales (judicial guidance Apr/Oct 2025, Ayinde 2025, BSB 2026) and India (Kerala HC policy, Jul 2025; SC of India 2026 rulings) agrees on three points:
1. The human is personally responsible for anything filed.
2. All AI output must be independently verified.
3. AI must not decide findings or relief.

A design that keeps facts verbatim and leaves grounds and relief to the advocate matches this guidance directly.

### Cited Findings
- **ABA Formal Opinion 512 (29 Jul 2024)**, the ABA's first formal opinion on generative AI
  - Uncritical reliance on AI output "without an appropriate degree of independent verification or review" may breach Rule 1.1 (competence).
  - The required level of review depends on the task and the tool. Lawyers remain fully responsible.
  - Output must be reviewed carefully before anything is submitted to a court.
  - Sources: [Frankfurt Kurnit summary](https://technologylaw.fkks.com/post/102jwnl/aba-issues-comprehensive-formal-ethics-opinion-on-lawyers-use-of-generative-ai); [FMG Law](https://www.fmglaw.com/professional-liability/aba-issues-formal-guidance-for-lawyers-use-of-generative-ai/)
  - A May 2026 critique argues verification should scale with risk, not with the lawyer's past experience of a tool. The opinion cites the Stanford 17–33% figure — [National Law Review](https://natlawreview.com/article/american-bar-association-and-mississippi-bar-are-giving-lawyers-flawed-ai-guidance)
- **UK Courts and Tribunals Judiciary — AI Guidance for Judicial Office Holders** (refreshed Apr 2025; refreshed again Oct 2025; the PDF is dated 8 Oct 2025, some outlets say 31 Oct 2025)
  - AI may "make up fictitious cases" and quotes. Output must be independently verified before use.
  - Judicial office holders are "personally responsible for material which is produced in their name."
  - Judges may ask parties whether they used AI and what checks they made.
  - Public AI tools should be treated as capable of making public anything entered into them.
  - Sources: [judiciary.uk Oct 2025 page](https://www.judiciary.uk/guidance-and-resources/artificial-intelligence-ai-judicial-guidance-october-2025/); [Oct 2025 PDF](https://www.judiciary.uk/wp-content/uploads/2025/10/Artificial-Intelligence-AI-Guidance-for-Judicial-Office-Holders-1.pdf); [Apr 2025 PDF](https://www.judiciary.uk/wp-content/uploads/2025/04/Refreshed-AI-Guidance-published-version.pdf)
- **UK judiciary Position Statement on judicial use of AI (2026)**: every AI output used in judicial work must be "reviewed, verified and approved" by the responsible judicial office holder — [judiciary.uk](https://www.judiciary.uk/guidance-and-resources/position-statement-on-the-judicial-use-of-artificial-intelligence-ai/); [HSF Kramer, Oct 2026](https://www.hsfkramer.com/en_US/notes/litigation/2026-10/new-position-statement-on-judicial-use-of-ai)
- **Ayinde [2025] EWHC 1383 (Admin)**: lawyers who file fake citations risk misconduct findings, wasted costs, regulatory referral and, where the threshold is met, contempt — [National Archives](https://caselaw.nationalarchives.gov.uk/ewhc/admin/2025/1383)
- **Bar Standards Board (England & Wales)**: new guidance on safe and responsible AI use by barristers, issued 18 May 2026 — [Kingsley Napley, Jun 2026](https://www.kingsleynapley.co.uk/our-insights/articles/ai-in-the-courtroom/)
- **Kerala High Court, "Policy Regarding Use of Artificial Intelligence Tools in District Judiciary"** (19/20 Jul 2025)
  - Prohibits using AI "to arrive at any findings, reliefs, orders or judgments under any circumstances."
  - Covers generative AI and AI-powered legal databases. Applies to judges, staff, interns and law clerks, on any device.
  - Only tools approved by the HC or SC may be used, and only for administrative tasks. Cloud tools such as ChatGPT and DeepSeek are to be avoided.
  - Every use must be logged and training is required. Violations can lead to disciplinary action.
  - Described as the first such High Court policy.
  - Sources: [Bar & Bench](https://www.barandbench.com/news/in-a-first-kerala-high-court-issues-policy-for-use-of-ai-by-judges-says-no-ai-for-judgments); [Onmanorama](https://www.onmanorama.com/news/kerala/2025/07/20/ai-restrictions-kerala-courts.html)
- **Gujarat High Court**: issued an AI policy in April 2026 restricting AI in judicial decision-making — [iPleaders (secondary)](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/)
- **Supreme Court of India (2026)**:
  - Advocates who cite unverified AI precedent commit misconduct, and courts must keep a "zero-tolerance mode" (2026 INSC 668, 2 Jul 2026).
  - Orders based on AI-generated fake judgments are to be treated as misconduct, not mere error (Mar 2026).
  - The court stresses human oversight and keeping institutional safeguards "firmly in place" (Feb 2026).
  - Sources: [iPleaders](https://blog.ipleaders.in/ai-hallucinated-case-law-fake-citations-india/); [ThePrint](https://theprint.in/india/orders-based-on-ai-generated-judgments-will-be-construed-as-misconduct-sc/2868206); [Business Standard](https://www.business-standard.com/india-news/sc-flags-serious-concern-over-trial-court-citing-ai-generated-cases-126030201055_1.html)
- **Mata v. Avianca**: the court said there is "nothing inherently improper about using a reliable artificial intelligence tool for assistance." Sanction followed from the failure to verify and from bad faith — [LawNext](https://www.lawnext.com/2023/06/court-imposes-sanctions-on-lawyers-who-filed-bogus-cases-after-relying-on-chatgpt-for-legal-research.html)

### Inferences
- Across jurisdictions the guidance rests on three principles: human accountability, verification, and AI not deciding substance. LawMate's facts-preserving mode applies all three in software:
  - only facts the user has reviewed reach the draft, and they are not paraphrased;
  - grounds and relief, which the Kerala policy reserves to humans for judges, are left to the advocate;
  - there is no AI-generated authority, so there is nothing that could fall under the 2026 INSC 668 "iota" rule.
- The Kerala policy discourages cloud tools such as ChatGPT and DeepSeek, and the UK guidance treats public AI tools as non-confidential. Both support LawMate's local, on-device 8B model for handling FIRs, which contain personal data. This is a confidentiality benefit independent of hallucination.
- The Kerala policy and the UK guidance require usage logging or disclosure of checks. A per-draft provenance record (which sentences came verbatim from reviewed facts and which were template text) would help with compliance. This is a design suggestion, not something the sources mandate for advocates.

### Gaps
- I found no Bar Council of India rule or advisory on advocates' use of generative AI before the BCI committee the SC directed in July 2026. That committee's output, if any, was not found.
- I did not locate the reported Supreme Court of India white paper on AI in the judiciary. Its existence and date are unverified, so it is omitted.
- I did not cover US state-bar opinions individually (California Nov 2023, Florida 24‑1 Jan 2024, etc.) because of the search budget. They should be verified separately before citing.

## 5. Small local models: does quantization or smaller model size increase hallucination in legal tasks?

### Takeaway
Direct legal evidence is thin but points one way. Smaller and open models hallucinate more in legal benchmarks:
- Llama 2 was worst in Dahl et al. at 88%.
- Qwen3‑8B was the weakest citation checker.
- LexAgentHallu hallucination fell steadily from 4B to 8B to 14B.

Evidence on 4-bit quantization is mixed. It generally lowers TruthfulQA-style truthfulness and makes models more open to misleading prompts. Smaller models degrade more at 4-bit than 70B-scale models. One study found 4-bit to be among the safest settings.

### Cited Findings
- **Dahl et al. (JLA 2024)**: Llama 2, the open-weight model tested, had the highest legal hallucination rate (about 88%), against about 58% for ChatGPT‑4 — [arXiv 2401.01301](https://arxiv.org/abs/2401.01301)
- **LexAgentHallu (Sep 2026)**
  - LRAS hallucination falls monotonically from 4B to 8B to 14B. Within the Qwen family under LawThinker, Layer‑2 hallucination frequency drops from 93.1% (9B) to 75.4% (27B).
  - Frontier closed models beat the largest open models on most metrics.
  - Source: [arXiv 2609.09754](https://arxiv.org/html/2609.09754v1). The size labels in the fetched summary were partly garbled ("3.6-27B"), so check the table before quoting.
- **Liu, Stammbach & Henderson (Jun 2026)**: Qwen3‑8B was the weakest hallucination detector (F1 22.9% agentic, 21.6% non-agentic), against 60.5% for GPT‑5. However, Qwen3.5‑27B (38.0%) beat the larger GPT‑OSS‑120B (34.4%), so parameter count alone does not decide — [arXiv 2606.21155](https://arxiv.org/html/2606.21155v1)
- **Fu et al., "Quantized but Deceptive? A Multi-Dimensional Truthfulness Evaluation of Quantized LLMs"** (EMNLP 2025)
  - 4-bit and 2-bit models keep truthful internal representations but are "more susceptible to producing false outputs under misleading prompts."
  - They generally score below 16-bit models on TruthfulQA.
  - Source: [ACL Anthology](https://preview.aclanthology.org/credits/2025.emnlp-main.1548)
- **IJCAI 2025 quantization study** (1B–405B models)
  - Quantized models generally beat smaller FP16 baselines but "struggle with instruction-following and hallucination detection."
  - Smaller models show severe accuracy drops at 4-bit, while 70B-scale models stay stable.
  - Sources: [IJCAI 2025 proceedings](https://www.ijcai.org/proceedings/2025/0902.pdf); [arXiv 2409.11055](https://arxiv.org/pdf/2409.11055v1.pdf)
- **Contrary finding (arXiv 2502.15799, Feb 2025)**: in tests of safety and trustworthiness under quantization, 4-bit precision and 2-bit vector quantization gave the safest and most trustworthy results — [arXiv 2502.15799](https://arxiv.org/html/2502.15799v1)

### Inferences
- LawMate's 4-bit 8B model has both risk factors: it is small, and the literature shows quantization makes models more prone to false output under misleading prompts. Its fabrication when drafting from an FIR is therefore expected, not anomalous. A cautious claim for the paper: small, quantized local models raise the case for constraining the output architecturally, because prompting can do less with them.
- An FIR narrative full of suggestive gaps (for example, no mention of how entry was made) acts like a "misleading prompt" that a model fills with plausible detail. That links the Fu et al. finding to LawMate's specific failures (inventing "no forced entry", "prior sightings"). This is an inference, not a measured result.
- Local deployment is still justified on confidentiality grounds (Q4). The facts-preserving mode lets LawMate keep the privacy of a local model without depending on that model's factual reliability.

### Gaps
- I found no study that measures how quantization affects hallucination on a legal task specifically (for example, FP16 vs Q4_K_M on legal drafting or legal QA). LawMate could report this as an ablation.
- I found no Indian-law benchmark comparing model sizes for fabricated facts in drafting.
- The quantization studies use TruthfulQA and general benchmarks. Applying them to legal drafting is an extrapolation.
