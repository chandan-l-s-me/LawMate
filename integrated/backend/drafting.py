"""Stage 5 — turn a pipeline result into a court draft.

This module is deliberately split from the model that does the generating. What it
owns is the *input contract*: the fine-tuned adapter was trained on one exact prompt
shape (`drafting/step2_prepare_finetune_data.py` → `format_instruction`, wrapped in
Llama-3's chat template by `step3`), and a draft is only as good as its input being
the shape the adapter learned. Everything here exists to reproduce that shape from
what the retrieval pipeline actually has in hand.

Three mismatches between training and serving have to be closed:

1. **Language.** The adapter was trained on `facts_en` — English facts produced by
   translating the Kannada narrative. The pipeline holds the Kannada narrative. So a
   translation hop runs first, and `assert_translated()` refuses to draft from text
   that is still in Kannada script rather than letting the model produce fluent
   nonsense from an input it has never seen.

2. **Sections.** Training only ever saw sections *declared* in the FIR's structured
   field. Only ~28% of FIRs carry a parseable marker, so for the rest the pipeline's
   stage-3 weighting is the only section signal there is. Those are usable here — the
   rendered form is identical, `IPC 379` either way — but a draft built on them is
   an inference, and `SectionChoice.source` carries that through to the UI so it can
   be said out loud rather than buried.

3. **Field formatting.** `victims_age_sex` / `accused_age_sex` reached the adapter as
   the corpus's raw JSON-ish strings (`[{"age": "20", "sex": "Male"}]`), because step 1
   interpolated the CSV cell directly. Prettifying them here into "20-year-old male"
   would be a kindness the adapter has never been shown. They are reproduced verbatim.

Judgments retrieved in stage 4 are **not** put in the prompt. The adapter was never
trained on citations, so asking it to weave them into an argument invites invented case
names and misattributed holdings — the one failure mode a legal drafting tool cannot
have. `authorities_block()` instead renders them deterministically from the pipeline's
own output, so every authority on the page traces back to a retrieved document.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field

# ─────────────────────────────────────────────────────────────────────────────
# Training field layout is preserved; factual constraints are an audited serving change.
# ─────────────────────────────────────────────────────────────────────────────
DRAFT_PROMPT_VERSION = "facts-only-v2"
SYSTEM_PROMPT = (
    "You are an expert Indian legal drafter specializing in Karnataka court documents. "
    "Use ONLY the facts explicitly supplied below. A short accurate draft is better than an invented complete one. "
    "Do not invent actions, witnesses, evidence, relationships, motives, admissions, prior history, "
    "arrest details, locking, forced entry, or statements about what anyone knows or believes. "
    "Do not infer that an accused is known to the complainant. Preserve dates and chronology exactly; "
    "do not add 'the same day' or 'the next day' unless supplied. "
    "If a required fact is absent, write [NOT PROVIDED] or omit that assertion. "
    "Do not invent case citations or statutory explanations. "
    "Write concise numbered paragraphs without repeating allegations."
)

DOC_TYPES = ("criminal_complaint", "anticipatory_bail")

DOC_TYPE_LABELS = {
    "criminal_complaint": "Criminal Complaint",
    "anticipatory_bail": "Anticipatory Bail",
}

# Training truncated the translation at 400 new tokens — roughly 1,600 characters of
# English. Feeding a much longer facts section than the adapter ever saw pushes the
# generation off-distribution, so the budget is kept comparable.
FACTS_CHAR_LIMIT = 1800

# A section cited by this share of the retrieved neighbourhood or more is carried into
# an inferred draft. Listing every section any single neighbour mentioned would
# over-charge the draft, which in a complaint's prayer is a real defect, not noise.
DEFAULT_SECTION_FLOOR = 0.4

KANNADA_LETTER = re.compile(r"[ಀ-೥ೱ-೿]")


# ─────────────────────────────────────────────────────────────────────────────
# Language guard
# ─────────────────────────────────────────────────────────────────────────────
class NotTranslatedError(RuntimeError):
    """Raised when facts still carry Kannada script at draft time."""


def kannada_letter_ratio(text: str) -> float:
    """Share of non-space characters that are Kannada letters. Kannada *digits* are
    excluded for the same reason `fir_pdf.py` excludes them: they survive in otherwise
    English text and would score a translated string as untranslated."""
    if not text:
        return 0.0
    body = re.sub(r"\s+", "", text)
    if not body:
        return 0.0
    return len(KANNADA_LETTER.findall(body)) / len(body)


def assert_translated(facts: str, threshold: float = 0.05) -> None:
    """Refuse to draft from untranslated facts.

    The adapter has seen English facts only. Handed Kannada, it does not fail loudly —
    it produces a confident, well-formed draft with no relationship to the incident,
    which is the worst possible output for this tool. A stage-5 error is better.
    """
    ratio = kannada_letter_ratio(facts)
    if ratio > threshold:
        raise NotTranslatedError(
            f"Facts are still {ratio:.0%} Kannada script. The drafting adapter was "
            f"fine-tuned on English facts only; drafting from Kannada produces fluent "
            f"output unrelated to the FIR. Run the translation hop first."
        )


# ─────────────────────────────────────────────────────────────────────────────
# Field normalisation
# ─────────────────────────────────────────────────────────────────────────────
def format_age_sex(value) -> str:
    """Render a victim/accused table the way the adapter was trained to read it.

    Accepts what either source provides — the corpus CSV's raw string, or the list of
    dicts `fir_pdf.extract_fir_pdf()` returns for an uploaded PDF — and emits the
    corpus's own JSON string form in both cases, so a PDF upload and a corpus row
    reach the adapter identically. Keys are restricted to age and sex, in that order:
    the corpus cells carry only those two, and a name leaking in from a PDF's table
    would be a field the adapter has never seen in this slot.
    """
    if value is None:
        return "[]"
    if isinstance(value, str):
        s = value.strip()
        return s if s else "[]"
    if isinstance(value, dict):
        value = [value]
    if isinstance(value, (list, tuple)):
        rows = []
        for item in value:
            if not isinstance(item, dict):
                continue
            age = str(item.get("age", "") or "").strip()
            sex = str(item.get("sex", "") or "").strip()
            if age or sex:
                rows.append({"age": age, "sex": sex})
        return json.dumps(rows, ensure_ascii=False)
    return "[]"


def ipc_labels(sections) -> list[str]:
    """`['379', '427']` → `['IPC 379', 'IPC 427']`.

    Step 1's `parse_ipc_sections` prefixed every section this way and kept only
    Penal-Code entries, so `IPC <n>` is the only section token the adapter has seen.
    Sections arriving from the pipeline are already normalised (`304(A)` → `304A`,
    numeric sub-sections dropped) and BNS sections already translated to their IPC
    equivalents, which is what makes them safe to label `IPC` at all.
    """
    out, seen = [], set()
    for s in sections or []:
        tok = str(s).strip().upper()
        tok = re.sub(r"^IPC\s*", "", tok)
        if tok and tok not in seen:
            seen.add(tok)
            out.append(f"IPC {tok}")
    return out


def clip_facts(facts: str, limit: int = FACTS_CHAR_LIMIT) -> str:
    clean = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", str(facts or ""))).strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rsplit(" ", 1)[0] + " …"


# ─────────────────────────────────────────────────────────────────────────────
# Section selection
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class SectionChoice:
    sections: list[str]                        # bare, normalised: ['379', '427']
    source: str                                # declared | text | inferred
    floor: float | None = None                 # weight floor applied, inferred only
    dropped: list[dict] = field(default_factory=list)   # below the floor, with weights
    supporting: list[dict] = field(default_factory=list)  # weights of what was kept


def select_sections(result: dict, floor: float = DEFAULT_SECTION_FLOOR) -> SectionChoice:
    """Decide which sections the draft is built on, and record why.

    Preference order is the pipeline's own: a section the FIR itself declares is direct
    evidence about this incident and outranks anything inferred from its neighbourhood.
    Only when the FIR declares nothing does the stage-3 weighting become the section
    signal — and then a floor applies, because a section one neighbour in five happened
    to mention is not a charge to put in a prayer.
    """
    extracted = result.get("extracted") or {}
    weighted = result.get("weighted_sections") or []
    weights = {w["section"]: w for w in weighted}

    declared = [str(s) for s in (extracted.get("sections") or [])]
    if declared:
        return SectionChoice(
            sections=declared,
            source=str(extracted.get("section_source") or "declared"),
            supporting=[{"section": s,
                         "weight": weights.get(s, {}).get("weight"),
                         "count": weights.get(s, {}).get("count")}
                        for s in declared],
        )

    kept, dropped = [], []
    for w in weighted:
        if float(w.get("weight", 0)) >= floor:
            kept.append(w)
        else:
            dropped.append({"section": w["section"], "weight": w.get("weight"),
                            "count": w.get("count")})
    kept.sort(key=lambda w: (-float(w.get("weight", 0)), w["section"]))
    return SectionChoice(
        sections=[w["section"] for w in kept],
        source="inferred",
        floor=floor,
        dropped=dropped,
        supporting=[{"section": w["section"], "weight": w.get("weight"),
                     "count": w.get("count"), "from_firs": w.get("from_firs", [])}
                    for w in kept],
    )


# ─────────────────────────────────────────────────────────────────────────────
# The draft context and the prompt it produces
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class DraftContext:
    """Everything the adapter's prompt needs, plus where each piece came from.

    The fields above the provenance line are the adapter's input contract. The ones
    below it never reach the model — they exist so the UI can show what the draft
    rests on, which for an inferred-section draft is the difference between a usable
    tool and a confident guess.
    """
    facts_en: str
    ipc_sections: list[str]                    # rendered: ['IPC 379']
    police_station: str = ""
    district: str = ""
    date: str = ""
    victims_age_sex: str = "[]"
    accused_age_sex: str = "[]"

    # provenance — not sent to the model
    crime_no: str = ""
    fir_id: str = ""
    section_source: str = "inferred"
    section_floor: float | None = None
    sections_dropped: list[dict] = field(default_factory=list)
    section_support: list[dict] = field(default_factory=list)
    facts_source: str = "supplied"             # translated | supplied | corpus
    facts_truncated: bool = False

    def input_text(self) -> str:
        """The `input` half of the training record, byte-for-byte in shape.

        Reproduced from `step2_prepare_finetune_data.format_instruction` — the line
        order, the ", " between station and district, and the literal
        `Not specified` fallback are all part of what the adapter learned.
        """
        secs = ", ".join(self.ipc_sections) if self.ipc_sections else "Not specified"
        return (
            f"Police Station: {self.police_station}, {self.district}\n"
            f"Date: {self.date}\n"
            f"IPC Sections: {secs}\n"
            f"Victim details: {self.victims_age_sex}\n"
            f"Accused details: {self.accused_age_sex}\n"
            f"Facts: {self.facts_en}"
        )

    def instruction(self, doc_type: str) -> str:
        label = DOC_TYPE_LABELS[doc_type]
        return (
            f"You are an expert Indian legal drafter. "
            f"Draft a {label} for a Karnataka court based on the following FIR details."
        )

    def messages(self, doc_type: str) -> list[dict]:
        """Chat messages in step 3's training layout: system, then instruction and
        input joined by a blank line as one user turn."""
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"{self.instruction(doc_type)}\n\n{self.input_text()}"},
        ]

    def as_dict(self) -> dict:
        return asdict(self)


def build_context(
    result: dict,
    facts_en: str,
    *,
    meta: dict | None = None,
    facts_source: str = "translated",
    section_floor: float = DEFAULT_SECTION_FLOOR,
    overrides: dict | None = None,
) -> DraftContext:
    """Assemble a draft context from a pipeline result plus translated facts.

    `meta` is whatever the caller knows about the FIR's Latin-script fields: the dict
    `fir_pdf.extract_fir_pdf()` returns for an upload, a corpus row for a sample, or
    nothing at all for pasted text. `overrides` wins over `meta` — the UI lets an
    investigating officer correct a mis-OCR'd station or date before drafting, and a
    corrected field must not be silently overwritten by the extraction it replaces.
    """
    meta = dict(meta or {})
    over = dict(overrides or {})

    def pick(*keys, default=""):
        for k in keys:
            if k in over and str(over[k] or "").strip():
                return str(over[k]).strip()
        for k in keys:
            if k in meta and str(meta[k] or "").strip():
                return str(meta[k]).strip()
        return default

    choice = select_sections(result, floor=section_floor)
    if "ipc_sections" in over and over["ipc_sections"]:
        rendered = ipc_labels(over["ipc_sections"])
        source = "user"
    else:
        rendered = ipc_labels(choice.sections)
        source = choice.source

    clipped = clip_facts(facts_en)
    return DraftContext(
        facts_en=clipped,
        ipc_sections=rendered,
        police_station=pick("police_station", "ps"),
        district=pick("district"),
        date=pick("date", "fir_date"),
        victims_age_sex=format_age_sex(
            over.get("victims_age_sex", meta.get("victims_age_sex", meta.get("victims")))),
        accused_age_sex=format_age_sex(
            over.get("accused_age_sex", meta.get("accused_age_sex", meta.get("accused")))),
        crime_no=pick("crime_no"),
        fir_id=pick("fir_id"),
        section_source=source,
        section_floor=choice.floor,
        sections_dropped=choice.dropped,
        section_support=choice.supporting,
        facts_source=facts_source,
        facts_truncated=clipped.endswith(" …"),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Authorities — built from stage 4, never generated
# ─────────────────────────────────────────────────────────────────────────────
def authorities_block(cases: list[dict], limit: int = 5) -> str:
    """Render stage 4's ranked judgments as a list of authorities.

    Deterministic by design. Every line here is a document the pipeline actually
    retrieved, with the score and matched sections that put it there, so a reviewer can
    check any citation against the retrieval output. Nothing in this block passes
    through the language model.
    """
    picked = [c for c in (cases or [])][:limit]
    if not picked:
        return ""
    lines = ["LIST OF AUTHORITIES",
             "(retrieved by the pipeline, not generated — verify before filing)"]
    for i, c in enumerate(picked, start=1):
        matched = ", ".join(c.get("matched_sections") or []) or "—"
        lines.append(
            f"{i}. {c.get('title', '')}  [{c.get('doc_id', '')}]\n"
            f"   sections matched: {matched}"
            f"   ·  score {c.get('score', 0):.3f}"
            f"  (semantic {c.get('semantic_similarity', 0):.3f},"
            f" section coverage {c.get('section_coverage', 0):.3f})"
        )
    return "\n".join(lines)
