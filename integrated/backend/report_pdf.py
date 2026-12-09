"""LawMate case report: the input FIR, every similar FIR in rank order, the section
weights that connect them, and each retrieved judgment in full, as one PDF.

Rendered with fpdf2 and HarfBuzz text shaping. Kannada needs the shaping: without it
conjuncts and vowel signs come apart. The fonts in assets/fonts are the app's own
(Bricolage Grotesque, Geist, Geist Mono, Source Serif 4) plus Noto Sans Kannada, all
under the SIL Open Font License.
"""
from __future__ import annotations

import json
import math
import re
from datetime import datetime
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import MethodReturnValue, XPos, YPos
from fpdf.pattern import LinearGradient

ASSETS = Path(__file__).resolve().parent / "assets"
FONTS = ASSETS / "fonts"
BADGE = ASSETS / "lawmate-badge.png"

_FONT_FILES = (
    ("display", "", "BricolageGrotesque-Bold.ttf"),
    ("display", "B", "BricolageGrotesque-ExtraBold.ttf"),
    ("ui", "", "Geist-Regular.ttf"),
    ("ui", "B", "Geist-SemiBold.ttf"),
    ("uim", "", "Geist-Medium.ttf"),
    ("uim", "B", "Geist-Bold.ttf"),
    ("mono", "", "GeistMono-Medium.ttf"),
    ("mono", "B", "GeistMono-SemiBold.ttf"),
    ("kn", "", "NotoSansKannada-Regular.ttf"),
    ("kn", "B", "NotoSansKannada-Bold.ttf"),
    ("serif", "", "SourceSerif4-Regular.ttf"),
    ("serif", "I", "SourceSerif4-Italic.ttf"),
    ("serif", "B", "SourceSerif4-SemiBold.ttf"),
)

# ── palette: the app's brand colours, with darker text tones for white paper ─────
INK = (17, 19, 38)
TEXT = (46, 49, 70)
MUTED = (106, 111, 135)
FAINT = (160, 165, 186)
LINE = (228, 230, 239)
WASH = (247, 246, 252)
NAVY = (7, 9, 18)
WHITE = (255, 255, 255)
REDACT = (109, 84, 214)
INDIGO, RANI, SAFFRON = (109, 93, 246), (230, 57, 155), (255, 138, 31)
PEACOCK, EMERALD = (20, 195, 214), (52, 211, 153)

# (colour stops, inner stop positions) — the app's --g-brand, --g-cool, --g-heat
BRAND = (["#6d5df6", "#e6399b", "#ff8a1f"], [0.55])
COOL = (["#14c3d6", "#4f7cff", "#8b7cff"], [0.55])
HEAT = (["#ffb627", "#ff8a1f", "#e6399b"], [0.45])
LEAF = (["#34d399", "#14c3d6"], None)

TONES = {  # chip fill, chip text
    "stated": ((255, 239, 222), (172, 80, 0)),
    "match": ((220, 246, 235), (3, 112, 82)),
    "plain": ((239, 240, 246), (54, 58, 80)),
    "cool": ((225, 244, 250), (8, 110, 128)),
    "rani": ((252, 230, 242), (160, 24, 97)),
}

SOURCE_NOTE = {
    "declared": ("Stated in the FIR", "stated"),
    "text": ("Read from the narrative", "cool"),
    "inferred": ("None stated: inferred from the similar FIRs", "rani"),
}

_TOKEN = re.compile(r"\[(ENTITY|SECTION|ACT|PRECEDENT|CASE NUMBER)\]")
_LABEL = {"ENTITY": "name", "SECTION": "section", "ACT": "Act",
          "PRECEDENT": "cited case", "CASE NUMBER": "case no."}

COVER_H = 104                       # mm, the dark band at the top of the cover
TOC_HEAD_H, TOC_L0_H, TOC_L1_H = 30.0, 9.5, 6.4


