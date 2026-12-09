"""Word export for stage 5 — the court document around the model's paragraphs.

Ported from `step5_app.py` with the layout unchanged: the same court header, parties
table, subject line, verification, affidavit and signature blocks, all built with
python-docx. That scaffolding was written against templates a legal practitioner
supplied, so it is the part of the output that should NOT be touched casually.

Worth understanding about the division of labour here: the model writes only the
numbered paragraphs. Everything else on the page — headings, the cause title, the
verification clause, the affidavit — is assembled deterministically from the fields
below. That matters twice over. It means a draft the model ended early still comes out
as a complete document, and it means the formulaic parts a court checks first cannot be
hallucinated.

The document is described once, as a list of layout blocks (`layout`), and rendered
twice: to Word here (`render_docx`) and to HTML by the Draft tab, which fetches the
same blocks from `/api/draft/preview`. So the page on screen is the page that
downloads; the two cannot drift apart.

The list of authorities from stage 4 is appended as its own section when supplied, set
apart from the pleading, and labelled with where it came from.

    pip install python-docx
"""
from __future__ import annotations

import re
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor


def set_font(run, name="Times New Roman", size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_centered(doc, text, font_size=12, bold=False, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size=font_size, bold=bold)
    return p


def add_para(doc, text, indent=False, space_after=6, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.left_indent = Inches(0.5)
    run = p.add_run(text)
    set_font(run, size=12, bold=bold)
    return p


def _margins(doc):
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)


def _properties(doc, title: str):
    # python-docx otherwise stamps every file "python-docx" as its author.
    props = doc.core_properties
    props.author = "LawMate"
    props.last_modified_by = "LawMate"
    props.title = title
    props.comments = "AI-generated draft. Review by a qualified legal practitioner before filing."


# ─────────────────────────────────────────────────────────────────────────────
# Layout: the document as data
# ─────────────────────────────────────────────────────────────────────────────
# Block types (all sizes and spacing in points, as in Word):
#   heading    centred bold line                       text, size, after
#   spacer     empty paragraph                         after
#   parties    boxed two-column cause-title table      rows: [{left, right}]
#   para       justified paragraph                     text, bold, after
#   body       one paragraph of the draft itself       text
#   signature  unboxed two-column place/date block     left, right, align_left
#   page_break
#   note       one retrieved-authority line            text

def _heading(text, size=12, after=6):
    return {"type": "heading", "text": text, "size": size, "after": after}


def _para(text, after=6, bold=False):
    return {"type": "para", "text": text, "after": after, "bold": bold}


def _spacer(after):
    return {"type": "spacer", "after": after}


def _body(draft_text: str) -> list[dict]:
    """The draft's numbered paragraphs, one per non-empty line."""
    return [{"type": "body", "text": line.strip()}
            for line in (draft_text or "").strip().split("\n") if line.strip()]


def _authorities(authorities: str) -> list[dict]:
    """Stage 4's judgments, on their own page after the pleading.

    Kept visually separate and explicitly labelled: these are retrieval results for the
    advocate to check, not authorities the drafter has read and relied on. Presenting
    them as part of the pleading would misrepresent what they are.
    """
    if not (authorities or "").strip():
        return []
    blocks = [
        {"type": "page_break"},
        _heading("ANNEXURE — RETRIEVED AUTHORITIES", size=13, after=4),
        _para("The following judgments were retrieved by automated search on the statutory "
              "sections above. They have not been read, summarised or relied upon by the "
              "drafter, and must be verified before citation.", after=10),
    ]
    for line in authorities.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("LIST OF AUTHORITIES") or line.startswith("(retrieved"):
            continue
        blocks.append({"type": "note", "text": line})
    return blocks


def _sections(ipc_sections) -> list[str]:
    """'IPC 498A, IPC 34' -> ['498A', '34']. The drafting context labels every section
    `IPC n` for the model; on the page the Code is already named beside the numbers."""
    parts = (re.sub(r"^IPC\s*", "", p.strip(), flags=re.IGNORECASE)
             for p in str(ipc_sections or "").split(","))
    return [p for p in parts if p]


def _complaint_subject(ipc_sections) -> str:
    secs = _sections(ipc_sections)
    if not secs:
        return "A CRIMINAL COMPLAINT UNDER SECTIONS [SECTIONS] OF THE INDIAN PENAL CODE, 1860."
    if len(secs) == 1:
        return f"A CRIMINAL COMPLAINT UNDER SECTION {secs[0]} OF THE INDIAN PENAL CODE, 1860."
    listed = ", ".join(secs[:-1]) + " AND " + secs[-1]
    return f"A CRIMINAL COMPLAINT UNDER SECTIONS {listed} OF THE INDIAN PENAL CODE, 1860."


def _bail_sections(ipc_sections) -> str:
    secs = _sections(ipc_sections)
    return f"{', '.join(secs)} IPC" if secs else "[SECTIONS] IPC"


DISCLAIMER = (
    "NOTE: Fields marked [IN BRACKETS] are placeholders to be filled in by the advocate "
    "before filing. This draft was generated by LawMate, an AI drafting assistant, and "
    "must be reviewed by a qualified legal practitioner."
)


def complaint_layout(draft_text, police_station, district, date_str, ipc_sections,
                     complainant_name, accused_name, court_name, authorities: str = "") -> dict:
    complainant = complainant_name if complainant_name else "[COMPLAINANT NAME]"
    accused = accused_name if accused_name else "[ACCUSED NAME]"
    blocks = [
        _heading("CRIMINAL COMPLAINT", size=14, after=4),
        _heading(f"IN THE COURT OF {court_name.upper()}", size=12, after=4),
        _heading(f"AT {district.upper()}", size=12, after=10),
        _spacer(4),
        {"type": "parties", "rows": [
            {"left": f"{complainant}\nPolice Station: {police_station}, {district}",
             "right": "Complainant"},
            {"left": f"Versus\n\n{accused}", "right": "Accused"},
        ]},
        _spacer(6),
        _para(_complaint_subject(ipc_sections), bold=True, after=10),
        _para("Respected Sir / Ma'am,", after=6),
        _para("The above-named complainant most respectfully submits as under:", after=10),
        *_body(draft_text),
        _spacer(10),
        {"type": "signature", "left": f"Place: {district}\nDate: {date_str}",
         "right": "Complainant\nThrough Advocate", "align_left": True},
        _spacer(6),
        _para("VERIFICATION", bold=True, after=4),
        _para(f"I, {complainant}, the "
              f"complainant above-named do hereby solemnly verify that the contents of the above "
              f"complaint are true and correct to the best of my knowledge and belief and nothing "
              f"material has been concealed therein.", after=10),
        _para(f"Verified at {district} on {date_str}.", after=20),
        _para("Complainant", after=4),
        _para(DISCLAIMER, after=4),
        *_authorities(authorities),
    ]
    return {"title": "Criminal Complaint", "blocks": blocks}


def bail_layout(draft_text, police_station, district, date_str, ipc_sections,
                applicant_name, crime_no, court_name, authorities: str = "") -> dict:
    applicant = applicant_name if applicant_name else "[APPLICANT NAME]"
    blocks = [
        _heading("ANTICIPATORY BAIL APPLICATION", size=14, after=4),
        _heading("UNDER SECTION 438, Cr.P.C.", size=12, after=4),
        _heading(f"BEFORE THE HON'BLE COURT OF {court_name.upper()}", size=12, after=10),
        _spacer(4),
        {"type": "parties", "rows": [
            {"left": f"{applicant}\nP.S.: {police_station}, {district}",
             "right": "...Applicant"},
            {"left": (f"Versus\n\nState of Karnataka\n"
                      f"Case/Crime No.: {crime_no if crime_no else '[CRIME NO.]'}\n"
                      f"Under Section: {_bail_sections(ipc_sections)}\n"
                      f"P.S.: {police_station}, District: {district}"),
             "right": "...Respondent"},
        ]},
        _spacer(6),
        _para("To", after=2),
        _para("The Hon'ble Judge,", after=2),
        _para(f"{court_name}, {district}.", after=10),
        _para("The humble applicant most respectfully showeth as under:", after=10),
        *_body(draft_text),
        _spacer(10),
        _para("It is certified that this is the first Anticipatory Bail Application of the "
              "applicant. No other Anticipatory Bail Application has been filed either in this "
              "Hon'ble Court or in any other Court.", after=10),
        {"type": "signature", "left": f"Place: {district}\nDate: {date_str}",
         "right": "Advocate for Applicant", "align_left": False},
        _spacer(20),
        _heading("AFFIDAVIT", size=13, after=4),
        _para(f"I, {applicant}, the applicant "
              f"above-named do hereby solemnly affirm and state on oath as under:", after=8),
        _para("1. That the deponent is the applicant in the above case and as such is fully "
              "acquainted with the facts of the case.", after=6),
        _para("2. That the contents of the aforesaid Anticipatory Bail Application are true and "
              "correct to the best of my knowledge and belief.", after=6),
        _para("3. That no other bail application of any kind on behalf of the applicant has been "
              "filed in this Court or before any other Court.", after=10),
        _para(f"Verified at {district} on {date_str}.", after=20),
        _para("Deponent", after=4),
        _para(DISCLAIMER, after=4),
        *_authorities(authorities),
    ]
    return {"title": "Anticipatory Bail Application", "blocks": blocks}


# ─────────────────────────────────────────────────────────────────────────────
# Rendering to Word
# ─────────────────────────────────────────────────────────────────────────────
def render_docx(page: dict) -> BytesIO:
    doc = Document()
    _margins(doc)
    _properties(doc, page["title"])

    for b in page["blocks"]:
        kind = b["type"]
        if kind == "heading":
            add_centered(doc, b["text"], font_size=b["size"], bold=True, space_after=b["after"])
        elif kind == "spacer":
            doc.add_paragraph().paragraph_format.space_after = Pt(b["after"])
        elif kind == "para":
            add_para(doc, b["text"], bold=b["bold"], space_after=b["after"])
        elif kind == "body":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.left_indent = Inches(0.3)
            set_font(p.add_run(b["text"]), size=12)
        elif kind == "parties":
            rows = b["rows"]
            table = doc.add_table(rows=1, cols=2)
            table.style = "Table Grid"
            table.columns[0].width = Inches(4.5)
            table.columns[1].width = Inches(1.5)
            table.cell(0, 0).text = rows[0]["left"]
            table.cell(0, 1).text = rows[0]["right"]
            for row in rows[1:]:
                cells = table.add_row().cells
                cells[0].text = row["left"]
                cells[1].text = row["right"]
        elif kind == "signature":
            sig = doc.add_table(rows=1, cols=2)
            sig.columns[0].width = Inches(3)
            sig.columns[1].width = Inches(3)
            sig.cell(0, 0).text = b["left"]
            sig.cell(0, 1).text = b["right"]
            if b.get("align_left"):
                for cell in sig.rows[0].cells:
                    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif kind == "page_break":
            doc.add_page_break()
        elif kind == "note":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.left_indent = Inches(0.3)
            set_font(p.add_run(b["text"]), size=11)
        else:
            raise ValueError(f"Unknown layout block: {kind}")

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf


def export_criminal_complaint(draft_text, police_station, district, date_str,
                              ipc_sections, complainant_name, accused_name, court_name,
                              authorities: str = "") -> BytesIO:
    return render_docx(complaint_layout(draft_text, police_station, district, date_str,
                                        ipc_sections, complainant_name, accused_name,
                                        court_name, authorities))


def export_anticipatory_bail(draft_text, police_station, district, date_str,
                             ipc_sections, applicant_name, crime_no, court_name,
                             authorities: str = "") -> BytesIO:
    return render_docx(bail_layout(draft_text, police_station, district, date_str,
                                   ipc_sections, applicant_name, crime_no, court_name,
                                   authorities))


def layout(doc_type: str, **kw) -> dict:
    """The document for `doc_type` as layout blocks. The two documents take different
    party fields, which is why they are separate functions rather than one with a pile
    of optional arguments."""
    common = dict(
        draft_text=kw.get("draft", ""),
        police_station=kw.get("police_station", ""),
        district=kw.get("district", ""),
        date_str=kw.get("date", ""),
        ipc_sections=kw.get("ipc_sections", ""),
        court_name=kw.get("court_name", "Judicial Magistrate First Class"),
        authorities=kw.get("authorities", ""),
    )
    if doc_type == "criminal_complaint":
        return complaint_layout(**common,
                                complainant_name=kw.get("complainant_name", ""),
                                accused_name=kw.get("accused_name", ""))
    return bail_layout(**common,
                       applicant_name=kw.get("complainant_name", ""),
                       crime_no=kw.get("crime_no", ""))


def build(doc_type: str, **kw) -> BytesIO:
    """The finished Word document for `doc_type`."""
    return render_docx(layout(doc_type, **kw))
