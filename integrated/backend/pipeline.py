"""End-to-end FIR -> similar FIRs -> weighted sections -> similar judgments.

Stage 1  Extract statutory sections, acts and facts from an incoming FIR.
Stage 2  Retrieve the K most similar FIRs from the FIR corpus.
Stage 3  Weight each statutory section by how often it recurs across those K.
Stage 4  Query the judgment corpus with those weighted sections plus the FIR's
         own facts, and return ranked judgments.

Both corpora are embedded with multilingual-e5-large, which is what lets a Kannada
FIR retrieve English judgments: measured at 5.98x over random on statutory overlap,
against 4.08x for the case module's own English-only BGE index.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from dataclasses import dataclass, field, asdict
from pathlib import Path

import faiss
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

from hybrid_retrieval import citation_provisions, rank_candidates

from judgment_text import classify, excerpt, reading_view

ROOT = Path(__file__).resolve().parents[2]
FIR_DIR = ROOT / "fir_retrieval" / "fir_retrieval"
BRIDGE = ROOT / "integrated" / "artifacts"
# Full judgment texts. The bridge metadata carries only the corpus's precomputed facts
# segment, which is a form field or court header for about one judgment in five.
# case_corpus.pkl = the case module's train split + the CJPE judgments selected for the
# FIRs' gaps (built by integrated/build_case_corpus.py); doc_ids are unchanged for ILPCSR.
CASE_TEXTS = BRIDGE / "case_corpus.pkl"

MODEL_NAME = "intfloat/multilingual-e5-large"
DEFAULT_FIR_K = 5
DEFAULT_CASE_K = 10
DEFAULT_ALPHA = 0.5          # semantic weight; (1 - alpha) goes to weighted sections
CANDIDATE_POOL = 200


# ─────────────────────────────────────────────────────────────────────────────
# Statutory parsing
# ─────────────────────────────────────────────────────────────────────────────
def normalise_section(token: str) -> str:
    """Bring an FIR section token into the judgment corpus's notation.

    Two different parenthesised forms occur and they must be treated differently:

    - **letter** sub-sections are part of the section's identity — the judgment
      corpus writes 304A, 498A, 66D, so '304(A)' -> '304A'. 61 mentions of 304(A)
      alone fail to join without this.
    - **numeric** sub-sections are a subdivision of one section — '318(4)' means
      sub-section 4 of section 318, and the judgment corpus cites the section, not
      the sub-section, so the parenthetical is dropped: '318(4)' -> '318'.

    Collapsing the numeric form the way the letter form is collapsed is actively
    harmful: '32(3)' would become '323', silently matching IPC 323 (voluntarily
    causing hurt), an unrelated offence. 720 mentions in the FIR corpus are
    affected.
    """
    t = str(token).upper().strip()
    t = re.sub(r"\(\s*\d+\s*\)", "", t)          # numeric sub-section: drop it
    t = re.sub(r"\(\s*([A-Z])\s*\)", r"\1", t)   # letter sub-section: merge it
    t = re.sub(r"[^0-9A-Z]", "", t)
    return t


# ── BNS 2023 → IPC 1860 ──────────────────────────────────────────────────────
# 23% of FIRs in this corpus are charged under the Bharatiya Nyaya Sanhita, which
# replaced the IPC in July 2024. The judgment corpus is entirely pre-BNS, and the
# two numbering schemes are unrelated: BNS 125 is not IPC 125. Matching on the bare
# number would manufacture false hits, so BNS sections are translated to their IPC
# equivalents here and any section with no entry is excluded from section matching
# (the semantic channel still retrieves for it).
#
# NOTE: this table covers the common offences in this corpus and SHOULD BE VERIFIED
# BY A LEGALLY QUALIFIED REVIEWER before any result depending on it is published.
BNS_TO_IPC: dict[str, list[str]] = {
    "103": ["302"],          # murder
    "105": ["304"],          # culpable homicide not amounting to murder
    "106": ["304A"],         # death by negligence
    "115": ["323"],          # voluntarily causing hurt
    "117": ["325"],          # grievous hurt
    "118": ["324", "326"],   # hurt by dangerous weapon
    "126": ["341"],          # wrongful restraint
    "127": ["342"],          # wrongful confinement
    "296": ["294"],          # obscene acts
    "303": ["379"],          # theft
    "309": ["392"],          # robbery
    "310": ["395"],          # dacoity
    "316": ["406"],          # criminal breach of trust
    "318": ["420"],          # cheating
    "324": ["427"],          # mischief
    # Sub-sections are dropped before lookup, so each entry covers the whole section.
    "329": ["447", "448"],   # criminal trespass 329(3); house-trespass 329(4)
    # Punishment for lurking house-trespass / house-breaking (by day or night, to commit
    # an offence) = IPC 453-460; the four common ones. Was ["448"], which is BNS 329(4).
    "331": ["453", "454", "456", "457"],
    "351": ["506"],          # criminal intimidation
    "352": ["504"],          # intentional insult
    "356": ["499", "500"],   # defamation
    "61": ["120B"],          # criminal conspiracy
    "62": ["511"],           # attempt
    "64": ["376"],           # rape
    "74": ["354"],           # assault to outrage modesty
    "75": ["354A"],          # sexual harassment
    "76": ["354B"],          # assault to disrobe
    "78": ["354D"],          # stalking
    "79": ["509"],           # word or gesture insulting modesty
    "80": ["304B"],          # dowry death
    "85": ["498A"],          # cruelty by husband or relatives
    "137": ["363"],          # kidnapping
    "140": ["364"],          # kidnapping for ransom
    "281": ["279"],          # rash driving
    "3": ["34"],             # common intention (BNS 3(5))
    # Frequent in the FIR corpus but missing above; without an entry the FIR gets no
    # section matching at all for that charge. FIR counts in brackets.
    "125A": ["337"],         # hurt by an act endangering life, 125(a)  [77]
    "125B": ["338"],         # grievous hurt by such an act, 125(b)     [18]
    "125": ["336"],          # act endangering life or personal safety
    "109": ["307"],          # attempt to murder                        [16]
    "189": ["143"],          # unlawful assembly                        [13]
    "190": ["149"],          # offence in prosecution of common object  [15]
    "191": ["147", "148"],   # rioting; 191(3) armed                     [18]
    "194": ["160"],          # affray
    "196": ["153A"],         # promoting enmity between groups
    "132": ["353"],          # assault to deter a public servant
    "305": ["380"],          # theft in a dwelling house                [25]
    "319": ["419"],          # cheating by personation                  [20]
    "336": ["465"],          # forgery                                  [12]
    "340": ["471"],          # using a forged document as genuine
    "353": ["505"],          # statements conducing to public mischief
}


_ACT_BLOCK_RE = re.compile(r"([A-Za-z][^:\[\]{}]*?)\s*:\s*\{([^}]*)\}")

# Section markers that actually occur in Kannada FIR bodies. 'ಕಲಂ' is the common
# one; it appears in ~28% of FIRs, but where it appears the digits following it
# match the labelled sections exactly.
_KANNADA_SECTION_RE = re.compile(r"(?:ಕಲಂ|ಸೆಕ್ಷನ್|ಐಪಿಸಿ|IPC|BNS)[:\s\-]*([0-9][0-9,\s/\(\)A-Za-z\.]{0,60})")

_ACT_ALIASES = [
    ("NI Act", r"negotiable instruments|\bni\s*act\b"),
    ("IPC", r"indian penal code|\bipc\b|ಐಪಿಸಿ"),
    ("BNS", r"bharatiya nyaya sanhita|\bbns\b"),
    ("CrPC", r"code of criminal procedure|criminal procedure code|\bcrpc\b"),
    ("Arms Act", r"arms act"),
    ("NDPS Act", r"narcotic drugs|\bndps\b"),
    ("POCSO Act", r"protection of children|\bpocso\b"),
    ("Motor Vehicles Act", r"motor vehicles act"),
    ("IT Act", r"information technology act"),
    ("Karnataka Police Act", r"karnataka police act"),
    ("Karnataka Excise Act", r"karnataka excise act"),
    ("Dowry Prohibition Act", r"dowry prohibition"),
]

# Junk tokens the upstream FIR parser emits; excluding them keeps the weighting clean.
_SECTION_BLOCKLIST = {"00MP", ""}


def parse_acts_and_sections(blob: str) -> tuple[dict[str, list[str]], set[str]]:
    """Parse the structured '[Act:{s1,s2}, Act2:{s3}]' field into {act: [sections]}
    plus the flat set of IPC/BNS sections used downstream."""
    by_act: dict[str, list[str]] = {}
    if not isinstance(blob, str):
        return by_act, set()
    for act_raw, secs_raw in _ACT_BLOCK_RE.findall(blob):
        act = act_raw.strip().strip(",[ ")
        canon = act
        for name, pat in _ACT_ALIASES:
            if re.search(pat, act, re.IGNORECASE):
                canon = name
                break
        secs = [normalise_section(s) for s in secs_raw.split(",")]
        secs = [s for s in secs if s and s not in _SECTION_BLOCKLIST]
        if secs:
            by_act.setdefault(canon, []).extend(secs)

    # Sections usable against a pre-BNS judgment corpus: IPC as-is, BNS translated.
    penal = set(by_act.get("IPC", []))
    for s in by_act.get("BNS", []):
        penal |= set(BNS_TO_IPC.get(s, []))
    return {k: sorted(set(v)) for k, v in by_act.items()}, penal


def sections_from_text(text: str) -> set[str]:
    """Best-effort section recovery from an FIR body with no structured field.
    High precision, low recall: only ~28% of FIRs carry a usable marker."""
    out: set[str] = set()
    if not isinstance(text, str):
        return out
    for m in _KANNADA_SECTION_RE.finditer(text):
        for tok in re.split(r"[,\s/]+", m.group(1)):
            tok = tok.strip(" .")
            if not tok or not tok[0].isdigit():
                continue
            n = normalise_section(tok)
            # Penal sections are 1-3 digits plus an optional letter; longer runs are
            # survey numbers, dates and case numbers, which are dense in FIR text.
            if n and n not in _SECTION_BLOCKLIST and re.fullmatch(r"\d{1,3}[A-Z]?", n):
                out.update(BNS_TO_IPC.get(n, [])) if m.group(0).upper().startswith("BNS") else out.add(n)
    return out


_DATE_RE = re.compile(r"\b(\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4})\b")
_CRIME_NO_RE = re.compile(r"\b(\d{1,4}\s*/\s*\d{2,4})\b")
_TIME_RE = re.compile(r"\b(\d{1,2}[-:.]\d{2})\s*(?:ಗಂಟೆ|hrs|AM|PM)?", re.IGNORECASE)


def extract_metadata(text: str) -> dict:
    """Dates, crime numbers and times mentioned in the FIR body — the incidental
    detail an investigating officer would want echoed back for confirmation."""
    if not isinstance(text, str):
        return {}
    return {
        "dates": sorted(set(_DATE_RE.findall(text)))[:8],
        "crime_numbers": sorted(set(_CRIME_NO_RE.findall(text)))[:6],
        "times": sorted(set(t for t in _TIME_RE.findall(text)))[:6],
    }


def summarise_facts(text: str, limit: int = 1200) -> str:
    """The narrative passed downstream. FIR bodies are already narrative, so this
    only normalises whitespace and truncates on a word boundary."""
    if not isinstance(text, str):
        return ""
    clean = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", text)).strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rsplit(" ", 1)[0] + " …"


# ─────────────────────────────────────────────────────────────────────────────
# Data structures
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class ExtractedFIR:
    facts: str
    sections: list[str]
    section_source: str                       # declared | text | inferred
    acts: dict[str, list[str]] = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)
    char_count: int = 0
    # BNS sections translated to their IPC equivalents, shown so the substitution
    # is visible rather than silent, plus any BNS section with no mapping.
    bns_translated: dict[str, list[str]] = field(default_factory=dict)
    bns_unmapped: list[str] = field(default_factory=list)


@dataclass
class WeightedSection:
    section: str
    count: int
    weight: float
    from_firs: list[str]


# ─────────────────────────────────────────────────────────────────────────────
# Engine
# ─────────────────────────────────────────────────────────────────────────────
class IntegratedPipeline:
    def __init__(self) -> None:
        self.device = "mps" if torch.backends.mps.is_available() else (
            "cuda" if torch.cuda.is_available() else "cpu")
        self.model = SentenceTransformer(MODEL_NAME, device=self.device)

        self.fir_index = faiss.read_index(str(FIR_DIR / "model" / "train_faiss.index"))
        self.fir_meta = pd.read_csv(FIR_DIR / "model" / "train_meta.csv")
        self.fir_meta["_penal"] = [
            parse_acts_and_sections(s)[1] for s in self.fir_meta["acts_and_sections"]
        ]

        self.case_index = faiss.read_index(str(BRIDGE / "case_me5.index"))
        self.case_meta = pd.read_json(BRIDGE / "case_meta.json")
        self.case_meta["_secs"] = [
            {normalise_section(x) for x in row} for row in self.case_meta["sections"]
        ]
        self.case_matrix = np.load(BRIDGE / "case_me5_matrix.npy", mmap_mode="r")
        if self.case_matrix.shape != (len(self.case_meta), self.case_index.d):
            raise ValueError("Judgment matrix and metadata shape mismatch")
        if not np.allclose(self.case_index.reconstruct_n(0, self.case_index.ntotal),
                           self.case_matrix, rtol=1e-5, atol=1e-6):
            raise ValueError("Judgment matrix rows differ from FAISS index")
        if not np.allclose(np.linalg.norm(self.case_matrix, axis=1), 1.0, atol=1e-4):
            raise ValueError("Judgment vectors must be normalized for cosine search")
        if len(self.fir_meta) != self.fir_index.ntotal or len(self.case_meta) != self.case_index.ntotal:
            raise ValueError("Index and metadata count mismatch")
        if self.case_meta["doc_id"].duplicated().any():
            raise ValueError("Duplicate judgment identifiers")
        self._case_pos = {str(d): i for i, d in enumerate(self.case_meta["doc_id"])}
        corpus = pd.read_pickle(CASE_TEXTS)
        self.case_text = dict(zip(corpus["doc_id"].astype(str), corpus["text"].fillna("").astype(str)))

        # The IL-PCSR text masks citations as [SECTION]/[ACT]. Its paired
        # citation metadata survives in the full corpus, not bridge metadata.
        paired = {}
        for record in corpus.to_dict("records"):
            provisions = citation_provisions(str(record.get("acts_sections", "")))
            section_map = record.get("section_act_map", {})
            if isinstance(section_map, dict):
                for section, act in section_map.items():
                    if not isinstance(act, str) or not act:
                        continue
                    canon = act
                    for name, pattern in _ACT_ALIASES:
                        if re.search(pattern, act, re.IGNORECASE):
                            canon = name
                            break
                    provisions.add(f"{canon}:{normalise_section(section)}")
            paired[str(record["doc_id"])] = provisions
        self.case_provisions = [paired.get(str(d), set()) |
                                citation_provisions(self.case_text.get(str(d), ""))
                                for d in self.case_meta["doc_id"]]

    # -- embedding ---------------------------------------------------------
    def embed(self, texts: list[str], prefix: str) -> np.ndarray:
        vecs = self.model.encode([f"{prefix}: {t}" for t in texts],
                                 normalize_embeddings=True, convert_to_numpy=True,
                                 show_progress_bar=False)
        return vecs.astype(np.float32)

    # -- stage 1 -----------------------------------------------------------
    def extract(self, text: str, acts_and_sections: str | None = None) -> ExtractedFIR:
        by_act, penal = ({}, set())
        source = "inferred"
        if acts_and_sections:
            by_act, penal = parse_acts_and_sections(acts_and_sections)
            if by_act:
                source = "declared"
        if not by_act and acts_and_sections is None:
            penal = sections_from_text(text)
            if penal:
                source = "text"
        translated = {s: BNS_TO_IPC[s] for s in by_act.get("BNS", []) if s in BNS_TO_IPC}
        unmapped = [s for s in by_act.get("BNS", []) if s not in BNS_TO_IPC]
        return ExtractedFIR(
            facts=summarise_facts(text),
            sections=sorted(penal),
            section_source=source,
            acts=by_act,
            metadata=extract_metadata(text),
            char_count=len(text or ""),
            bns_translated=translated,
            bns_unmapped=sorted(unmapped),
        )

    # -- stage 2 -----------------------------------------------------------
    def similar_firs(self, text: str, k: int = DEFAULT_FIR_K) -> list[dict]:
        q = self.embed([text[:2000]], "query")
        scores, ids = self.fir_index.search(q, k)
        out = []
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue
            row = self.fir_meta.iloc[int(idx)]
            out.append({
                "fir_id": str(row.get("fir_id", idx)),
                # FIR ids repeat across districts, so the index row is the reliable handle.
                "row": int(idx),
                "similarity": round(float(score), 4),
                "sections": sorted(row["_penal"]),
                "district": str(row.get("district", "") or ""),
                "police_station": str(row.get("police_station", "") or ""),
                "date": str(row.get("date", "") or ""),
                "acts_and_sections": str(row.get("acts_and_sections", "") or ""),
                "text": summarise_facts(str(row.get("kannada_text", "")), 600),
            })
        return out

    # -- stage 3 -----------------------------------------------------------
    @staticmethod
    def weight_sections(firs: list[dict]) -> list[WeightedSection]:
        """Weight a section by how many of the retrieved FIRs cite it. A section
        appearing in 4 of 5 neighbours is a stronger signal about this incident
        than one appearing in a single neighbour."""
        if not firs:
            return []
        counts: Counter = Counter()
        origin: dict[str, list[str]] = {}
        for f in firs:
            for s in f["sections"]:
                counts[s] += 1
                origin.setdefault(s, []).append(f["fir_id"])
        k = len(firs)
        return sorted(
            (WeightedSection(section=s, count=c, weight=round(c / k, 4),
                             from_firs=origin[s]) for s, c in counts.items()),
            key=lambda w: (-w.weight, w.section),
        )

    # -- stage 4 -----------------------------------------------------------
    def similar_cases(self, weighted: list[WeightedSection], query_text: str,
                      k: int = DEFAULT_CASE_K, alpha: float = DEFAULT_ALPHA,
                      retrieval_mode: str = "legacy", acts: dict | None = None) -> list[dict]:
        """Rank judgments by alpha * semantic + (1 - alpha) * weighted-section coverage.

        Section coverage is the share of the query's *weight mass* a judgment
        accounts for, so matching a section that recurred across the neighbourhood
        counts for more than matching an incidental one."""
        wmap = {w.section: w.weight for w in weighted}
        total_w = sum(wmap.values()) or 1.0

        q = self.embed([query_text[:2000]], "query")
        n_pool = min(CANDIDATE_POOL, self.case_index.ntotal)
        sims, ids = self.case_index.search(q, n_pool)
        sims, ids = sims[0], ids[0]

        rows = []
        for sim, idx in zip(sims, ids):
            if idx < 0:
                continue
            secs = self.case_meta["_secs"].iloc[int(idx)]
            matched = sorted(secs & wmap.keys())
            rows.append({
                "pos": int(idx),
                "semantic": float(sim),
                "section_score": sum(wmap[s] for s in matched) / total_w,
                "matched": matched,
            })
        if not rows:
            return []

        def norm(vals):
            lo, hi = min(vals), max(vals)
            return [0.0] * len(vals) if hi - lo < 1e-12 else [(v - lo) / (hi - lo) for v in vals]

        sem_n = norm([r["semantic"] for r in rows])
        sec_n = norm([r["section_score"] for r in rows])
        for r, s, c in zip(rows, sem_n, sec_n):
            r["score"] = alpha * s + (1 - alpha) * c
        rows.sort(key=lambda r: -r["score"])

        if retrieval_mode == "hybrid_v2":
            acts = acts or {}
            special_only = bool(acts) and not ({"IPC", "BNS"} & acts.keys())
            weights = {f"IPC:{w.section}": w.weight * (0.2 if special_only else 1.0)
                       for w in weighted}
            for act, sections in acts.items():
                if act not in {"IPC", "BNS"}:
                    weights.update({f"{act}:{s}": 1.0 for s in sections})
            rows = rank_candidates(self.case_matrix @ q[0], self.case_provisions,
                                   weights, CANDIDATE_POOL, alpha)
        elif retrieval_mode != "legacy":
            raise ValueError("Unknown retrieval mode")
        self.last_candidate_ids = [str(self.case_meta.iloc[r["pos"]]["doc_id"]) for r in rows]
        out = []
        for rank, r in enumerate(rows[:k], start=1):
            m = self.case_meta.iloc[r["pos"]]
            doc_id, title = str(m["doc_id"]), str(m["title"])
            full = self.case_text.get(doc_id, "")
            passage = excerpt(full, title) if full else summarise_facts(str(m["facts"]), 900)
            out.append({
                "rank": rank,
                "doc_id": doc_id,
                "title": title,
                "kind": classify(full, title),
                "score": round(r["score"], 4),
                "semantic_similarity": round(r["semantic"], 4),
                "section_coverage": round(r["section_score"], 4),
                "matched_sections": r["matched"],
                "matched_provisions": r.get("matched_provisions", []),
                "candidate_source": r.get("candidate_source", "facts"),
                "retrieval_mode": retrieval_mode,
                "sections": list(m["sections"]),
                "acts": list(m["acts"]),
                "excerpt": passage,
                "facts": passage,          # older name, kept for existing callers
            })
        return out

    def judgment(self, doc_id: str) -> dict | None:
        """One judgment in full, cleaned for reading."""
        pos = self._case_pos.get(str(doc_id))
        if pos is None:
            return None
        m = self.case_meta.iloc[pos]
        title = str(m["title"])
        return {
            "doc_id": str(doc_id),
            "title": title,
            "sections": list(m["sections"]),
            "acts": list(m["acts"]),
            **reading_view(self.case_text.get(str(doc_id), ""), title),
        }

    # -- orchestration -----------------------------------------------------
    def run(self, text: str, acts_and_sections: str | None = None,
            fir_k: int = DEFAULT_FIR_K, case_k: int = DEFAULT_CASE_K,
            alpha: float = DEFAULT_ALPHA, retrieval_mode: str | None = None) -> dict:
        retrieval_mode = retrieval_mode or os.environ.get("LAWMATE_RETRIEVAL_MODE", "legacy")
        if retrieval_mode not in {"legacy", "hybrid_v2"}:
            raise ValueError("Unknown retrieval mode")
        extracted = self.extract(text, acts_and_sections)
        firs = self.similar_firs(text, fir_k)
        weighted = self.weight_sections(firs)

        # The declared/extracted sections of the FIR itself are folded in at full
        # weight: they are direct evidence about this incident, not an inference
        # from its neighbourhood.
        if extracted.sections:
            existing = {w.section for w in weighted}
            for s in extracted.sections:
                if s in existing:
                    for w in weighted:
                        if w.section == s:
                            w.weight = 1.0
                            w.from_firs.append("query FIR")
                else:
                    weighted.append(WeightedSection(s, 1, 1.0, ["query FIR"]))
            weighted.sort(key=lambda w: (-w.weight, w.section))

        cases = self.similar_cases(weighted, text, case_k, alpha, retrieval_mode, extracted.acts)
        return {
            "extracted": asdict(extracted),
            "similar_firs": firs,
            "weighted_sections": [asdict(w) for w in weighted],
            "cases": cases,
            "config": {"fir_k": fir_k, "case_k": case_k, "alpha": alpha,
                       "model": MODEL_NAME, "device": self.device, "retrieval_mode": retrieval_mode},
        }