# ─────────────────────────────────────────────────────────────────────────────
# Gathering: the frontend sends what it shows; full texts are looked up here
# ─────────────────────────────────────────────────────────────────────────────
def _s(v) -> str:
    """A metadata value as clean text: pandas NaN and None become ''."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ""
    return str(v).strip()


def _age_sex(blob) -> list[str]:
    """'[{"age": "45", "sex": "Female"}]' -> ['Female, 45']."""
    try:
        rows = json.loads(blob) if isinstance(blob, str) else (blob or [])
    except (ValueError, TypeError):
        return []
    out = []
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict):
            bits = [_s(r.get("sex")), _s(r.get("age"))]
            if any(bits):
                out.append(", ".join(b for b in bits if b))
    return out


def _named(rows) -> list[str]:
    """Victim/accused rows read from an FIR PDF -> 'NAME · Male, 44'."""
    out = []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        who = ", ".join(b for b in (_s(r.get("sex")), _s(r.get("age"))) if b)
        name = re.sub(r"\s+", " ", _s(r.get("name")))
        out.append(" · ".join(b for b in (name, who) if b) or _s(r.get("raw")))
    return [o for o in out if o]


def _input_fir(origin: str, req: dict, ex: dict) -> dict:
    doc = req.get("document") or {}
    smp = req.get("sample") or {}
    if origin == "pdf":
        occurrence = _s(doc.get("occurrence_date"))
        if _s(doc.get("occurrence_to_date")):
            occurrence += f" to {_s(doc.get('occurrence_to_date'))}"
        if occurrence and _s(doc.get("occurrence_time")):
            occurrence += f", {_s(doc.get('occurrence_time'))}"
        extraction = doc.get("extraction") or {}
        ocr = extraction.get("narrative_source") == "ocr"
        pages = extraction.get("pages_ocrd") or []
        source = "Uploaded PDF"
        if ocr:
            source += " · narrative recovered by Kannada OCR" + (
                f" of page{'s' if len(pages) > 1 else ''} {', '.join(map(str, pages))}" if pages else "")
        fir = {
            "fir_id": _s(doc.get("fir_id")), "crime_no": _s(doc.get("crime_no")),
            "police_station": _s(doc.get("police_station")), "district": _s(doc.get("district")),
            "subdivision": _s(doc.get("subdivision")), "fir_date": _s(doc.get("fir_date")),
            "occurrence": occurrence, "place": _s(doc.get("place")).strip(" ,"),
            "act_section": _s(doc.get("act_section_block")) or _s(req.get("acts_and_sections")),
            "victims": _named(doc.get("victims")), "accused": _named(doc.get("accused")),
            "source": source, "ocr": ocr,
        }
    elif origin == "sample":
        fir = {
            "fir_id": _s(smp.get("fir_id")), "crime_no": _s(smp.get("crime_no")),
            "police_station": _s(smp.get("police_station")), "district": _s(smp.get("district")),
            "occurrence": _s(smp.get("date")),
            "act_section": _s(smp.get("acts_and_sections")) or _s(req.get("acts_and_sections")),
            "victims": _age_sex(smp.get("victims_age_sex")), "accused": _age_sex(smp.get("accused_age_sex")),
            "source": "Sample FIR from the LawMate corpus",
        }
    else:
        fir = {"act_section": _s(req.get("acts_and_sections")), "source": "Narrative pasted into LawMate"}
    fir.setdefault("fir_id", "")
    fir.update(
        narrative=_s(req.get("text")),
        sections=[str(s) for s in ex.get("sections") or []],
        section_source=ex.get("section_source") or "inferred",
        bns_translated=ex.get("bns_translated") or {},
        bns_unmapped=ex.get("bns_unmapped") or [],
        mentions=ex.get("metadata") or {},
        origin=origin,
    )
    return fir


def _similar_fir(f: dict, meta) -> dict:
    out = dict(f)
    row = f.get("row")
    rec = None
    if isinstance(row, int) and 0 <= row < len(meta) and _s(meta.iloc[row].get("fir_id")) == _s(f.get("fir_id")):
        rec = meta.iloc[row]
    if rec is None:
        # Results from before rows were returned: fall back to the FIR id, which is not
        # unique, so keep the candidate whose narrative opens like the shown snippet.
        cands = meta[meta["fir_id"].astype(str) == _s(f.get("fir_id"))]
        head = re.sub(r"\s+", " ", _s(f.get("text")))[:60]
        for _, r in cands.iterrows():
            if re.sub(r"\s+", " ", _s(r.get("kannada_text"))).startswith(head):
                rec = r
                break
    if rec is not None:
        out.update(
            narrative=_s(rec.get("kannada_text")), subdivision=_s(rec.get("subdivision")),
            crime_no=_s(rec.get("crime_no")), place=_s(rec.get("address")).strip(" ,"),
            victims=_age_sex(rec.get("victims_age_sex")), accused=_age_sex(rec.get("accused_age_sex")),
        )
    else:
        out["narrative"] = _s(f.get("text"))
    return out


def assemble(req: dict, engine) -> dict:
    """Everything the report prints. `req` is what the UI has on screen; `engine` is the
    loaded pipeline, used for the full FIR narratives and judgment texts."""
    result = req.get("result") or {}
    origin = req.get("origin") if req.get("origin") in ("pdf", "sample", "text") else "text"
    ex = result.get("extracted") or {}
    cases = []
    for c in result.get("cases") or []:
        full = engine.judgment(str(c.get("doc_id"))) or {}
        cases.append({**c, "kind": full.get("kind") or c.get("kind") or "judgment",
                      "reporter": full.get("reporter"), "paragraphs": full.get("paragraphs") or [],
                      "start": int(full.get("start") or 0)})
    cfg = result.get("config") or {}
    return {
        "generated": datetime.now(),
        "fir": _input_fir(origin, req, ex),
        "similar_firs": [_similar_fir(f, engine.fir_meta) for f in result.get("similar_firs") or []],
        "weighted": result.get("weighted_sections") or [],
        "cases": cases,
        "titles": {str(k): str(v) for k, v in (req.get("titles") or {}).items() if v},
        "config": {
            "fir_k": cfg.get("fir_k"), "case_k": cfg.get("case_k"),
            "alpha": float(cfg.get("alpha", 0.5)), "model": cfg.get("model", ""),
            "fir_corpus": int(engine.fir_index.ntotal), "case_corpus": int(engine.case_index.ntotal),
        },
    }


def filename(report: dict) -> str:
    fir_id = report["fir"].get("fir_id") or "Pasted-FIR"
    safe = re.sub(r"[^A-Za-z0-9_-]+", "-", fir_id).strip("-") or "FIR"
    return f"LawMate_Report_{safe}_{report['generated']:%Y-%m-%d}.pdf"


# ─────────────────────────────────────────────────────────────────────────────
# Text helpers
# ─────────────────────────────────────────────────────────────────────────────
_SENTENCE_END = re.compile(r"[.!?।]['\")\]]*$")


def reflow(text: str) -> list[str]:
    """FIR narratives keep the scan's line breaks, and about a third of the corpus
    separates every line with a blank one. Rejoin the lines; keep a paragraph break
    only where a sentence ends and a blank line follows."""
    paras, cur = [], []
    for line in (text or "").replace("\r", "").split("\n"):
        s = re.sub(r"\s+", " ", line).strip()
        if not s:
            if cur and _SENTENCE_END.search(cur[-1]):
                paras.append(" ".join(cur))
                cur = []
            continue
        cur.append(s)
    if cur:
        paras.append(" ".join(cur))
    return paras


def plain_tokens(text: str) -> str:
    return _TOKEN.sub(lambda m: f"[{_LABEL[m.group(1)]}]", text or "")


def display_title(c: dict) -> str:
    """Untitled statute entries are named by their own heading, as in the app."""
    t = _s(c.get("title"))
    if t and t != "(untitled)":
        return t
    if c.get("kind") == "statute":
        head = re.split(r"\.(?=\S|\s)", _s(c.get("excerpt") or c.get("facts")))[0].strip()
        return head if head and len(head) <= 90 else "Statute text"
    return "Untitled judgment"


def _split_id(fir_id: str) -> tuple[str, str, str]:
    """"BelagaviCity_APMCYardPS0002/2023" -> ("BelagaviCity_", "APMCYardPS", "0002/2023")."""
    m = re.match(r"^([A-Za-z0-9]+_)?(.*?)(\d{3,5}/\d{4})?$", fir_id or "")
    return m.group(1) or "", m.group(2), m.group(3) or ""


def _fmt(v) -> str:
    try:
        return f"{float(v):.2f}"
    except (TypeError, ValueError):
        return "–"


# ─────────────────────────────────────────────────────────────────────────────
# Cover art
# ─────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=1)
def _cover_art() -> bytes:
    """The cover's dark band: aurora glows, the logo and the wordmark, as a 300 dpi
    JPEG. An image because PDF viewers disagree on soft-masked gradients, and the
    app's look depends on soft glows over near-black."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    dpmm = 300 / 25.4
    W, H = round(210 * dpmm), round(COVER_H * dpmm)

    # The glows are smooth, so they are computed at quarter size and scaled up.
    w, h = W // 4, H // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.empty((h, w, 3), np.float32)
    img[:] = NAVY
    for cx, cy, r, color, a in ((0.08, -0.05, 0.42, INDIGO, 0.85), (0.97, 0.12, 0.33, RANI, 0.72),
                                (0.80, 1.10, 0.42, SAFFRON, 0.58), (0.34, 1.18, 0.30, PEACOCK, 0.36)):
        d2 = ((xx - cx * w) ** 2 + (yy - cy * h) ** 2) / (r * w) ** 2
        k = (a * np.exp(-2.2 * d2))[..., None]
        img = img * (1 - k) + np.asarray(color, np.float32) * k
    small = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    big = np.asarray(small.resize((W, H), Image.BICUBIC)).astype(np.float32)
    big += np.random.default_rng(7).normal(0, 1.3, big.shape)      # dither, so no banding
    art = Image.fromarray(np.clip(big, 0, 255).astype(np.uint8)).convert("RGBA")

    s = round(22 * dpmm)
    lx, ly = round(18 * dpmm), round(14 * dpmm)
    glow = Image.new("RGBA", art.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle(
        (lx + s * 0.1, ly + s * 0.16, lx + s * 0.9, ly + s * 1.04), radius=s * 0.22, fill=(124, 96, 255, 170))
    art.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s * 0.18)))
    art.alpha_composite(Image.open(BADGE).convert("RGBA").resize((s, s), Image.LANCZOS), (lx, ly))

    # Wordmark as in the app's sidebar: "Law" in white, "Mate" in the brand gradient.
    font = ImageFont.truetype(str(FONTS / "BricolageGrotesque-ExtraBold.ttf"), round(10.4 * dpmm))
    x0, base = lx + s + round(5.5 * dpmm), ly + round(s * 0.56)
    draw = ImageDraw.Draw(art)
    draw.text((x0, base), "Law", font=font, fill=(255, 255, 255, 255), anchor="ls")
    xm = x0 + round(font.getlength("Law"))
    mask = Image.new("L", art.size, 0)
    ImageDraw.Draw(mask).text((xm, base), "Mate", font=font, fill=255, anchor="ls")
    gw = max(1, round(font.getlength("Mate")))
    ramp = np.linspace(0, 1, gw)[:, None]
    stops = np.array([[255, 182, 39], [255, 138, 31], [230, 57, 155]], np.float32)
    grad_row = np.where(ramp < 0.45, stops[0] + (stops[1] - stops[0]) * (ramp / 0.45),
                        stops[1] + (stops[2] - stops[1]) * ((ramp - 0.45) / 0.55))
    fill = Image.new("RGBA", art.size, (0, 0, 0, 0))
    strip = Image.fromarray(np.repeat(grad_row[None, :, :], H, axis=0).astype(np.uint8)).convert("RGBA")
    fill.paste(strip, (xm, 0))
    art.paste(fill, (0, 0), mask)

    tag = ImageFont.truetype(str(FONTS / "Geist-Medium.ttf"), round(3.5 * dpmm))
    draw.text((x0 + round(0.4 * dpmm), base + round(6.4 * dpmm)), "FIR to precedent & drafting",
              font=tag, fill=(214, 218, 240, 255), anchor="ls")

    buf = BytesIO()
    art.convert("RGB").save(buf, "JPEG", quality=92)
    return buf.getvalue()


