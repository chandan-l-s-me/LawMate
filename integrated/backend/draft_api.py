"""Stage 5 — the route that joins retrieval to drafting.

Everything runs in one backend process. The model itself is held by Ollama, which is a
background application rather than something this project starts or manages, so from
here drafting is an ordinary function call: `drafting_model.generate_draft(...)`.

What this route adds over calling the model directly:

- **Sections.** The fine-tune only ever saw sections an FIR *declared*, and about 72% of
  FIRs declare none. For those, stage 3's weighted sections are the only section signal
  available, and this route feeds them in — which is the point of the integration.
  `drafting.select_sections` records which happened so the UI can say so rather than
  implying the sections are stated facts.

- **The prompt.** `drafting.build_context` reproduces the fine-tune's training format
  exactly. Getting this wrong does not error; it quietly produces worse drafts.

- **Authorities.** Stage 4's retrieved judgments are rendered deterministically and
  appended. They never pass through the model, so no citation can be invented.

Wiring it into app.py — two lines:

    from draft_api import attach          # near the other imports
    attach(app, _engine)                  # at the bottom, after _engine is defined

Requires `requests` in the backend venv, Ollama running, and the `legal-drafter` model
created from the project's GGUF.

Note these routes are defined with `def`, not `async def`, so FastAPI runs them in a
worker thread. A draft can take minutes; this keeps it off the event loop, so the rest
of the service stays responsive while one is generating.
"""
from __future__ import annotations

from typing import Literal
from facts_only_draft import build as build_facts_only

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

import docx_export
import drafting_model
from drafting import (
    DEFAULT_SECTION_FLOOR,
    DRAFT_PROMPT_VERSION,
    DOC_TYPES,
    NotTranslatedError,
    assert_translated,
    authorities_block,
    build_context,
)
from drafting_model import ModelUnavailable
from pipeline import DEFAULT_ALPHA, DEFAULT_CASE_K, DEFAULT_FIR_K

router = APIRouter()
_get_engine = None


def attach(app, get_engine) -> None:
    """Register this router on the FastAPI app, with a way to reach the pipeline."""
    global _get_engine
    _get_engine = get_engine
    app.include_router(router)


class DraftRequest(BaseModel):
    text: str = Field(..., min_length=20, description="FIR body text (Kannada or English)")
    acts_and_sections: str | None = None
    doc_type: str = Field("criminal_complaint", description="criminal_complaint | anticipatory_bail")

    fir_k: int = Field(DEFAULT_FIR_K, ge=1, le=20)
    case_k: int = Field(DEFAULT_CASE_K, ge=1, le=50)
    alpha: float = Field(DEFAULT_ALPHA, ge=0.0, le=1.0)
    section_floor: float = Field(
        DEFAULT_SECTION_FLOOR, ge=0.0, le=1.0,
        description="For FIRs that declare no sections: the share of retrieved "
                    "neighbours that must cite a section before it reaches the draft.")

    # Latin-script fields: from an uploaded PDF, a corpus row, or typed in.
    meta: dict = Field(default_factory=dict)
    # Corrections made in the UI. These beat `meta` — a user who fixed a mis-OCR'd
    # station did so because the extraction was wrong.
    overrides: dict = Field(default_factory=dict)

    # Skip translation by supplying the English yourself — used when the UI shows the
    # translation for review and the user corrects it before drafting.
    facts_en: str | None = None

    draft_mode: Literal["model", "facts_only"] = "model"

    authorities: bool = Field(True, description="Append the stage-4 judgments as a list of authorities")
    authorities_limit: int = Field(5, ge=1, le=20)


@router.get("/api/draft/health")
def draft_health():
    """Whether the drafting model is loaded and reachable. Checked separately from this
    service's own /api/health: retrieval and drafting fail for different reasons, and a
    missing Ollama should not read as a broken pipeline."""
    return drafting_model.health()


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Kannada FIR narrative")


