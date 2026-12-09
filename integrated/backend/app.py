"""FastAPI service for the integrated FIR -> judgment retrieval pipeline.

    uvicorn app:app --reload --port 8000     (from integrated/backend)

Models and indexes load once at startup; loading multilingual-e5-large takes a few
seconds, so the first request after boot is not the one that pays for it.
"""
import json
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from draft_api import attach

import report_pdf
from fir_pdf import PDFExtractionError, extract_fir_pdf

from pipeline import (
    IntegratedPipeline,
    DEFAULT_ALPHA,
    DEFAULT_CASE_K,
    DEFAULT_FIR_K,
)

engine: IntegratedPipeline | None = None
DEMO_SAMPLES = Path(__file__).resolve().parents[1] / "data" / "demo_samples.json"


@asynccontextmanager
async def lifespan(_: FastAPI):
    global engine
    print("Loading models and indexes …")
    engine = IntegratedPipeline()
    print(f"Ready on {engine.device}: "
          f"{engine.fir_index.ntotal} FIRs, {engine.case_index.ntotal} judgments")
    yield
    engine = None


app = FastAPI(
    title="LawMate API",
    description="FIR → similar FIRs → weighted sections → judgments, plus court drafting.",
    version="1.0",
    lifespan=lifespan,
)

# The React dev server runs on a different port, so the browser needs CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                   "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
    # Downloads name themselves through Content-Disposition, which browsers hide from
    # cross-origin scripts unless it is exposed.
    expose_headers=["Content-Disposition", "X-Report-Pages"],
)


class FIRRequest(BaseModel):
    text: str = Field(..., min_length=20, description="FIR body text (Kannada or English)")
    acts_and_sections: str | None = Field(
        None, description="Optional structured field, e.g. '[Indian Penal Code, 1860:{379,427}]'")
    retrieval_mode: Literal["legacy", "hybrid_v2"] | None = None
    fir_k: int = Field(DEFAULT_FIR_K, ge=1, le=20, description="Similar FIRs to retrieve")
    case_k: int = Field(DEFAULT_CASE_K, ge=1, le=50, description="Judgments to return")
    alpha: float = Field(DEFAULT_ALPHA, ge=0.0, le=1.0,
                         description="Semantic weight; (1-alpha) goes to weighted sections")


def _engine() -> IntegratedPipeline:
    if engine is None:
        raise HTTPException(503, "Models are still loading — retry shortly.")
    return engine


@app.get("/api/health")
def health():
    if engine is None:
        return {"status": "loading"}
    return {
        "status": "ready",
        "device": engine.device,
        "fir_corpus": engine.fir_index.ntotal,
        "case_corpus": engine.case_index.ntotal,
    }


@app.get("/api/judgment/{doc_id}")
def judgment(doc_id: str):
    """A retrieved judgment in full, cleaned for reading: page marks removed, broken
    lines rejoined, and the index of the paragraph where its substance begins."""
    doc = _engine().judgment(doc_id)
    if doc is None:
        raise HTTPException(404, f"No judgment with id {doc_id!r}")
    return doc


@app.post("/api/extract")
def extract(req: FIRRequest):
    """Stage 1 only — sections, acts, facts and metadata from the FIR."""
    return _engine().extract(req.text, req.acts_and_sections).__dict__


@app.post("/api/pipeline")
def run_pipeline(req: FIRRequest):
    """Full pipeline: extract → similar FIRs → weighted sections → judgments."""
    try:
        return _engine().run(req.text, req.acts_and_sections,
                             req.fir_k, req.case_k, req.alpha, req.retrieval_mode)
    except Exception as exc:
        raise HTTPException(500, f"Pipeline failed: {exc}") from exc


MAX_PDF_BYTES = 25 * 1024 * 1024