# ─────────────────────────────────────────────────────────────────────────────
# Document
# ─────────────────────────────────────────────────────────────────────────────
class ReportPDF(FPDF):
    def __init__(self, fir_label: str):
        super().__init__(format="A4")
        self.fir_label = fir_label
        self.running = ""
        self.toc_meta: list[dict] = []
        self.set_margins(18, 25, 18)
        self.set_auto_page_break(True, margin=21)
        for family, style, file in _FONT_FILES:
            self.add_font(family, style, str(FONTS / file))
        self.set_text_shaping(True)
        self.set_fallback_fonts(["kn"], exact_match=False)
        self.c_margin = 0

    @property
    def cw(self) -> float:
        return self.w - self.l_margin - self.r_margin

    def header(self):
        if self.page_no() == 1:
            return
        y = 9.2
        self.image(BADGE, x=self.l_margin, y=y - 0.6, h=6.6)
        self.set_font("display", "", 11)
        self.set_text_color(*INK)
        self.set_xy(self.l_margin + 8.4, y)
        self.cell(h=5.4, text="Law")
        self.set_text_color(196, 38, 128)
        self.cell(h=5.4, text="Mate")
        # The contents pages are reserved in one go, after the running head has
        # already moved on to section 1.
        toc = self.toc_placeholder
        in_toc = toc is not None and toc.start_page <= self.page < toc.start_page + toc.pages
        self.set_font("ui", "", 8)
        self.set_text_color(*MUTED)
        self.set_xy(self.l_margin, y)
        self.cell(self.cw, 5.4, "Contents" if in_toc else self.running, align="R")
        self.set_draw_color(*LINE)
        self.set_line_width(0.2)
        self.line(self.l_margin, 17.6, self.w - self.r_margin, 17.6)
        self.set_xy(self.l_margin, self.t_margin)

    def footer(self):
        if self.page_no() == 1:
            return
        y = self.h - 13.6
        gradient(self, self.l_margin, y, self.cw, 0.5, BRAND)
        self.set_font("ui", "", 7.4)
        self.set_text_color(*MUTED)
        self.set_xy(self.l_margin, y + 2)
        self.cell(self.cw * 0.7, 4.2, f"LawMate case report  ·  {self.fir_label}")
        self.set_xy(self.l_margin + self.cw * 0.5, y + 2)
        self.cell(self.cw * 0.5, 4.2, f"Page {self.page_no()} of {{nb}}", align="R")

    def section(self, name: str, level: int, **meta):
        """A PDF bookmark plus what the contents page prints for it."""
        self.start_section(name, level=level)
        self.toc_meta.append({"level": level, **meta})

    def new_page(self, running: str):
        # The running head is drawn as the page opens, so it must be set first.
        self.running = running
        self.add_page()


def gradient(pdf: FPDF, x, y, w, h, spec, r: float = 0.0, vertical: bool = False):
    colors, bounds = spec
    x2, y2 = (x, y + h) if vertical else (x + w, y)
    # Own graphics state: fpdf2 does not restore the fill colour after a pattern, so
    # the next plain fill would silently inherit the wrong state.
    with pdf.local_context():
        with pdf.use_pattern(LinearGradient(x, y, x2, y2, colors, bounds=bounds)):
            pdf.rect(x, y, w, h, "F", round_corners=r > 0, corner_radius=r)


def _ensure(pdf: ReportPDF, h: float):
    if pdf.get_y() + h > pdf.page_break_trigger:
        pdf.add_page()


def _fit(pdf: ReportPDF, text: str, room: float) -> str:
    """Shorten text with an ellipsis until it fits `room` in the current font."""
    if pdf.get_string_width(text) <= room + 0.05:
        return text
    while len(text) > 1 and pdf.get_string_width(text + "…") > room:
        text = text[:-1]
    return text.rstrip(" ,;·") + "…"


def _eyebrow(pdf: ReportPDF, x, y, text, color=MUTED, size=6.9):
    pdf.set_font("uim", "B", size)
    pdf.set_text_color(*color)
    pdf.set_char_spacing(0.65)
    pdf.set_xy(x, y)
    pdf.cell(h=3.4, text=text.upper())
    pdf.set_char_spacing(0)


def _rule(pdf: ReportPDF, color=LINE, width=0.25):
    pdf.set_draw_color(*color)
    pdf.set_line_width(width)
    y = pdf.get_y()
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)


def _lines(pdf: ReportPDF, w, lh, text) -> int:
    return len(pdf.multi_cell(w, lh, text, dry_run=True, output=MethodReturnValue.LINES)) if text else 0


def _opener(pdf: ReportPDF, num: str, title: str, intro: str):
    y = pdf.get_y()
    gradient(pdf, pdf.l_margin, y, 13, 13, BRAND, r=3.4)
    pdf.set_font("display", "B", 13.5)
    pdf.set_text_color(*WHITE)
    pdf.set_xy(pdf.l_margin, y)
    pdf.cell(13, 13, num, align="C")
    pdf.set_font("display", "B", 23)
    pdf.set_text_color(*INK)
    pdf.set_xy(pdf.l_margin + 17.5, y - 0.4)
    pdf.cell(h=13, text=title)
    pdf.set_xy(pdf.l_margin, y + 17)
    if intro:
        pdf.set_font("ui", "", 9.4)
        pdf.set_text_color(*MUTED)
        pdf.multi_cell(pdf.cw, 4.9, intro, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4.5)
    _rule(pdf)
    pdf.ln(6)


def _kv(pdf: ReportPDF, pairs, cols: int = 2, gap: float = 8, size: float = 9.4, lh: float = 4.8,
        wide_from: int = 160):
    """Labelled values in a grid; empty values are left out, and a value longer than
    `wide_from` characters gets a full-width row so it never runs down a narrow column."""
    pairs = [(k, v) for k, v in pairs if v]
    rows, cur = [], []
    for k, v in pairs:
        if len(v) > wide_from:
            if cur:
                rows.append(cur)
                cur = []
            rows.append([(k, v)])
        else:
            cur.append((k, v))
            if len(cur) == cols:
                rows.append(cur)
                cur = []
    if cur:
        rows.append(cur)
    col_w = (pdf.cw - gap * (cols - 1)) / cols
    for row in rows:
        w = pdf.cw if len(row) == 1 and len(row[0][1]) > wide_from else col_w
        pdf.set_font("ui", "", size)
        h = 4.6 + max(_lines(pdf, w, lh, v) for _, v in row) * lh + 3.6
        _ensure(pdf, min(h, 30))
        y = pdf.get_y()
        page = pdf.page_no()
        bottom = y
        for j, (k, v) in enumerate(row):
            x = pdf.l_margin + j * (col_w + gap)
            _eyebrow(pdf, x, y, k)
            pdf.set_font("ui", "", size)
            pdf.set_text_color(*INK)
            pdf.set_xy(x, y + 4.6)
            pdf.multi_cell(w, lh, v, align="L")
            bottom = max(bottom, pdf.get_y()) if pdf.page_no() == page else pdf.get_y()
        pdf.set_xy(pdf.l_margin, (y + h) if pdf.page_no() == page else bottom + 3.6)


def _chip_w(pdf: ReportPDF, code: str, title: str, size: float) -> float:
    pdf.set_font("mono", "B", size)
    w = pdf.get_string_width(code)
    if title:
        pdf.set_font("ui", "", size)
        w += 1.5 + pdf.get_string_width(title)
    return w + 4.4


def _chips(pdf: ReportPDF, items, x0: float | None = None, w_max: float | None = None,
           size: float = 7.6, h: float = 5.6, gap: float = 1.6):
    """[(code, title, tone)] as rounded labels, left to right, wrapping."""
    x0 = pdf.l_margin if x0 is None else x0
    w_max = (pdf.w - pdf.r_margin - x0) if w_max is None else w_max
    _ensure(pdf, h)
    x, y = x0, pdf.get_y()
    for code, title, tone in items:
        w = min(_chip_w(pdf, code, title, size), w_max)
        if x > x0 and x + w > x0 + w_max:
            x, y = x0, y + h + gap
            if y + h > pdf.page_break_trigger:
                pdf.add_page()
                y = pdf.get_y()
        fill, ink = TONES[tone]
        pdf.set_fill_color(*fill)
        pdf.rect(x, y, w, h, "F", round_corners=True, corner_radius=1.6)
        pdf.set_text_color(*ink)
        pdf.set_font("mono", "B", size)
        pdf.set_xy(x + 2.2, y)
        pdf.cell(h=h, text=code)
        if title:
            pdf.set_font("ui", "", size)
            room = x + w - 2.2 - (pdf.get_x() + 1.5)
            pdf.set_xy(pdf.get_x() + 1.5, y)
            pdf.cell(h=h, text=_fit(pdf, title, room))
        x += w + gap
    pdf.set_xy(x0, y + h)


