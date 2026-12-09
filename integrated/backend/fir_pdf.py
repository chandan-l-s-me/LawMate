"""Read a Karnataka State Police FIR PDF into the structure the pipeline expects.

Two extraction paths are needed, because one part of these PDFs is unreadable by
ordinary means:

- **Latin-script fields** (Act & Section, district, PS, crime number, dates, the
  accused and victim tables) come from the embedded text layer, via the project's
  existing `YEARWISE-FIR/extract_acts_sections.py` — the same code that produced the
  `acts_and_sections` column of the training corpus, so the notation matches.

- **The Kannada narrative** (§10, "F.I.R Contents") has to be OCR'd. These PDFs embed
  a legacy Kannada font whose ToUnicode map is broken: the text layer comes out with
  every vowel sign stripped, measured at a matra ratio of 0.002 against 0.371 for the
  training corpus. Embedding that would be embedding noise. Rendering the page at 300
  DPI and running Tesseract with `-l kan` recovers it at 0.360 — statistically
  indistinguishable from the corpus.

Requires the `pdftoppm` (poppler) and `tesseract` binaries, with Kannada traineddata.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "YEARWISE-FIR"))

from extract_acts_sections import process_pdf  # noqa: E402  (path set above)

KANNADA = re.compile(r"[ಀ-೿]")
MATRA = re.compile(r"[ಾ-್]")
# Kannada digits (೦-೯) sit in the same block as the letters. They must be excluded
# when judging whether a line is Kannada prose: running a Kannada OCR model over the
# page's English headings returns strings of Kannada digits, which would otherwise
# score as perfectly Kannada and be kept.
KANNADA_LETTER = re.compile(r"[ಀ-೥ೱ-೿]")
# A whole token of Kannada digits, e.g. the "೨೧೨೧" a table rule reads as.
KANNADA_DIGITS_ONLY = re.compile(r"(?<!\S)[೦-೯]+(?!\S)")
# 300 DPI loses roughly 60% of the narrative: Tesseract silently drops whole lines
# it cannot segment, and Kannada conjuncts need the extra resolution. Measured against
# a hand-transcribed page, character recall goes 0.394 -> 0.974 moving to 400. 600 gives
# no further recall and costs more time.
OCR_DPI = 400
# Word-box confidence floor for the sparse pass, and how far a word's vertical
# centre may sit from a line's before it is treated as starting a new one.
OCR_MIN_CONF = 30
LINE_TOLERANCE = 0.6
# The narrative sometimes runs onto the following page, so one extra page is OCR'd
# and kept only if it actually carries Kannada.
OCR_EXTRA_PAGES = 1


class PDFExtractionError(RuntimeError):
    pass


def _require(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        raise PDFExtractionError(
            f"'{binary}' is not installed. The Kannada narrative cannot be recovered "
            f"without it (install poppler and tesseract with Kannada traineddata)."
        )
    return path


def kannada_ratio(text: str) -> float:
    letters = KANNADA.findall(text or "")
    return len(letters) / max(len(text or ""), 1)


def matra_ratio(text: str) -> float:
    """Share of Kannada characters that are vowel signs. Healthy text sits near 0.37;
    a broken font mapping drives it toward zero, which is the signal that the text
    layer is unusable and OCR is required."""
    letters = KANNADA.findall(text or "")
    if not letters:
        return 0.0
    return len(MATRA.findall("".join(letters))) / len(letters)


def _text_layer(pdf: Path) -> list[str]:
    """Per-page text from the embedded layer. Reliable for Latin script only."""
    out = subprocess.run([_require("pdftotext"), "-layout", str(pdf), "-"],
                         capture_output=True, text=True, timeout=120)
    return out.stdout.split("\f")


# §10 in reading order: everything between the "F.I.R Contents" heading and §11.
SECTION_10 = re.compile(
    r"F\.?\s*I\.?\s*R\.?\s*Contents[^\n]*\n(.*?)(?=\n\s*11\.\s*(?:\(a\)|Action)|\Z)",
    re.IGNORECASE | re.DOTALL)
# Below this the §10 text is the broken legacy-font case (measured 0.002); healthy
# Kannada prose sits near 0.37.
HEALTHY_MATRA = 0.25
MIN_LAYER_NARRATIVE = 100


def text_layer_narrative(pdf: Path) -> str:
    """§10 straight from the embedded text, when that text is real Kannada.

    Many police PDFs use the legacy font with a broken ToUnicode map, and those must
    be OCR'd. Not all do: a PDF whose §10 text already has healthy vowel signs carries
    the exact narrative, and OCR can only add misreadings to it (stray heading glyphs,
    dropped conjuncts) that shift the embedding and change which FIRs and judgments
    are retrieved. So the text layer is used when §10 itself passes the matra test,
    and OCR is the path for everything else.
    """
    raw = subprocess.run([_require("pdftotext"), str(pdf), "-"],
                         capture_output=True, text=True, timeout=120).stdout
    m = SECTION_10.search(raw.replace("\f", "\n"))
    if not m:
        return ""
    body = _kannada_lines(m.group(1))
    if matra_ratio(body) < HEALTHY_MATRA:
        return ""
    # The PDF wraps lines to the box width; the narrative is one paragraph.
    return re.sub(r"\s+", " ", body).strip()


def occurrence_fields(layer_text: str) -> dict:
    """When the offence happened, from §3 of the text layer.

    Not the same thing as the FIR's date, which is when the report was registered.
    Reports are routinely filed after the fact — across the corpus the two differ in
    more than half of FIRs, in one case by four years — so a draft written from the
    FIR date states the wrong date of occurrence.

    Read from `pdftotext -layout` rather than from the pypdf text the rest of the
    header uses, because pypdf does not keep this table's cells with their headings:
    it emits all four labels and then all four values, and in an order that does not
    correspond, so there is no reliable way to tell a From value from a To value.
    The laid-out text keeps each value on the same line as its label.
    """
    out = {"occurrence_date": "", "occurrence_to_date": "", "occurrence_time": ""}
    row = re.search(
        r"From\s*Date\s*:\s*([0-9]{2}/[0-9]{2}/[0-9]{4})"
        r"(?:.*?To\s*Date\s*:\s*([0-9]{2}/[0-9]{2}/[0-9]{4}))?",
        layer_text, flags=re.IGNORECASE)
    if row:
        out["occurrence_date"] = row.group(1)
        # Kept only when the offence spans a period rather than a moment, so a draft
        # does not state a single day for a continuing course of conduct.
        if row.group(2) and row.group(2) != row.group(1):
            out["occurrence_to_date"] = row.group(2)
    tm = re.search(r"From\s*Time\s*:\s*([0-9]{1,2}:[0-9]{2})", layer_text,
                   flags=re.IGNORECASE)
    if tm:
        out["occurrence_time"] = tm.group(1)
    return out


def _narrative_pages(pages: list[str]) -> list[int]:
    """1-based page numbers holding §10. Falls back to whichever page carries the most
    Kannada, since the heading itself is occasionally mangled."""
    for i, page in enumerate(pages, start=1):
        if re.search(r"F\.?\s*I\.?\s*R\.?\s*Contents", page, re.IGNORECASE):
            return list(range(i, min(i + 1 + OCR_EXTRA_PAGES, len(pages) + 1)))
    if not pages:
        return []
    best = max(range(1, len(pages) + 1), key=lambda i: len(KANNADA.findall(pages[i - 1])))
    return [best]


def _render_page(pdf: Path, page: int, workdir: Path) -> Path | None:
    stem = workdir / f"p{page}"
    subprocess.run([_require("pdftoppm"), "-r", str(OCR_DPI), "-f", str(page),
                    "-l", str(page), "-png", str(pdf), str(stem)],
                   capture_output=True, timeout=240)
    images = sorted(workdir.glob(f"p{page}*.png"))
    return images[0] if images else None


def _ocr_block(image: Path, workdir: Path, page: int) -> str:
    """Tesseract in block mode (--psm 6), the original path."""
    out_stem = workdir / f"o{page}"
    subprocess.run([_require("tesseract"), str(image), str(out_stem),
                    "-l", "kan", "--psm", "6"], capture_output=True, timeout=300)
    txt = out_stem.with_suffix(".txt")
    return txt.read_text(encoding="utf-8", errors="ignore") if txt.exists() else ""


def _ocr_sparse(image: Path) -> str:
    """Tesseract in sparse mode (--psm 11), with lines rebuilt from word boxes.

    `--psm 6` assumes the page is one uniform block of text. An FIR page is a form:
    numbered headings, two tables, then the narrative. Where the layout does not fit
    that assumption Tesseract drops lines outright — on the FIR this was written
    against, three of six narrative lines never appeared in its output, taking the
    accused's name, the vehicle number and the "ಕೆಎಂ" that makes a bare "2-3" a
    distance rather than a count.

    `--psm 11` makes no layout assumption and finds the text, but returns it as
    fragments with no line structure. The lines are put back here from the TSV word
    boxes: words are grouped by the vertical centre of their box and ordered by the
    horizontal one, which is layout-independent and so survives the form furniture.
    """
    out = subprocess.run([_require("tesseract"), str(image), "-", "-l", "kan",
                          "--psm", "11", "tsv"],
                         capture_output=True, text=True, timeout=300).stdout
    words = []
    for row in out.splitlines()[1:]:
        f = row.split("\t")
        if len(f) < 12 or not f[11].strip():
            continue
        try:
            conf, left, top, height = float(f[10]), int(f[6]), int(f[7]), int(f[9])
        except ValueError:
            continue
        # Below this, most of what survives is the form's rules and stamps read as
        # stray glyphs. Measured across the corpus, 30 recovers the most prose.
        if conf < OCR_MIN_CONF:
            continue
        words.append({"text": f[11], "left": left, "mid": top + height / 2,
                      "height": height})
    if not words:
        return ""

    words.sort(key=lambda w: (w["mid"], w["left"]))
    typical = sorted(w["height"] for w in words)[len(words) // 2]
    tolerance = typical * LINE_TOLERANCE
    lines, current = [], [words[0]]
    centre = words[0]["mid"]
    for word in words[1:]:
        if abs(word["mid"] - centre) <= tolerance:
            current.append(word)
        else:
            lines.append(current)
            current = [word]
        centre = sum(w["mid"] for w in current) / len(current)
    lines.append(current)

    return "\n".join(
        " ".join(w["text"] for w in sorted(line, key=lambda w: w["left"]))
        for line in lines
    )


def _ocr_page(pdf: Path, page: int, workdir: Path) -> str:
    """OCR one page both ways and keep whichever recovered more Kannada prose.

    Neither mode wins everywhere: on a page whose narrative really is one clean
    block, `--psm 6` reads it more accurately; where the form's tables intrude,
    `--psm 11` is the only one that sees all the lines. Measured over the corpus the
    gap runs both ways and is large in both directions, so the choice is made per
    page on the result rather than fixed in advance. Scoring uses the same prose
    filter the caller applies, so the winner is the one that survives it best.
    """
    image = _render_page(pdf, page, workdir)
    if not image:
        return ""
    candidates = [_ocr_block(image, workdir, page), _ocr_sparse(image)]
    return max(candidates, key=lambda t: len(_kannada_lines(t)))


def _kannada_lines(ocr_text: str, min_ratio: float = 0.30, min_matra: float = 0.15,
                   max_matra: float = 0.50, min_len: int = 6) -> str:
    """Keep only lines that read as Kannada prose.

    Two tests, because one is not enough. The ratio test drops English form furniture.
    The matra test drops the remaining noise: OCR'ing an English heading with a Kannada
    model yields Kannada digits and stray glyphs that pass a naive script check but
    carry almost no vowel signs, whereas real prose sits near 0.37.
    """
    kept = []
    for line in ocr_text.splitlines():
        # Kannada digits are what the form's rules and box numbers read as. They
        # carry no meaning here and would otherwise reach the translator as words.
        line = KANNADA_DIGITS_ONLY.sub(" ", line)
        line = re.sub(r"\s{2,}", " ", line).strip()
        # Only 1-5 character fragments are discarded here. A longer cut-off looks
        # tempting because narrative lines are long, but it silently ate real sentence
        # endings -- a closing "ಇರುತ್ತದೆ" is 8 characters -- which is what made the
        # extracted text look truncated. The ratio and matra tests below do the real
        # filtering; this one only removes specks.
        if len(line) < min_len:
            continue
        letters = KANNADA_LETTER.findall(line)
        if len(letters) / max(len(line), 1) < min_ratio:
            continue
        mr = len(MATRA.findall("".join(letters))) / max(len(letters), 1)
        if mr < min_matra:
            continue
        # Every vowel sign needs a base consonant, so real prose cannot be mostly
        # matras; measured lines run 0.32-0.43. Misread signatures and stamps come
        # back as runs of viramas and vowel signs and sit above 0.55.
        if mr > max_matra:
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def format_acts_and_sections(act_to_sections: dict[str, list[str]]) -> str:
    """Render as '[Act:{s1,s2}, Act2:{s3}]' — the exact notation the FIR corpus and the
    pipeline's parser expect, so a PDF upload and a corpus row are interchangeable."""
    if not act_to_sections:
        return ""
    parts = [f"{act}:{{{','.join(secs)}}}" for act, secs in act_to_sections.items() if secs]
    return "[" + ", ".join(parts) + "]" if parts else ""