@router.post("/api/translate")
def translate(req: TranslateRequest):
    """Kannada narrative -> English facts, for the user to review before drafting.

    Separate from /api/draft so the English can be read and corrected first: a bad
    translation produces a fluent draft about the wrong incident, and the
    facts-preserving mode copies whatever English it is given.
    """
    try:
        result = drafting_model.translate_with_metadata(req.text)
    except ModelUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc
    facts = result["text"].strip()
    if not facts:
        raise HTTPException(502, "Translation came back empty.")
    warnings = []
    if result.get("input_truncated"):
        warnings.append(
            f"Only the first {result['used_chars']:,} of {result['original_chars']:,} characters "
            "were translated (the model's input limit). Add any omitted facts before drafting.")
    if result.get("token_limit_reached"):
        warnings.append("Translation reached its output limit and may be incomplete.")
    try:
        assert_translated(facts)
    except NotTranslatedError as exc:
        warnings.append(str(exc))
    return {"facts_en": facts, "warnings": warnings,
            **{k: v for k, v in result.items() if k != "text"}}


DOCX_MEDIA_TYPE = ("application/vnd.openxmlformats-officedocument"
                   ".wordprocessingml.document")

# A private complaint goes to the Magistrate (CrPC s.200); anticipatory bail
# (CrPC s.438) lies before the Court of Session or the High Court, not a Magistrate.
DEFAULT_COURT = {
    "criminal_complaint": "Judicial Magistrate First Class",
    "anticipatory_bail": "Principal District and Sessions Judge",
}


class DocxRequest(BaseModel):
    """The draft plus the court and party details that only matter on the page.

    Deliberately a separate call from /api/draft. The model is not involved, so
    re-exporting with a corrected court name or a party spelling costs milliseconds
    rather than re-running a generation that takes minutes.
    """
    doc_type: str = Field("criminal_complaint")
    draft: str = Field(..., min_length=1)
    authorities: str = ""

    police_station: str = ""
    district: str = ""
    date: str = ""
    ipc_sections: str = ""

    # Blank means the usual court for the document type (DEFAULT_COURT).
    court_name: str = ""
    # Filled in by the advocate; blank becomes a [PLACEHOLDER] in the document.
    complainant_name: str = ""
    accused_name: str = ""
    crime_no: str = ""


def _page(req: DocxRequest) -> dict:
    """The court document as layout blocks: the single description both the Word file
    and the on-screen preview are rendered from."""
    if req.doc_type not in DOC_TYPES:
        raise HTTPException(400, f"doc_type must be one of {list(DOC_TYPES)}")
    # model_dump() carries doc_type too, so it is popped rather than passed twice.
    payload = req.model_dump()
    payload["court_name"] = payload["court_name"].strip() or DEFAULT_COURT[req.doc_type]
    return docx_export.layout(payload.pop("doc_type"), **payload)


@router.post("/api/draft/preview")
def draft_preview(req: DocxRequest):
    """The finished court document for the Draft tab to show, block by block, exactly
    as `/api/draft/docx` will lay it out. No model involved: milliseconds, so the UI can
    refresh it as the court and party fields are typed."""
    return _page(req)