def _section_chips(pdf: ReportPDF, codes, titles: dict, tone_of, **kw):
    _chips(pdf, [(c, titles.get(c, ""), tone_of(c)) for c in codes], **kw)


BOX_PAD = (3.8, 4.6, 3.8, 6.2)          # top, right, bottom, left


def _boxed_height(pdf: ReportPDF, text: str, font: str, size: float, lh: float, style: str = "") -> float:
    pdf.set_font(font, style, size)
    inner = pdf.cw - BOX_PAD[1] - BOX_PAD[3]
    return _lines(pdf, inner, lh, plain_tokens(text).strip()) * lh + BOX_PAD[0] + BOX_PAD[2]


def _boxed(pdf: ReportPDF, text: str, font: str = "serif", size: float = 9.8, lh: float = 5.3,
           style: str = "", color=TEXT, bar=BRAND, align: str = "J", label: str | None = None):
    """Text on a tinted panel with a gradient edge, under an optional label that moves
    with it; a panel too long for the page flows on as a plain tinted block."""
    text = plain_tokens(text).strip()
    if not text:
        return
    pad_t, pad_r, pad_b, pad_l = BOX_PAD
    inner = pdf.cw - pad_l - pad_r
    h = _boxed_height(pdf, text, font, size, lh, style)
    head = 5.4 if label else 0
    if pdf.get_y() + head + min(h, 40) > pdf.page_break_trigger:
        pdf.add_page()
    if label:
        _eyebrow(pdf, pdf.l_margin, pdf.get_y(), label)
        pdf.ln(head)
    pdf.set_font(font, style, size)
    y = pdf.get_y()
    pdf.set_text_color(*color)
    if y + h <= pdf.page_break_trigger:
        pdf.set_fill_color(*WASH)
        pdf.rect(pdf.l_margin, y, pdf.cw, h, "F", round_corners=True, corner_radius=2.4)
        gradient(pdf, pdf.l_margin, y, 1.4, h, bar, vertical=True)
        pdf.set_xy(pdf.l_margin + pad_l, y + pad_t)
        pdf.multi_cell(inner, lh, text, align=align)
        pdf.set_xy(pdf.l_margin, y + h)
    else:
        pdf.set_fill_color(*WASH)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(pdf.cw, lh, text, align=align, fill=True,
                       padding=(pad_t, pad_r, pad_b, pad_l), new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _rich(pdf: ReportPDF, paragraphs, font: str, size: float, color, align: str = "J",
          lh: float = 1.45, gap: float = 2.3, token_size: float | None = None):
    """Paragraphs with the corpus's redaction placeholders set as small labels."""
    if not paragraphs:
        return
    token_size = token_size or round(size * 0.8, 1)
    with pdf.text_columns(text_align=align, line_height=lh) as cols:
        for p in paragraphs:
            with cols.paragraph(bottom_margin=gap) as par:
                pos = 0
                for m in _TOKEN.finditer(p):
                    if m.start() > pos:
                        pdf.set_font(font, "", size)
                        pdf.set_text_color(*color)
                        par.write(p[pos:m.start()])
                    pdf.set_font("uim", "", token_size)
                    pdf.set_text_color(*REDACT)
                    par.write(f"[{_LABEL[m.group(1)]}]")
                    pos = m.end()
                if pos < len(p):
                    pdf.set_font(font, "", size)
                    pdf.set_text_color(*color)
                    par.write(p[pos:])


def _bar(pdf: ReportPDF, x, y, w, value, spec, h: float = 1.8):
    v = max(0.0, min(1.0, float(value or 0)))
    pdf.set_fill_color(*LINE)
    pdf.rect(x, y, w, h, "F", round_corners=True, corner_radius=h / 2)
    if v > 0.004:
        gradient(pdf, x, y, max(w * v, h), h, spec, r=h / 2)


def _divider(pdf: ReportPDF, label: str):
    _ensure(pdf, 14)
    y = pdf.get_y() + 1.5
    pdf.set_font("uim", "B", 6.9)
    pdf.set_char_spacing(0.65)
    tw = pdf.get_string_width(label.upper())
    pdf.set_draw_color(*LINE)
    pdf.set_line_width(0.25)
    mid = pdf.l_margin + pdf.cw / 2
    pdf.line(pdf.l_margin, y + 1.7, mid - tw / 2 - 4, y + 1.7)
    pdf.line(mid + tw / 2 + 4, y + 1.7, pdf.w - pdf.r_margin, y + 1.7)
    pdf.set_text_color(*FAINT)
    pdf.set_xy(mid - tw / 2, y)
    pdf.cell(tw, 3.4, label.upper(), align="C")
    pdf.set_char_spacing(0)
    pdf.set_xy(pdf.l_margin, y + 8)


def _table(pdf: ReportPDF, cols, rows, links=None, pad: float = 2.3, lh: float = 4.3):
    """cols: [(title, width, align)]. A cell is (text, font, style, size, colour) or a
    callable(x, y, w, h) that draws itself. Each row links to its detail block."""
    def head():
        y = pdf.get_y()
        for i, (title, w, align) in enumerate(cols):
            x = pdf.l_margin + sum(c[1] for c in cols[:i])
            pdf.set_font("uim", "B", 6.6)
            pdf.set_char_spacing(0.5)
            pdf.set_text_color(*MUTED)
            pdf.set_xy(x + 1.6, y)
            pdf.cell(w - 3.2, 6, title.upper(), align=align)
            pdf.set_char_spacing(0)
        pdf.set_draw_color(*LINE)
        pdf.set_line_width(0.3)
        pdf.line(pdf.l_margin, y + 6.4, pdf.l_margin + sum(c[1] for c in cols), y + 6.4)
        pdf.set_y(y + 6.8)

    _ensure(pdf, 20)
    head()
    for r, row in enumerate(rows):
        n = 1
        for (title, w, align), cell in zip(cols, row):
            if isinstance(cell, tuple):
                text, font, style, size, _ = cell
                pdf.set_font(font, style, size)
                n = max(n, _lines(pdf, w - 3.2, lh, text))
        h = n * lh + 2 * pad
        if pdf.get_y() + h > pdf.page_break_trigger:
            pdf.add_page()
            head()
        y = pdf.get_y()
        if r % 2 == 0:
            pdf.set_fill_color(*WASH)
            pdf.rect(pdf.l_margin, y, sum(c[1] for c in cols), h, "F")
        x = pdf.l_margin
        for (title, w, align), cell in zip(cols, row):
            if isinstance(cell, tuple):
                text, font, style, size, color = cell
                pdf.set_font(font, style, size)
                pdf.set_text_color(*color)
                pdf.set_xy(x + 1.6, y + pad)
                pdf.multi_cell(w - 3.2, lh, text, align=align)
            else:
                cell(x, y, w, h)
            x += w
        if links:
            pdf.link(pdf.l_margin, y, sum(c[1] for c in cols), h, links[r])
        pdf.set_xy(pdf.l_margin, y + h)


# ─────────────────────────────────────────────────────────────────────────────
# Pages
# ─────────────────────────────────────────────────────────────────────────────
def _cover(pdf: ReportPDF, R: dict):
    fir, cfg = R["fir"], R["config"]
    pdf.add_page()
    pdf.image(BytesIO(_cover_art()), x=0, y=0, w=pdf.w, h=COVER_H)
    gradient(pdf, 0, COVER_H - 1.3, pdf.w, 1.3, BRAND)

    L = pdf.l_margin
    _eyebrow(pdf, L, 52, "Case research report", color=(206, 210, 236), size=7.6)
    district, head, tail = _split_id(fir["fir_id"]) if fir["fir_id"] else ("", "Pasted FIR", "")
    # The district prefix only disambiguates, so it is set small and quiet, as in the app.
    size, base = 31.0, 68.2

    def title_width() -> float:
        pdf.set_font("display", "", size * 0.42)
        w = pdf.get_string_width(district) + (0.8 if district else 0)
        pdf.set_font("display", "B", size)
        return w + pdf.get_string_width(head + tail)

    while title_width() > pdf.cw and size > 18:
        size -= 1
    x = L
    if district:
        pdf.set_font("display", "", size * 0.42)
        pdf.set_text_color(170, 176, 204)
        pdf.text(x, base - size * 0.05, district)
        x += pdf.get_string_width(district) + 0.8
    pdf.set_font("display", "B", size)
    pdf.set_text_color(*WHITE)
    pdf.text(x, base, head)
    if tail:
        pdf.set_text_color(255, 182, 39)
        pdf.text(x + pdf.get_string_width(head), base, tail)
    where = [fir.get("police_station"), fir.get("district")]
    sub = " · ".join(b for b in (", ".join(w for w in where if w),
                                 fir.get("occurrence") and f"Offence {fir['occurrence']}") if b)
    if sub:
        pdf.set_font("ui", "", 11.5)
        pdf.set_text_color(226, 229, 244)
        pdf.set_xy(L, 74)
        pdf.cell(h=6, text=sub)
    pdf.set_font("ui", "", 8.6)
    pdf.set_text_color(170, 176, 204)
    pdf.set_xy(L, 82.5 if sub else 75)
    stamp = R["generated"]
    pdf.cell(h=5, text=f"Generated {stamp.day} {stamp:%B %Y, %H:%M}  ·  {fir['source']}")

    # At a glance
    y = COVER_H + 10
    _eyebrow(pdf, L, y, "At a glance")
    y += 6
    best = R["cases"][0] if R["cases"] else None
    stated = sum(1 for w in R["weighted"] if "query FIR" in (w.get("from_firs") or []))
    tiles = [
        ("Similar FIRs", str(len(R["similar_firs"])), f"closest of {cfg['fir_corpus']:,} on record", COOL),
        ("Judgments", str(len(R["cases"])), f"ranked from {cfg['case_corpus']:,}", BRAND),
        ("Best match", _fmt(best["score"]) if best else "–", "relevance of judgment 1", HEAT),
        ("Sections weighed", str(len(R["weighted"])),
         f"{stated} stated in the FIR" if stated else "all inferred from similar FIRs", LEAF),
    ]
    gap, tw, th = 4.0, (pdf.cw - 12) / 4, 27.0
    for i, (label, value, note, spec) in enumerate(tiles):
        x = L + i * (tw + gap)
        pdf.set_fill_color(*WASH)
        pdf.rect(x, y, tw, th, "F", round_corners=True, corner_radius=2.6)
        gradient(pdf, x + 4, y, tw - 8, 1.1, spec, r=0.55)
        _eyebrow(pdf, x + 4, y + 4.4, label, size=6.4)
        pdf.set_font("display", "B", 21)
        pdf.set_text_color(*INK)
        pdf.set_xy(x + 4, y + 8.6)
        pdf.cell(h=9, text=value)
        pdf.set_font("ui", "", 7.2)
        pdf.set_text_color(*MUTED)
        pdf.set_xy(x + 4, y + 19)
        pdf.multi_cell(tw - 8, 3.4, note, align="L")

    # The FIR in brief
    pdf.set_xy(L, y + th + 9)
    _eyebrow(pdf, L, pdf.get_y(), "The FIR")
    pdf.set_y(pdf.get_y() + 6)
    titles = R["titles"]
    note, tone = SOURCE_NOTE.get(fir["section_source"], SOURCE_NOTE["inferred"])
    if fir["sections"]:
        _section_chips(pdf, fir["sections"], titles, lambda c: tone)
        pdf.ln(2.2)
        pdf.set_font("ui", "", 7.8)
        pdf.set_text_color(*MUTED)
        pdf.set_x(L)
        pdf.cell(h=4, text=f"Sections {note[0].lower() + note[1:]}." if fir["section_source"] != "inferred" else note + ".")
        pdf.ln(5.2)
    else:
        pdf.set_font("ui", "", 9)
        pdf.set_text_color(*MUTED)
        pdf.set_x(L)
        pdf.cell(h=5, text="No IPC sections stated: the weighting relies on the similar FIRs alone.")
        pdf.ln(6.5)
    lead = reflow(fir["narrative"])
    lead_text = " ".join(lead)
    if len(lead_text) > 420:
        lead_text = lead_text[:420].rsplit(" ", 1)[0] + " …"
    _boxed(pdf, lead_text, font="kn", size=9.2, lh=5.5, bar=COOL, align="L")

    # How the report was built
    pdf.ln(7)
    _eyebrow(pdf, L, pdf.get_y(), "How LawMate built this report")
    y = pdf.get_y() + 6.5
    facts = round(cfg["alpha"] * 100)
    steps = [
        ("Read the FIR", "Narrative, acts and sections taken from the FIR" + (" with Kannada OCR." if fir.get("ocr") else ".")),
        ("Find similar FIRs", f"The {len(R['similar_firs'])} narratives nearest this one among {cfg['fir_corpus']:,}, "
                              "by multilingual-e5-large similarity."),
        ("Weigh sections", "Sections in the FIR count fully; the rest by how many similar FIRs cite them."),
        ("Rank judgments", f"{facts}% facts similarity and {100 - facts}% weighted-section coverage, "
                           f"across {cfg['case_corpus']:,} judgments."),
    ]
    sw = (pdf.cw - 3 * 5) / 4
    for i, (title, desc) in enumerate(steps):
        x = L + i * (sw + 5)
        gradient(pdf, x, y, 7, 7, BRAND, r=2)
        pdf.set_font("display", "B", 9.5)
        pdf.set_text_color(*WHITE)
        pdf.set_xy(x, y)
        pdf.cell(7, 7, str(i + 1), align="C")
        if i < 3:
            pdf.set_draw_color(*LINE)
            pdf.set_line_width(0.3)
            pdf.line(x + 9, y + 3.5, x + sw + 3, y + 3.5)
        pdf.set_font("uim", "B", 8.8)
        pdf.set_text_color(*INK)
        pdf.set_xy(x, y + 9.5)
        pdf.cell(h=4.5, text=title)
        pdf.set_font("ui", "", 7.5)
        pdf.set_text_color(*MUTED)
        pdf.set_xy(x, y + 14.6)
        pdf.multi_cell(sw, 3.6, desc, align="L")

    # The note sits inside the bottom margin, which would otherwise trigger a page break.
    pdf.set_auto_page_break(False)
    pdf.set_font("ui", "", 6.9)
    pdf.set_text_color(*FAINT)
    pdf.set_xy(L, pdf.h - 24)
    pdf.multi_cell(pdf.cw, 3.4,
                   "LawMate is a research aid. Every FIR and judgment here was retrieved automatically and must be "
                   "read and verified by a qualified legal practitioner before it is relied on. Judgment texts come "
                   "from an anonymised corpus, so names and some references appear as [name], [section], [Act], "
                   "[cited case] and [case no.].", align="L")
    pdf.set_auto_page_break(True, margin=21)


def _toc_pages(pdf: ReportPDF, n_firs: int, n_cases: int) -> int:
    """Pages the contents will take. fpdf2 needs the count up front, and it must match
    the page breaks _render_toc makes, so this walks the entries in the same order."""
    levels = [0, 0] + [1] * n_firs + [0, 0] + [1] * n_cases
    room = pdf.page_break_trigger - pdf.t_margin
    pages, y = 1, TOC_HEAD_H
    for level in levels:
        h = TOC_L0_H if level == 0 else TOC_L1_H
        if y + h > room:
            pages, y = pages + 1, 0
        y += h
    return pages


def _render_toc(pdf: ReportPDF, outline):
    L, R_ = pdf.l_margin, pdf.w - pdf.r_margin
    y = pdf.t_margin
    pdf.set_font("display", "B", 23)
    pdf.set_text_color(*INK)
    pdf.set_xy(L, y)
    pdf.cell(h=11, text="Contents")
    pdf.set_font("ui", "", 9)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(L, y + 12.5)
    pdf.cell(h=5, text="Every entry links to its page. PDF bookmarks follow the same outline.")
    y += TOC_HEAD_H
    for sec, meta in zip(outline, pdf.toc_meta):
        h = TOC_L0_H if sec.level == 0 else TOC_L1_H
        if y + h > pdf.page_break_trigger:
            pdf.add_page()
            y = pdf.t_margin
        page = str(sec.page_number)
        link = pdf.add_link(page=sec.page_number)
        if sec.level == 0:
            y += 1.6
            gradient(pdf, L, y, 6.2, 6.2, BRAND, r=1.7)
            pdf.set_font("display", "B", 8.6)
            pdf.set_text_color(*WHITE)
            pdf.set_xy(L, y)
            pdf.cell(6.2, 6.2, meta["num"], align="C")
            pdf.set_font("uim", "B", 10.4)
            pdf.set_text_color(*INK)
            label, x_text, font = meta["label"], L + 9.5, ("uim", "B", 10.4)
            cy = y + 3.1
        else:
            label, x_text, font = meta["label"], L + 17, ("ui", "", 8.9)
            pdf.set_font("mono", "", 7.4)
            pdf.set_text_color(*FAINT)
            pdf.set_xy(L + 8, y)
            pdf.cell(7, TOC_L1_H, meta["rank"], align="R")
            cy = y + TOC_L1_H / 2
        pdf.set_font("mono", "B", 8.6)
        pw = pdf.get_string_width(page)
        score = meta.get("score")
        pdf.set_font("mono", "", 7.4)
        sw = pdf.get_string_width(score) + 4 if score else 0
        pdf.set_font(*font)
        label = _fit(pdf, label, R_ - pw - sw - 8 - x_text)
        pdf.set_text_color(*(INK if sec.level == 0 else TEXT))
        pdf.set_xy(x_text, cy - 2.6)
        pdf.cell(h=5.2, text=label)
        x_dots = pdf.get_x() + 2.2
        pdf.set_draw_color(*FAINT)
        pdf.set_line_width(0.35)
        pdf.set_dash_pattern(dash=0.01, gap=1.25)
        pdf.line(x_dots, cy + 1.2, R_ - pw - sw - 2.4, cy + 1.2)
        pdf.set_dash_pattern()
        if score:
            pdf.set_font("mono", "", 7.4)
            pdf.set_text_color(*MUTED)
            pdf.set_xy(R_ - pw - sw, cy - 2.6)
            pdf.cell(sw - 2, 5.2, score, align="R")
        pdf.set_font("mono", "B", 8.6)
        pdf.set_text_color(*INK)
        pdf.set_xy(R_ - pw, cy - 2.6)
        pdf.cell(pw, 5.2, page, align="R")
        pdf.link(L, y, R_ - L, h, link)
        y += h if sec.level else TOC_L0_H - 1.6


def _input_section(pdf: ReportPDF, R: dict):
    fir, titles = R["fir"], R["titles"]
    pdf.section("1. Input FIR", 0, num="1", label="Input FIR")
    intro = {
        "pdf": "Read from the uploaded FIR PDF"
               + (". Its embedded text layer is unusable, so the narrative was recovered with Kannada OCR."
                  if fir.get("ocr") else "."),
        "sample": "A sample FIR from the LawMate corpus.",
        "text": "Narrative pasted into LawMate. No structured FIR fields were supplied.",
    }[fir["origin"]]
    _opener(pdf, "01", "Input FIR", intro)
    _kv(pdf, [
        ("FIR", fir.get("fir_id")), ("Crime No.", fir.get("crime_no")),
        ("Police station", fir.get("police_station")), ("District", fir.get("district")),
        ("Sub-division", fir.get("subdivision")), ("FIR registered", fir.get("fir_date")),
        ("Offence", fir.get("occurrence")), ("Place", fir.get("place")),
    ])
    _kv(pdf, [("Act & section, as written", fir.get("act_section")),
              ("Read from", fir.get("source") if fir["origin"] != "text" else "")])

    _eyebrow(pdf, pdf.l_margin, pdf.get_y(), "Sections used for retrieval")
    pdf.ln(5.4)
    note, tone = SOURCE_NOTE.get(fir["section_source"], SOURCE_NOTE["inferred"])
    if fir["sections"]:
        _section_chips(pdf, fir["sections"], titles, lambda c: tone)
        pdf.ln(2)
        pdf.set_font("ui", "", 7.8)
        pdf.set_text_color(*MUTED)
        pdf.set_x(pdf.l_margin)
        pdf.cell(h=4, text=note + ".")
        pdf.ln(4)
    else:
        pdf.set_font("ui", "", 9)
        pdf.set_text_color(*MUTED)
        pdf.set_x(pdf.l_margin)
        pdf.cell(h=5, text="None stated in the FIR. The section weights rely on the similar FIRs alone.")
        pdf.ln(5)
    bns = fir.get("bns_translated") or {}
    if bns or fir.get("bns_unmapped"):
        pdf.ln(2)
        pdf.set_font("ui", "", 8.2)
        pdf.set_text_color(*TEXT)
        pdf.set_x(pdf.l_margin)
        parts = [f"BNS {b} → IPC {', '.join(i)}" for b, i in bns.items()]
        if fir.get("bns_unmapped"):
            parts.append(f"no IPC equivalent for BNS {', '.join(fir['bns_unmapped'])}")
        pdf.multi_cell(pdf.cw, 4.2, "Charged under the Bharatiya Nyaya Sanhita; matched to judgments through "
                       "IPC equivalents: " + "; ".join(parts) + ".", align="L")
    pdf.ln(5)

    people = [("Victims", "\n".join(fir.get("victims") or [])), ("Accused", "\n".join(fir.get("accused") or []))]
    if any(v for _, v in people):
        _kv(pdf, people)
    mentions = fir.get("mentions") or {}
    if fir["origin"] == "text" and any(mentions.values()):
        _kv(pdf, [("Dates mentioned", ", ".join(mentions.get("dates") or [])),
                  ("Crime numbers mentioned", ", ".join(mentions.get("crime_numbers") or [])),
                  ("Times mentioned", ", ".join(mentions.get("times") or []))], cols=3)

    _boxed(pdf, "\n".join(reflow(fir["narrative"])), font="kn", size=10, lh=6.2, bar=COOL, label="Narrative")


def _similar_section(pdf: ReportPDF, R: dict):
    firs, titles, cfg = R["similar_firs"], R["titles"], R["config"]
    own = set(R["fir"]["sections"])
    pdf.new_page("Similar FIRs")
    pdf.section("2. Similar FIRs", 0, num="2", label="Similar FIRs")
    _opener(pdf, "02", "Similar FIRs",
            f"The {len(firs)} FIRs on record whose narratives read most like this one, in rank order: "
            f"cosine similarity of multilingual-e5-large embeddings across {cfg['fir_corpus']:,} FIRs. "
            "Their sections feed the weights in section 3. Sections this FIR shares are marked in green.")
    if not firs:
        pdf.set_font("ui", "", 9.5)
        pdf.set_text_color(*MUTED)
        pdf.cell(h=6, text="No similar FIRs were retrieved.")
        return

    links = [pdf.add_link() for _ in firs]

    def sim_cell(f):
        def draw(x, y, w, h):
            pdf.set_font("mono", "B", 8.4)
            pdf.set_text_color(*INK)
            pdf.set_xy(x + 1.6, y + 2.3)
            pdf.cell(w - 3.2, 4.3, _fmt(f.get("similarity")), align="R")
            _bar(pdf, x + 1.6, y + 7.4, w - 3.2, f.get("similarity"), COOL, h=1.3)
        return draw

    def id_cell(fir_id: str, width: float) -> str:
        # Too long for one line: break after the district prefix, not mid-number.
        pdf.set_font("mono", "B", 8)
        return fir_id if pdf.get_string_width(fir_id) <= width else fir_id.replace("_", "_\n", 1)

    rows = []
    for i, f in enumerate(firs):
        where = ", ".join(b for b in (_s(f.get("police_station")), _s(f.get("district"))) if b)
        rows.append([
            (str(i + 1), "mono", "B", 8.4, MUTED),
            (id_cell(_s(f.get("fir_id")), 49 - 3.2), "mono", "B", 8, INK),
            (where or "–", "ui", "", 8.4, TEXT),
            (_s(f.get("date")) or "–", "ui", "", 8.4, TEXT),
            (", ".join(f.get("sections") or []) or "–", "mono", "", 7.8, TEXT),
            sim_cell(f),
        ])
    _table(pdf, [("#", 9, "L"), ("FIR", 49, "L"), ("Station · District", 46, "L"), ("Offence date", 22, "L"),
                 ("Sections", 28, "L"), ("Similarity", 20, "R")], rows, links)
    pdf.ln(9)

    for i, f in enumerate(firs):
        _fir_block(pdf, f, i, links[i], titles, own)


def _chips_height(pdf: ReportPDF, items, w_max: float, size: float = 7.6, h: float = 5.6, gap: float = 1.6) -> float:
    if not items:
        return 0.0
    x, rows = 0.0, 1
    for code, title, _ in items:
        w = min(_chip_w(pdf, code, title, size), w_max)
        if x > 0 and x + w > w_max:
            rows, x = rows + 1, 0.0
        x += w + gap
    return rows * h + (rows - 1) * gap


def _fir_block(pdf: ReportPDF, f: dict, i: int, link: int, titles: dict, own: set):
    L, rx = pdf.l_margin, pdf.w - pdf.r_margin
    meta = "  ·  ".join(b for b in (
        ", ".join(b for b in (_s(f.get("police_station")), _s(f.get("district"))) if b),
        _s(f.get("subdivision")), _s(f.get("date")) and f"Offence {_s(f.get('date'))}",
        _s(f.get("crime_no")) and f"Crime No. {_s(f.get('crime_no'))}") if b)
    chips = [(c, titles.get(c, ""), "match" if c in own else "plain") for c in f.get("sections") or []]
    people = "   ·   ".join(
        ([f"Victims: {'; '.join(f['victims'])}"] if f.get("victims") else [])
        + ([f"Accused: {'; '.join(f['accused'])}"] if f.get("accused") else []))
    narrative = "\n".join(reflow(f.get("narrative", "")))

    # Keep the block on one page when it fits on one; otherwise keep at least the
    # heading with the start of the narrative.
    pdf.set_font("ui", "", 8.4)
    head_h = 11.6 + _lines(pdf, pdf.cw - 12.5, 4.2, meta) * 4.2 + 3
    head_h += (_chips_height(pdf, chips, pdf.cw) + 2.6) if chips else 0
    pdf.set_font("ui", "", 8.2)
    head_h += (_lines(pdf, pdf.cw, 4.2, people) * 4.2 + 1.6) if people else 0
    head_h += 1.2
    box_h = _boxed_height(pdf, narrative, "kn", 9.6, 5.9) if narrative else 0
    whole = head_h + box_h
    _ensure(pdf, whole if whole <= pdf.page_break_trigger - pdf.t_margin else head_h + 40)

    pdf.set_link(link, y=pdf.get_y(), page=pdf.page_no())
    pdf.section(f"#{i + 1} {f.get('fir_id')}", 1, num="", rank=f"#{i + 1}", label=_s(f.get("fir_id")),
                score=_fmt(f.get("similarity")))
    y = pdf.get_y()
    gradient(pdf, L, y, 9, 9, COOL, r=2.4)
    pdf.set_font("display", "B", 10.5)
    pdf.set_text_color(*WHITE)
    pdf.set_xy(L, y)
    pdf.cell(9, 9, str(i + 1), align="C")
    pdf.set_font("mono", "B", 12)
    pdf.set_text_color(*INK)
    pdf.set_xy(L + 12.5, y)
    pdf.cell(h=9, text=_fit(pdf, _s(f.get("fir_id")), pdf.cw - 12.5 - 50))
    _eyebrow(pdf, rx - 46, y + 1.2, "Similarity", size=6.2)
    pdf.set_font("display", "B", 15)
    pdf.set_text_color(*INK)
    pdf.set_xy(rx - 22, y - 0.6)
    pdf.cell(22, 7.4, _fmt(f.get("similarity")), align="R")
    _bar(pdf, rx - 46, y + 7.6, 46, f.get("similarity"), COOL, h=1.5)
    pdf.set_font("ui", "", 8.4)
    pdf.set_text_color(*MUTED)
    pdf.set_xy(L + 12.5, y + 11.6)
    pdf.multi_cell(pdf.cw - 12.5, 4.2, meta, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    if chips:
        _chips(pdf, chips)
        pdf.ln(2.6)
    if people:
        pdf.set_font("ui", "", 8.2)
        pdf.set_text_color(*TEXT)
        pdf.set_x(L)
        pdf.multi_cell(pdf.cw, 4.2, people, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1.6)
    pdf.ln(1.2)
    _boxed(pdf, narrative, font="kn", size=9.6, lh=5.9, bar=COOL)
    pdf.ln(8)


def _weights_section(pdf: ReportPDF, R: dict):
    weighted, titles = R["weighted"], R["titles"]
    k = len(R["similar_firs"])
    pdf.new_page("Section weights")
    pdf.section("3. Section weights", 0, num="3", label="Section weights")
    intro = (f"This FIR states no sections, so every weight here is inferred: the share of the {k} similar FIRs "
             "that cite the section." if R["fir"]["section_source"] == "inferred" else
             f"Sections stated in the FIR carry full weight (1.00). Every other section is weighted by the share "
             f"of the {k} similar FIRs that cite it.")
    _opener(pdf, "03", "Section weights",
            intro + " A judgment's section coverage is the share of this weight it accounts for.")
    if not weighted:
        pdf.set_font("ui", "", 9.5)
        pdf.set_text_color(*MUTED)
        pdf.cell(h=6, text="No sections to weigh.")
        return

    def weight_cell(w):
        def draw(x, y, cw, h):
            v = float(w.get("weight") or 0)
            _bar(pdf, x + 1.6, y + h / 2 - 0.9, cw - 15, v, HEAT if "query FIR" in (w.get("from_firs") or []) else BRAND)
            pdf.set_font("mono", "B", 8.4)
            pdf.set_text_color(*INK)
            pdf.set_xy(x + cw - 12.2, y + h / 2 - 2.2)
            pdf.cell(10.6, 4.4, f"{v:.2f}", align="R")
        return draw

    rows = []
    for w in weighted:
        src = w.get("from_firs") or []
        stated = "query FIR" in src
        n = len([s for s in src if s != "query FIR"])
        basis = ("In the FIR" + (f" · cited by {n} of {k}" if n else "")) if stated else f"Cited by {n} of {k} similar FIRs"
        cited = ", ".join(s for s in src if s != "query FIR")
        rows.append([
            (str(w.get("section")), "mono", "B", 9.4, INK),
            (titles.get(str(w.get("section")), "") or "Untitled section", "ui", "", 8.6, TEXT),
            weight_cell(w),
            (basis + (f"\n{cited}" if cited else ""), "ui", "", 7.6, MUTED),
        ])
    _table(pdf, [("Section", 18, "L"), ("Offence", 58, "L"), ("Weight", 40, "L"), ("Basis", 58, "L")], rows, pad=2.6)


def _cases_section(pdf: ReportPDF, R: dict):
    cases, titles, cfg = R["cases"], R["titles"], R["config"]
    facts = round(cfg["alpha"] * 100)
    pdf.new_page("Retrieved judgments")
    pdf.section("4. Retrieved judgments", 0, num="4", label="Retrieved judgments")
    _opener(pdf, "04", "Retrieved judgments",
            f"The {len(cases)} judgments ranked most relevant among {cfg['case_corpus']:,}. Relevance is "
            f"{facts}% facts similarity and {100 - facts}% weighted-section coverage, each scaled across the "
            "200 judgments closest in facts. Each judgment follows in full, starting on its own page.")
    if not cases:
        pdf.set_font("ui", "", 9.5)
        pdf.set_text_color(*MUTED)
        pdf.cell(h=6, text="No judgments were retrieved.")
        return

    links = [pdf.add_link() for _ in cases]

    def score_cell(c):
        def draw(x, y, w, h):
            pdf.set_font("mono", "B", 8.4)
            pdf.set_text_color(*INK)
            pdf.set_xy(x + 1.6, y + 2.3)
            pdf.cell(w - 3.2, 4.3, _fmt(c.get("score")), align="R")
            _bar(pdf, x + 1.6, y + 7.4, w - 3.2, c.get("score"), BRAND, h=1.3)
        return draw

    rows = []
    for c in cases:
        kind = {"reported": "  · reported", "statute": "  · statute text"}.get(c.get("kind"), "")
        rows.append([
            (str(c.get("rank")), "mono", "B", 8.4, MUTED),
            (display_title(c) + kind, "ui", "", 8.5, INK),
            score_cell(c),
            (_fmt(c.get("semantic_similarity")), "mono", "", 8, TEXT),
            (_fmt(c.get("section_coverage")), "mono", "", 8, TEXT),
            (", ".join(c.get("matched_sections") or []) or "–", "mono", "", 7.8, TEXT),
        ])
    _table(pdf, [("#", 9, "L"), ("Judgment", 83, "L"), ("Relevance", 21, "R"), ("Facts", 16, "R"),
                 ("Sections", 17, "R"), ("Shared", 28, "L")], rows, links)
    pdf.ln(4)
    pdf.set_font("ui", "", 7.6)
    pdf.set_text_color(*MUTED)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.cw, 3.8, "Facts: cosine similarity between this FIR's narrative and the judgment. Sections: "
                   "share of the section weight the judgment covers. Shared: sections the judgment has in common "
                   "with the weighted list.", align="L")

    own = set(R["fir"]["sections"])
    for i, c in enumerate(cases):
        _judgment(pdf, c, i, len(cases), links[i], titles, own)


def _judgment(pdf: ReportPDF, c: dict, i: int, n: int, link: int, titles: dict, own: set):
    title = display_title(c)
    pdf.new_page(f"Judgment {i + 1} of {n}")
    pdf.set_link(link, y=pdf.get_y(), page=pdf.page_no())
    pdf.section(f"#{i + 1} {title}", 1, num="", rank=f"#{i + 1}", label=title, score=_fmt(c.get("score")))
    L, rx = pdf.l_margin, pdf.w - pdf.r_margin
    y = pdf.get_y()

    _eyebrow(pdf, L, y, f"Judgment {i + 1:02d} of {n:02d}", color=(170, 30, 110))
    kind = {"reported": ("Reported judgment · headnote", "cool"), "statute": ("Statute text, not a judgment", "rani")}
    if c.get("kind") in kind:
        label, tone = kind[c["kind"]]
        pdf.set_font("uim", "B", 6.9)
        pdf.set_char_spacing(0.65)
        x_tag = L + pdf.get_string_width(f"JUDGMENT {i + 1:02d} OF {n:02d}") + 4
        pdf.set_char_spacing(0)
        pdf.set_font("ui", "B", 7)
        tw = pdf.get_string_width(label) + 4.4
        fill, ink = TONES[tone]
        pdf.set_fill_color(*fill)
        pdf.rect(x_tag, y - 0.6, tw, 4.6, "F", round_corners=True, corner_radius=1.4)
        pdf.set_text_color(*ink)
        pdf.set_xy(x_tag + 2.2, y - 0.6)
        pdf.cell(h=4.6, text=label)
    pdf.set_font("mono", "", 7)
    pdf.set_text_color(*FAINT)
    pdf.set_xy(L, y)
    pdf.cell(pdf.cw, 3.4, f"Corpus id {c.get('doc_id')}", align="R")

    pdf.set_xy(L, y + 6)
    pdf.set_font("display", "B", 17)
    pdf.set_text_color(*(MUTED if title == "Untitled judgment" else INK))
    pdf.multi_cell(pdf.cw, 7.6, title, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # scores
    y = pdf.get_y()
    pdf.set_fill_color(*WASH)
    pdf.rect(L, y, pdf.cw, 19, "F", round_corners=True, corner_radius=2.6)
    metrics = [("Relevance", c.get("score"), BRAND), ("Facts similarity", c.get("semantic_similarity"), COOL),
               ("Section coverage", c.get("section_coverage"), HEAT)]
    mw = (pdf.cw - 10) / 3
    for j, (label, v, spec) in enumerate(metrics):
        x = L + 5 + j * mw
        _eyebrow(pdf, x, y + 3.6, label, size=6.3)
        pdf.set_font("display", "B", 15 if j == 0 else 13)
        pdf.set_text_color(*INK)
        pdf.set_xy(x, y + 7.4)
        pdf.cell(h=6.4, text=_fmt(v))
        _bar(pdf, x + 17, y + 10, mw - 26, v, spec, h=1.6)
    pdf.set_xy(L, y + 25)

    _eyebrow(pdf, L, pdf.get_y(), "Shares with this FIR")
    pdf.ln(5.4)
    matched = c.get("matched_sections") or []
    if matched:
        _section_chips(pdf, matched, titles, lambda s: "stated" if s in own else "match")
    else:
        pdf.set_font("ui", "", 8.8)
        pdf.set_text_color(*MUTED)
        pdf.set_x(L)
        pdf.cell(h=5, text="No shared sections: retrieved on the facts alone.")
        pdf.ln(5)
    pdf.ln(4)
    cites = [s for s in (c.get("sections") or []) if s]
    acts = [a for a in (c.get("acts") or []) if a]
    _kv(pdf, [("Sections cited in the judgment", ", ".join(cites)), ("Acts", "; ".join(acts))],
        size=8.6, lh=4.4)

    reporter = c.get("reporter") or {}
    if reporter:
        fields = [("Petitioner", "petitioner"), ("Respondent", "respondent"),
                  ("Date of judgment", "date_of_judgment"), ("Bench", "bench"), ("Citation", "citation")]
        subject = plain_tokens(_s(reporter.get("act")))
        # Without a HEADNOTE label the reporter's summary runs on inside the subject.
        long_subject = len(subject) > 240
        _kv(pdf, [(k, plain_tokens(_s(reporter.get(f)))) for k, f in fields]
            + ([] if long_subject else [("Subject", subject)]), size=8.8, lh=4.5)
        if long_subject:
            _boxed(pdf, subject, size=9.6, lh=5.2, bar=COOL, label="Subject")
            pdf.ln(5)
        if reporter.get("headnote"):
            _boxed(pdf, _s(reporter["headnote"]), size=9.6, lh=5.2, bar=COOL, label="Headnote")
            pdf.ln(5)

    passage = _s(c.get("excerpt") or c.get("facts"))
    if passage and c.get("kind") != "statute":
        _boxed(pdf, passage, size=9.6, lh=5.2, style="I", bar=BRAND, label="Key passage, as shown in LawMate")
        pdf.ln(5)

    paras = c.get("paragraphs") or []
    start = min(max(int(c.get("start") or 0), 0), len(paras))
    _divider(pdf, "Full text" if c.get("kind") != "statute" else "Statute text")
    if not paras:
        pdf.set_font("ui", "", 9)
        pdf.set_text_color(*MUTED)
        pdf.set_x(L)
        pdf.multi_cell(pdf.cw, 4.6, "The full text of this judgment is not in the corpus; the passage above is "
                       "all LawMate holds.", align="L")
        return
    if start:
        _rich(pdf, paras[:start], "ui", 8.3, MUTED, align="L", lh=1.38, gap=1.4)
        pdf.ln(3)
    _rich(pdf, paras[start:], "serif", 10.2, TEXT, align="J", lh=1.48, gap=2.4)
    pdf.ln(2)
    _ensure(pdf, 12)
    pdf.set_font("ui", "", 7.4)
    pdf.set_text_color(*FAINT)
    pdf.set_x(L)
    pdf.cell(pdf.cw, 5, f"End of judgment {i + 1}", align="C")


def render(R: dict) -> tuple[bytes, int]:
    """The report as PDF bytes, with its page count."""
    fir = R["fir"]
    pdf = ReportPDF(f"FIR {fir['fir_id']}" if fir["fir_id"] else "Pasted FIR")
    label = fir["fir_id"] or "pasted FIR"
    pdf.set_title(f"LawMate case report: {label}")
    pdf.set_author("LawMate")
    pdf.set_creator("LawMate")
    pdf.set_subject("Input FIR, similar FIRs, section weights and retrieved judgments")
    pdf.set_keywords(["LawMate", "FIR", "IPC", "judgments", "case research"])
    pdf.set_lang("en-IN")

    _cover(pdf, R)
    pdf.new_page("Contents")
    # The placeholder breaks to a fresh page itself, and section 1 starts on it.
    pdf.running = "Input FIR"
    pdf.insert_toc_placeholder(_render_toc, pages=_toc_pages(pdf, len(R["similar_firs"]), len(R["cases"])))
    _input_section(pdf, R)
    _similar_section(pdf, R)
    _weights_section(pdf, R)
    _cases_section(pdf, R)
    blob = bytes(pdf.output())
    return blob, pdf.pages_count