def extract_fir_pdf(pdf_path: str | Path) -> dict:
    """Parse one FIR PDF. Returns the narrative plus every structured field, and
    reports how the Kannada was obtained so the caller can show it."""
    pdf = Path(pdf_path)
    if not pdf.exists():
        raise PDFExtractionError(f"No such file: {pdf}")

    try:
        meta = process_pdf(pdf)
    except Exception as exc:
        raise PDFExtractionError(f"Could not read the PDF structure: {exc}") from exc

    pages = _text_layer(pdf)
    layer_text = "\n".join(pages)
    layer_matra = matra_ratio(layer_text)
    occurrence = occurrence_fields(layer_text)

    narrative, method = "", "none"
    targets = _narrative_pages(pages)
    layer_narrative = text_layer_narrative(pdf)
    if len(layer_narrative) >= MIN_LAYER_NARRATIVE:
        narrative, method, targets = layer_narrative, "text-layer", []
    elif targets:
        with tempfile.TemporaryDirectory(prefix="firocr-") as tmp:
            work = Path(tmp)
            chunks = [_kannada_lines(_ocr_page(pdf, p, work)) for p in targets]
        narrative = "\n\n".join(c for c in chunks if c).strip()
        method = "ocr"

    # Only fall back to the text layer if OCR produced nothing AND the layer is not
    # the broken-font case — otherwise we would hand the model stripped-vowel noise.
    if not narrative and layer_matra > 0.20:
        narrative = _kannada_lines(layer_text)
        method = "text-layer"

    return {
        "fir_id": meta.get("fir_id", ""),
        "crime_no": meta.get("crime_no", ""),
        "police_station": meta.get("ps", ""),
        "district": meta.get("district", ""),
        "subdivision": meta.get("subdivision", ""),
        "fir_date": meta.get("fir_date", ""),
        # The offence date, which is what a draft should state. Falls back to the
        # registration date only when §3 could not be read.
        # Falls back to the registration date only when §3 could not be read.
        "occurrence_date": occurrence["occurrence_date"] or meta.get("fir_date", ""),
        "occurrence_to_date": occurrence["occurrence_to_date"],
        "occurrence_time": occurrence["occurrence_time"],
        "place": meta.get("address", ""),
        "act_section_block": meta.get("act_section_block", ""),
        "acts_and_sections": format_acts_and_sections(meta.get("act_to_sections", {})),
        "acts": meta.get("acts", []),
        "sections": meta.get("sections", []),
        "accused": meta.get("accused_rows", []),
        "victims": meta.get("victim_rows", []),
        "narrative": narrative,
        "extraction": {
            "narrative_source": method,
            "pages_ocrd": targets,
            "text_layer_matra_ratio": round(layer_matra, 3),
            "narrative_matra_ratio": round(matra_ratio(narrative), 3),
            "narrative_chars": len(narrative),
            "text_layer_usable": layer_matra > 0.20,
        },
    }