@router.post("/api/draft/docx")
def draft_docx(req: DocxRequest):
    """Render a finished court document. The model's paragraphs go in the body; the
    headings, cause title, verification and affidavit are built here."""
    buf = docx_export.render_docx(_page(req))

    label = "Criminal_Complaint" if req.doc_type == "criminal_complaint" else "Anticipatory_Bail"
    place = (req.district or "draft").replace(" ", "-")
    stamp = (req.date or "").replace("/", "-")
    filename = "_".join(p for p in ("LawMate", label, place, stamp) if p) + ".docx"

    return StreamingResponse(
        buf,
        media_type=DOCX_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/api/draft")
def draft(req: DraftRequest):
    """FIR in, court draft out — all five stages, one process.

    Everything the pipeline produced is returned alongside the draft, so the UI can show
    what the draft was built from rather than presenting it as if it arrived from
    nowhere.
    """
    if req.doc_type not in DOC_TYPES:
        raise HTTPException(400, f"doc_type must be one of {list(DOC_TYPES)}")
    if _get_engine is None:
        raise HTTPException(500, "draft_api was not attached — call attach(app, _engine).")

    if req.draft_mode == "facts_only" and not (req.facts_en or "").strip():
        raise HTTPException(422, "Facts-preserving mode requires reviewed English facts.")

    # Stages 1-4.
    result = _get_engine().run(req.text, req.acts_and_sections,
                               req.fir_k, req.case_k, req.alpha)

    try:
        # Kannada -> English. The fine-tune has only ever seen English facts.
        facts_en = (req.facts_en or "").strip()
        facts_source = "supplied"
        translation = {"input_truncated": False, "token_limit_reached": False,
                       "done_reason": "user_supplied"}
        if not facts_en:
            translation = drafting_model.translate_with_metadata(req.text)
            facts_en = translation["text"].strip()
            facts_source = "translated"
        if not facts_en:
            raise HTTPException(502, "Translation came back empty; refusing to draft from nothing.")

        ctx = build_context(
            result, facts_en,
            meta=req.meta or None,
            facts_source=facts_source,
            section_floor=req.section_floor,
            overrides=req.overrides or None,
        )

        # Guard rather than trust: a translation that silently failed would otherwise
        # produce a fluent draft with no relationship to the incident.
        try:
            assert_translated(ctx.facts_en)
        except NotTranslatedError as exc:
            raise HTTPException(422, str(exc)) from exc

        if req.draft_mode == "facts_only":
            # Deterministic mode does not have a model context limit.
            ctx.facts_en = req.facts_en
            ctx.facts_truncated = False
            generation = build_facts_only(req.doc_type, req.facts_en)
        else:
            generation = drafting_model.generate_draft_with_metadata(
                doc_type=req.doc_type,
                ipc_sections=", ".join(ctx.ipc_sections),
                facts_en=ctx.facts_en,
                police_station=ctx.police_station,
                district=ctx.district,
                date_str=ctx.date,
                accused=ctx.accused_age_sex,
                victim=ctx.victims_age_sex,
            )
    except ModelUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc

    draft_text = generation["text"]
    repeats_dropped = generation["repeated_paragraphs_removed"]
    if not draft_text:
        raise HTTPException(502, "Draft generation returned no text.")
    warnings = []
    if translation.get("input_truncated"):
        warnings.append("Only the beginning of the FIR was translated. Review omitted facts and supply a complete English account before using this draft.")
    if translation.get("token_limit_reached"):
        warnings.append("Translation reached its output limit and may be incomplete.")
    if ctx.facts_truncated:
        warnings.append("The English facts were shortened before drafting. Review the account used below.")
    if generation.get("token_limit_reached"):
        warnings.append("Draft generation reached its output limit. The document may be unfinished.")

    authorities = (authorities_block(result.get("cases", []), req.authorities_limit)
                   if req.authorities else "")

    return {
        "doc_type": req.doc_type,
        "draft": draft_text,
        "warnings": warnings,
        "generation": {k: v for k, v in generation.items() if k != "text"},
        "translation": {k: v for k, v in translation.items() if k != "text"},
        "authorities": authorities,
        "facts_en": ctx.facts_en,

        # Provenance — what the draft rests on.
        "context": ctx.as_dict(),
        "prompt_sent": ctx.messages(req.doc_type) if req.draft_mode == "model" else None,
        # Non-zero means the model looped and could not end the document itself.
        "repeated_paragraphs_removed": repeats_dropped,

        # Stages 1-4, so the UI can render all five from one response.
        "extracted": result["extracted"],
        "similar_firs": result["similar_firs"],
        "weighted_sections": result["weighted_sections"],
        "cases": result["cases"],
        "config": {**result["config"],
                   "section_floor": req.section_floor,
                   "drafting_model": drafting_model.MODEL if req.draft_mode == "model" else None,
                   "draft_mode": req.draft_mode,
                   "draft_prompt_version": DRAFT_PROMPT_VERSION if req.draft_mode == "model" else "facts-preserving-v1"},
    }