async def _save_upload(file: UploadFile) -> Path:
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Upload a PDF — that is the format these FIRs come in.")
    blob = await file.read()
    if len(blob) > MAX_PDF_BYTES:
        raise HTTPException(413, f"PDF is larger than {MAX_PDF_BYTES // (1024*1024)} MB.")
    if not blob.startswith(b"%PDF"):
        raise HTTPException(400, "That file is not a PDF.")
    tmp = Path(tempfile.mkstemp(suffix=".pdf", prefix="fir-")[1])
    tmp.write_bytes(blob)
    return tmp


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    """Parse an FIR PDF without running retrieval — lets the UI show what was read
    and let the user correct it before committing to the pipeline."""
    tmp = await _save_upload(file)
    try:
        return extract_fir_pdf(tmp)
    except PDFExtractionError as exc:
        raise HTTPException(422, str(exc)) from exc
    finally:
        tmp.unlink(missing_ok=True)


@app.post("/api/upload_pipeline")
async def upload_pipeline(
    file: UploadFile = File(...),
    fir_k: int = Form(DEFAULT_FIR_K),
    case_k: int = Form(DEFAULT_CASE_K),
    alpha: float = Form(DEFAULT_ALPHA),
    retrieval_mode: Literal["legacy", "hybrid_v2"] | None = Form(None),
):
    """PDF in, judgments out — extraction and all four pipeline stages in one call."""
    eng = _engine()
    tmp = await _save_upload(file)
    try:
        doc = extract_fir_pdf(tmp)
    except PDFExtractionError as exc:
        raise HTTPException(422, str(exc)) from exc
    finally:
        tmp.unlink(missing_ok=True)

    if not doc["narrative"]:
        raise HTTPException(
            422,
            "No Kannada narrative could be recovered from this PDF. The embedded text "
            "layer uses a broken font map, and OCR returned nothing — check that the "
            "scan is legible.",
        )
    result = eng.run(doc["narrative"], doc["acts_and_sections"] or None,
                     fir_k, case_k, alpha, retrieval_mode)
    result["document"] = doc
    return result


class ReportRequest(BaseModel):
    origin: Literal["pdf", "sample", "text"] = "text"
    text: str = Field("", description="The narrative that was searched")
    acts_and_sections: str | None = None
    document: dict | None = Field(None, description="The /api/upload result, for an uploaded PDF")
    sample: dict | None = Field(None, description="The /api/sample entry, for a sample FIR")
    result: dict = Field(..., description="The /api/pipeline response the app is showing")
    titles: dict[str, str] = Field(default_factory=dict, description="IPC section titles by section")


@app.post("/api/report")
def report(req: ReportRequest):
    """The case as one PDF: the input FIR, every similar FIR in rank order, the section
    weights and each retrieved judgment in full."""
    eng = _engine()
    try:
        data = report_pdf.assemble(req.model_dump(), eng)
        blob, pages = report_pdf.render(data)
    except Exception as exc:
        raise HTTPException(500, f"Could not build the report: {exc}") from exc
    return Response(blob, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="{report_pdf.filename(data)}"',
        "X-Report-Pages": str(pages),
    })


@app.get("/api/sample")
def sample(n: int = 5):
    """FIRs the UI offers as one-click samples.

    The curated demo set (integrated/demo/build_demo_samples.py) when it exists: the
    paper's synthetic evaluation FIRs and real FIRs held out of the index. Otherwise
    random FIRs from the index, which retrieve themselves as their own top match."""
    if DEMO_SAMPLES.exists():
        return json.loads(DEMO_SAMPLES.read_text(encoding="utf-8"))
    eng = _engine()
    rows = eng.fir_meta.sample(n=min(n, len(eng.fir_meta)), random_state=7)
    return [{
        "fir_id": str(r.get("fir_id", i)),
        "district": str(r.get("district", "") or ""),
        "police_station": str(r.get("police_station", "") or ""),
        "acts_and_sections": str(r.get("acts_and_sections", "") or ""),
        "text": str(r.get("kannada_text", "") or ""),
        "date": str(r.get("date", "") or ""),
        "crime_no": str(r.get("crime_no", "") or ""),
        "accused_age_sex": str(r.get("accused_age_sex", "") or "[]"),
        "victims_age_sex": str(r.get("victims_age_sex", "") or "[]"),
    } for i, (_, r) in enumerate(rows.iterrows())]

attach(app, _engine)