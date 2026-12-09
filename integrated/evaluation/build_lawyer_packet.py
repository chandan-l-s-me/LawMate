"""Build the blind lawyer-evaluation packet for LawMate's FIR -> judgment retrieval.

    python build_lawyer_packet.py          (from integrated/evaluation)

1. Selects FIRs from the held-out FIR test split, which the search index never saw. The
   selection uses corpus coverage and narrative quality only, fixed before any retrieval
   runs, so no variant is favoured: a small corpus cannot serve every kind of FIR, and the
   evaluation is scoped to the kinds it can.
2. Retrieves the top judgments for each FIR with four variants:
     A  sections only        the FIR's own sections, ranked over the whole corpus
     B  facts only           similarity of the FIR narrative to the judgment
     C  sections + facts     the FIR's own sections and facts, no similar-FIR weighting
     D  LawMate              sections weighted across similar FIRs, plus facts
3. Pools and blinds the candidates, and writes:

   lawyer_packet/                          give this folder to the lawyer
     LawMate_Evaluation_Booklet.pdf        protocol, FIRs and candidates (Parts A-C)
     LawMate_Judgments_Full_Text.pdf       every candidate judgment in full, by code
     LawMate_Grading_Sheet.xlsx            where the grades go
   _reveal_key_DO_NOT_SHARE.csv            which variant found which candidate
   fir_selection.csv                       the FIRs chosen and the counts behind them
"""
from __future__ import annotations

import collections
import random
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))

from judgment_text import classify, excerpt, reading_view  # noqa: E402
from pipeline import (  # noqa: E402
    ROOT, IntegratedPipeline, WeightedSection, parse_acts_and_sections,
)
import report_pdf as rp  # noqa: E402
from fpdf.enums import XPos, YPos  # noqa: E402

SEED = 2026
DEPTH = 5                      # judgments per variant that are pooled
FIR_K = 5                      # similar FIRs, as in the app
ALPHA = 0.5
MIN_KANNADA_CHARS = 400        # a narrative long enough to judge
MIN_SIGN_RATIO = 0.25          # legible OCR: Kannada vowel signs per Kannada character
MIN_MAIN_SECTION_JUDGMENTS = 20
GENERIC = {"34", "149", "120B", "109", "114", "511", "201"}

VARIANTS = {"A": "Sections only", "B": "Facts only", "C": "FIR sections + facts",
            "D": "LawMate: similar-FIR weighting + facts"}

# Offence types in priority order (an FIR takes the first that matches) and how many
# FIRs each contributes. Shortfalls go to the types with the most eligible FIRs.
CATEGORIES = [
    ("Murder / attempt to murder", {"302", "307", "304"}, 3),
    ("Cruelty / dowry", {"498A", "304B"}, 3),
    ("Sexual offences against women", {"354", "354A", "354B", "354D", "509", "376"}, 3),
    ("Cheating / breach of trust", {"420", "406", "409", "467", "468", "471"}, 4),
    ("Theft / house-breaking / robbery", {"379", "380", "454", "457", "392", "411"}, 5),
    ("Rioting / unlawful assembly", {"143", "147", "148"}, 3),
    ("Road accident", {"279", "337", "338", "304A"}, 5),
    ("Hurt / intimidation", {"323", "324", "325", "326", "504", "506", "341"}, 4),
]

OUT = HERE / "lawyer_packet"


# ─────────────────────────────────────────────────────────────────────────────
# 1. Selection
# ─────────────────────────────────────────────────────────────────────────────
def sign_ratio(text: str) -> tuple[int, float]:
    kn = [c for c in str(text) if "ಀ" <= c <= "೿"]
    signs = sum(1 for c in kn if "ಾ" <= c <= "್")
    return len(kn), signs / max(len(kn), 1)


def category(sections: set[str]) -> str | None:
    for name, keys, _ in CATEGORIES:
        if sections & keys:
            return name
    return None


def select_firs(test: pd.DataFrame, cited_by: collections.Counter) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    for _, r in test.iterrows():
        _, secs = parse_acts_and_sections(r["acts_and_sections"])
        n_kn, ratio = sign_ratio(r["kannada_text"])
        main = [s for s in secs if s not in GENERIC]
        rows.append({
            "fir_id": r["fir_id"], "sections": " ".join(sorted(secs)), "category": category(secs),
            "kannada_chars": n_kn, "sign_ratio": round(ratio, 3),
            "least_cited_section": min((cited_by[s] for s in secs), default=0),
            "main_section_judgments": max((cited_by[s] for s in main), default=0),
            "police_station": r.get("police_station", ""), "district": r.get("district", ""),
        })
    d = pd.DataFrame(rows)
    d["eligible"] = ((d["sections"] != "") & d["category"].notna()
                     & (d["kannada_chars"] >= MIN_KANNADA_CHARS) & (d["sign_ratio"] >= MIN_SIGN_RATIO)
                     & (d["least_cited_section"] >= 1) & (d["main_section_judgments"] >= MIN_MAIN_SECTION_JUDGMENTS))
    elig = d[d["eligible"]]

    targets = {name: n for name, _, n in CATEGORIES}
    available = elig["category"].value_counts().to_dict()
    spare = 0
    for name in targets:
        short = max(0, targets[name] - available.get(name, 0))
        targets[name] -= short
        spare += short
    for name in sorted(targets, key=lambda n: -available.get(n, 0)):
        if not spare:
            break
        extra = min(spare, available.get(name, 0) - targets[name])
        targets[name] += extra
        spare -= extra

    rng = random.Random(SEED)
    chosen, per_station = [], collections.Counter()
    for name, _, _ in CATEGORIES:
        pool = sorted(elig[elig["category"] == name]["fir_id"])
        rng.shuffle(pool)
        picked = 0
        for fir_id in pool:
            station = elig.loc[elig["fir_id"] == fir_id, "police_station"].iloc[0]
            if picked == targets[name] or per_station[station] >= 2:
                continue
            chosen.append(fir_id)
            per_station[station] += 1
            picked += 1
    summary = pd.DataFrame({"category": [c for c, _, _ in CATEGORIES]})
    summary["eligible"] = summary["category"].map(available).fillna(0).astype(int)
    summary["chosen"] = summary["category"].map(collections.Counter(d.set_index("fir_id").loc[chosen, "category"])).fillna(0).astype(int)
    return d[d["fir_id"].isin(chosen)].set_index("fir_id").loc[chosen].reset_index(), summary


# ─────────────────────────────────────────────────────────────────────────────
# 2. Retrieval with the four variants
# ─────────────────────────────────────────────────────────────────────────────
class Variants:
    def __init__(self, eng: IntegratedPipeline):
        self.eng = eng
        meta = eng.case_meta
        self.kind = {str(d): classify(eng.case_text.get(str(d), ""), str(t)) for d, t in zip(meta["doc_id"], meta["title"])}
        self.secs = list(meta["_secs"])
        self.doc_ids = [str(d) for d in meta["doc_id"]]

    def _top(self, cases: list[dict]) -> list[str]:
        return [c["doc_id"] for c in cases if self.kind[c["doc_id"]] != "statute"][:DEPTH]

    def run(self, text: str, acts: str) -> dict:
        eng = self.eng
        own = set(eng.extract(text, acts).sections)
        own_w = [WeightedSection(s, 1, 1.0, ["query FIR"]) for s in sorted(own)]

        scored = []
        for pos, (doc, secs) in enumerate(zip(self.doc_ids, self.secs)):
            shared = len(own & secs)
            if shared and self.kind[doc] != "statute":
                scored.append((-shared / len(own), -shared / len(own | secs), pos, doc))
        scored.sort()

        full = eng.run(text, acts, FIR_K, 40, ALPHA)
        return {
            "A": [doc for *_, doc in scored[:DEPTH]],
            "B": self._top(eng.similar_cases(own_w, text, 40, 1.0)),
            "C": self._top(eng.similar_cases(own_w, text, 40, ALPHA)),
            "D": self._top(full["cases"]),
            "similar_firs": full["similar_firs"],
            "weighted": full["weighted_sections"],
            "own": sorted(own),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 3. Documents
# ─────────────────────────────────────────────────────────────────────────────
class EvalPDF(rp.ReportPDF):
    def __init__(self, label: str):
        super().__init__(label)

    def footer(self):
        if self.page_no() == 1:
            return
        y = self.h - 13.6
        rp.gradient(self, self.l_margin, y, self.cw, 0.5, rp.BRAND)
        self.set_font("ui", "", 7.4)
        self.set_text_color(*rp.MUTED)
        self.set_xy(self.l_margin, y + 2)
        self.cell(self.cw * 0.7, 4.2, f"LawMate  ·  {self.fir_label}")
        self.set_xy(self.l_margin + self.cw * 0.5, y + 2)
        self.cell(self.cw * 0.5, 4.2, f"Page {self.page_no()} of {{nb}}", align="R")


def para(pdf: EvalPDF, text: str, size: float = 9.6, color=rp.TEXT, lh: float = 5.0, style: str = ""):
    pdf.set_font("ui", style, size)
    pdf.set_text_color(*color)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.cw, lh, text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def heading(pdf: EvalPDF, text: str, size: float = 13, gap: float = 3):
    rp._ensure(pdf, 18)
    pdf.ln(gap)
    pdf.set_font("display", "B", size)
    pdf.set_text_color(*rp.INK)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.cw, size * 0.5, text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1.5)


def bullets(pdf: EvalPDF, items: list[str], size: float = 9.4):
    for item in items:
        rp._ensure(pdf, 8)
        y = pdf.get_y()
        pdf.set_fill_color(*rp.RANI)
        pdf.rect(pdf.l_margin + 1, y + 1.9, 1.3, 1.3, "F", round_corners=True, corner_radius=0.65)
        pdf.set_font("ui", "", size)
        pdf.set_text_color(*rp.TEXT)
        pdf.set_xy(pdf.l_margin + 5, y)
        pdf.multi_cell(pdf.cw - 5, 4.9, item, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1)


SCALE = [
    ("3", "Highly relevant", "Directly on point for this FIR: the same offence and closely similar facts or "
     "the same legal question. You would cite it or rely on it when handling this matter, for bail, "
     "discharge, framing of charge, trial, quashing or sentence."),
    ("2", "Relevant", "The same offence and a comparable situation. Worth reading for this matter, "
     "though not decisive."),
    ("1", "Marginal", "The same broad area of law, such as the same Act or a related offence, but "
     "different facts or a different issue. Unlikely to help."),
    ("0", "Not relevant", "A different offence or subject. Would not help with this FIR."),
]


def scale_table(pdf: EvalPDF):
    for grade, name, desc in SCALE:
        pdf.set_font("ui", "", 9)
        h = max(rp._lines(pdf, pdf.cw - 46, 4.6, desc) * 4.6 + 5, 13)
        rp._ensure(pdf, h + 2)
        y = pdf.get_y()
        pdf.set_fill_color(*rp.WASH)
        pdf.rect(pdf.l_margin, y, pdf.cw, h, "F", round_corners=True, corner_radius=2)
        rp.gradient(pdf, pdf.l_margin + 3, y + (h - 9) / 2, 9, 9, rp.BRAND, r=2.2)
        pdf.set_font("display", "B", 12)
        pdf.set_text_color(*rp.WHITE)
        pdf.set_xy(pdf.l_margin + 3, y + (h - 9) / 2)
        pdf.cell(9, 9, grade, align="C")
        pdf.set_font("uim", "B", 9.6)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(pdf.l_margin + 15, y + 2.5)
        pdf.cell(26, 4.6, name)
        pdf.set_font("ui", "", 9)
        pdf.set_text_color(*rp.TEXT)
        pdf.set_xy(pdf.l_margin + 43, y + 2.5)
        pdf.multi_cell(pdf.cw - 46, 4.6, desc, align="L")
        pdf.set_xy(pdf.l_margin, y + h + 2)


def build_appendix(codes: list[tuple[str, str]], eng: IntegratedPipeline, titles: dict) -> tuple[bytes, dict]:
    """Every candidate judgment in full, in code order; returns the PDF and start pages."""
    pdf = EvalPDF("Judgments in full")
    pages = {}
    pdf.new_page("Judgments in full")
    rp._opener(pdf, "J", "Candidate judgments in full",
               "Every judgment in the booklet, once, in code order. Use it when a key passage is not enough "
               "to grade. Names and some references are redacted in the source corpus and appear as [name], "
               "[section], [Act], [cited case] or [case no.].")
    for code, doc_id in codes:
        view = eng.judgment(doc_id) or {}
        title = rp.display_title({"title": view.get("title", ""), "kind": view.get("kind"),
                                  "excerpt": excerpt(eng.case_text.get(doc_id, ""), view.get("title", ""))})
        pdf.new_page(f"{code}  ·  {title}"[:90])
        pages[code] = pdf.page_no()
        rp._eyebrow(pdf, pdf.l_margin, pdf.get_y(), f"Judgment {code}", color=(170, 30, 110))
        pdf.ln(5.5)
        pdf.set_font("display", "B", 15)
        pdf.set_text_color(*rp.INK)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(pdf.cw, 6.8, title, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)
        rp._kv(pdf, [("Sections cited", ", ".join(map(str, view.get("sections") or []))),
                     ("Acts", "; ".join(view.get("acts") or []))], size=8.6, lh=4.4)
        reporter = view.get("reporter") or {}
        if reporter.get("headnote"):
            rp._boxed(pdf, reporter["headnote"], size=9.4, lh=5.1, bar=rp.COOL, label="Headnote")
            pdf.ln(4)
        paras = view.get("paragraphs") or []
        start = min(max(int(view.get("start") or 0), 0), len(paras))
        rp._divider(pdf, "Full text")
        if start:
            rp._rich(pdf, paras[:start], "ui", 8.2, rp.MUTED, align="L", lh=1.36, gap=1.3)
            pdf.ln(2)
        rp._rich(pdf, paras[start:], "serif", 10, rp.TEXT, align="J", lh=1.46, gap=2.2)
    return bytes(pdf.output()), pages


def build_booklet(firs: list[dict], cand: dict, pages: dict, titles: dict, n_pairs: int, n_b: int, n_c: int,
                  fir_note: str = "real Karnataka FIRs, in Kannada", extra_rules: list[str] | None = None,
                  intro: str | None = None) -> bytes:
    pdf = EvalPDF("Lawyer evaluation")
    pdf.set_title("LawMate: lawyer evaluation of retrieved judgments")
    pdf.set_author("LawMate")

    # Cover
    pdf.add_page()
    pdf.image(rp.BytesIO(rp._cover_art()), x=0, y=0, w=pdf.w, h=rp.COVER_H)
    rp.gradient(pdf, 0, rp.COVER_H - 1.3, pdf.w, 1.3, rp.BRAND)
    L = pdf.l_margin
    rp._eyebrow(pdf, L, 52, "Blind relevance evaluation", color=(206, 210, 236), size=7.6)
    pdf.set_font("display", "B", 28)
    pdf.set_text_color(*rp.WHITE)
    pdf.text(L, 68, "Judgments for Kannada FIRs")
    pdf.set_font("ui", "", 11)
    pdf.set_text_color(226, 229, 244)
    pdf.set_xy(L, 75)
    pdf.cell(h=6, text="An evaluation booklet for a practising advocate")
    y = rp.COVER_H + 10
    parts_bc = bool(n_b or n_c)
    tiles = [("FIRs", str(len(firs)), fir_note, rp.COOL),
             ("Judgments to grade", str(n_pairs), "Part A, on a 0–3 scale", rp.BRAND)]
    if parts_bc:
        tiles += [("Similar FIRs", str(n_b), "Part B, on a 0–2 scale", rp.HEAT),
                  ("Section checks", str(n_c), "Part C, yes or no", rp.LEAF)]
    tw = (pdf.cw - 4 * (len(tiles) - 1)) / len(tiles)
    for i, (label, value, note, spec) in enumerate(tiles):
        x = L + i * (tw + 4)
        pdf.set_fill_color(*rp.WASH)
        pdf.rect(x, y, tw, 27, "F", round_corners=True, corner_radius=2.6)
        rp.gradient(pdf, x + 4, y, tw - 8, 1.1, spec, r=0.55)
        rp._eyebrow(pdf, x + 4, y + 4.4, label, size=6.4)
        pdf.set_font("display", "B", 21)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(x + 4, y + 8.6)
        pdf.cell(h=9, text=value)
        pdf.set_font("ui", "", 7.2)
        pdf.set_text_color(*rp.MUTED)
        pdf.set_xy(x + 4, y + 19)
        pdf.multi_cell(tw - 8, 3.4, note, align="L")
    pdf.set_xy(L, y + 36)
    heading(pdf, "What we are asking", 12, 0)
    para(pdf, intro or (
              "LawMate is a research system. It reads a Kannada FIR and retrieves Indian criminal judgments "
              "that an advocate handling that FIR might want to read. We are testing several ways of doing "
              "this, and only a practising lawyer can tell us which judgments would actually help. Every "
              "judgment in this booklet was found by at least one method, but you are not told which one. "
              "Please grade each judgment purely on whether it would help with the FIR."))
    pdf.ln(3)
    heading(pdf, "In this folder", 12, 0)
    bullets(pdf, [
        "This booklet: how to grade, then the FIRs and their candidate judgments"
        + (" (Part A), then Parts B and C." if parts_bc else "."),
        "LawMate_Judgments_Full_Text.pdf: every candidate judgment in full, by code, for when a key "
        "passage is not enough.",
        "LawMate_Grading_Sheet.xlsx: one row for each grade, with drop-down choices. Return this file.",
    ])
    pdf.ln(2)
    para(pdf, f"Expected time: about {max(1, round(n_pairs * 1.3 / 60 + (n_b + n_c) * 0.5 / 60))} hours, which can be "
              "split across sessions." + (" Please finish Part A before you start Parts B and C." if parts_bc else ""),
         size=9.2, color=rp.MUTED)

    # Protocol
    pdf.new_page("How to grade")
    rp._opener(pdf, "01", "How to grade Part A",
               "For each FIR you will see its Kannada narrative and the sections it was registered under, "
               "followed by the candidate judgments, each identified by a code such as J-047.")
    scale_table(pdf)
    pdf.ln(3)
    heading(pdf, "Ground rules", 12)
    bullets(pdf, [
        "Ask one question: would this judgment help an advocate dealing with this FIR? Consider the "
        "offence, the facts and the legal issues the matter is likely to raise.",
        "Grade each judgment against its own FIR only, and independently of the others. Several "
        "candidates can deserve the same grade, and an FIR can have none above 1.",
        "The same judgment may appear under two FIRs. Grade it separately each time.",
        "Read the key passage first. If it does not settle the grade, look the code up in the "
        "full-text file; the booklet gives its page.",
        "Do not use outside search, and do not consult another grader. The court, the date and how "
        "well-known a judgment is matter only where they change its usefulness to this FIR.",
        "Names and some references were removed from the source texts before we received them. They "
        "appear as [name], [section], [Act], [cited case] or [case no.]. Do not mark a judgment "
        "down for this.",
        "If you are unsure between two grades, choose the lower one and add a short note.",
    ] + list(extra_rules or []))
    if not parts_bc:
        heading(pdf, "Returning your grades", 12)
        para(pdf, "Fill in the GRADE column of every row in the grading sheet. The NOTE column is optional. "
                  "Return the sheet to the research team: ______________________________________")
    if parts_bc:
      pdf.new_page("How to grade")
      rp._opener(pdf, "02", "Parts B and C",
                 "Two short tasks about the steps LawMate takes before it searches for judgments. Do these "
                 "only after Part A is complete.")
      heading(pdf, "Part B: similar FIRs (0–2)", 12, 0)
      para(pdf, "For each FIR, LawMate finds the five FIRs on record that read most like it. Grade each one:")
      bullets(pdf, ["2: the same kind of incident and offence.",
                    "1: related, such as the same broad offence in different circumstances.",
                    "0: a different kind of incident."])
      heading(pdf, "Part C: sections suggested from similar FIRs (yes / no)", 12)
      para(pdf, "Some sections were not stated in the FIR but were cited by at least two of its similar FIRs. "
                "LawMate gives them weight when it ranks judgments. For each one, answer Yes if it is worth "
                "considering for the FIR on its facts, or No if it does not apply.")
      heading(pdf, "Returning your grades", 12)
      para(pdf, "Fill in the GRADE column of every row in the grading sheet. The NOTE column is optional. "
                "Return the sheet to the research team: ______________________________________")

    # Part A
    pdf.new_page("Part A")
    pdf.section("Part A: FIRs and candidate judgments", 0, num="A", label="Part A")
    rp._opener(pdf, "A", "FIRs and candidate judgments",
               f"{len(firs)} FIRs. Grade every candidate under its FIR in the sheet's Part A tab, using the "
               "row whose code matches, for example F07-J-047.")
    for f in firs:
        pdf.new_page(f"Part A  ·  {f['code']}")
        pdf.section(f"{f['code']}  {f['category']}", 1, num="", rank=f["code"], label=f["category"])
        y = pdf.get_y()
        rp.gradient(pdf, pdf.l_margin, y, 15, 11, rp.COOL, r=2.6)
        pdf.set_font("display", "B", 12)
        pdf.set_text_color(*rp.WHITE)
        pdf.set_xy(pdf.l_margin, y)
        pdf.cell(15, 11, f["code"], align="C")
        pdf.set_font("display", "B", 15)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(pdf.l_margin + 19, y - 0.4)
        pdf.cell(h=7, text=f["category"])
        pdf.set_font("ui", "", 8.6)
        pdf.set_text_color(*rp.MUTED)
        pdf.set_xy(pdf.l_margin + 19, y + 6.4)
        pdf.cell(h=4.4, text="  ·  ".join(b for b in (f["station"], f["district"], f["date"] and f"FIR {f['date']}") if b))
        pdf.set_xy(pdf.l_margin, y + 15)
        rp._eyebrow(pdf, pdf.l_margin, pdf.get_y(), "Registered under")
        pdf.ln(5.4)
        rp._chips(pdf, [(s, titles.get(s, ""), "stated") for s in f["own"]])
        pdf.ln(2)
        if f["acts_text"]:
            para(pdf, f["acts_text"], size=7.8, color=rp.MUTED, lh=4)
        pdf.ln(3)
        rp._boxed(pdf, "\n".join(rp.reflow(f["narrative"])), font="kn", size=10, lh=6.1, bar=rp.COOL, label="FIR narrative")
        pdf.ln(5)
        rp._ensure(pdf, 30)
        rp._eyebrow(pdf, pdf.l_margin, pdf.get_y(), f"Candidate judgments for {f['code']}: {len(f['candidates'])}", color=(170, 30, 110))
        pdf.ln(7)
        for code in f["candidates"]:
            c = cand[code]
            # Keep the heading with its passage (or at least the start of it).
            pdf.set_font("display", "B", 11.5)
            head_h = 8 + rp._lines(pdf, pdf.cw, 5.4, c["title"]) * 5.4 + 6
            rp._ensure(pdf, head_h + min(rp._boxed_height(pdf, c["passage"], "serif", 9.3, 5), 60))
            y = pdf.get_y()
            pdf.set_font("mono", "B", 9)
            w = pdf.get_string_width(f"{f['code']}-{code}") + 6
            pdf.set_fill_color(*rp.TONES["rani"][0])
            pdf.rect(pdf.l_margin, y, w, 6, "F", round_corners=True, corner_radius=1.6)
            pdf.set_text_color(*rp.TONES["rani"][1])
            pdf.set_xy(pdf.l_margin + 3, y)
            pdf.cell(h=6, text=f"{f['code']}-{code}")
            pdf.set_font("ui", "", 7.8)
            pdf.set_text_color(*rp.MUTED)
            pdf.set_xy(pdf.l_margin, y)
            pdf.cell(pdf.cw, 6, f"Full text: page {pages[code]}", align="R")
            pdf.set_xy(pdf.l_margin, y + 8)
            pdf.set_font("display", "B", 11.5)
            pdf.set_text_color(*rp.INK)
            pdf.multi_cell(pdf.cw, 5.4, c["title"], align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            meta = "  ·  ".join(b for b in (c["kind_label"], c["sections"] and f"Sections {c['sections']}", c["acts"]) if b)
            para(pdf, meta, size=7.8, color=rp.MUTED, lh=4)
            pdf.ln(1.5)
            rp._boxed(pdf, c["passage"], size=9.3, lh=5, bar=rp.BRAND)
            pdf.ln(6)

    # Parts B and C
    if not parts_bc:
        return bytes(pdf.output())
    pdf.new_page("Part B")
    pdf.section("Part B: similar FIRs", 0, num="B", label="Part B")
    rp._opener(pdf, "B", "Similar FIRs",
               "For each FIR, the five FIRs on record LawMate judged most similar. Grade each 0–2 in the "
               "sheet's Part B tab. The FIR's own narrative is in Part A.")
    for f in firs:
        rp._ensure(pdf, 50)
        heading(pdf, f"{f['code']}  ·  {f['category']}", 11.5, 4)
        for j, s in enumerate(f["similar"], 1):
            text = " ".join(rp.reflow(s["narrative"]))
            if len(text) > 700:
                text = text[:700].rsplit(" ", 1)[0] + " …"
            rp._ensure(pdf, 30)
            pdf.set_font("mono", "B", 8.4)
            pdf.set_text_color(*rp.TONES["cool"][1])
            pdf.set_x(pdf.l_margin)
            pdf.cell(h=5, text=f"{f['code']}-S{j}")
            pdf.set_font("ui", "", 7.8)
            pdf.set_text_color(*rp.MUTED)
            pdf.cell(h=5, text="    Sections " + (", ".join(s["sections"]) or "none stated"))
            pdf.ln(5.6)
            rp._boxed(pdf, text, font="kn", size=9, lh=5.5, bar=rp.COOL, align="L")
            pdf.ln(3)

    pdf.new_page("Part C")
    pdf.section("Part C: sections suggested from similar FIRs", 0, num="C", label="Part C")
    rp._opener(pdf, "C", "Sections suggested from similar FIRs",
               "Sections each FIR did not state, but which at least two of its similar FIRs cite. Answer "
               "Yes or No for each in the sheet's Part C tab.")
    any_c = False
    for f in firs:
        if not f["suggested"]:
            continue
        any_c = True
        rp._ensure(pdf, 22)
        heading(pdf, f"{f['code']}  ·  {f['category']}", 11, 3)
        para(pdf, "Stated in the FIR: " + ", ".join(f["own"]), size=8.2, color=rp.MUTED, lh=4.2)
        pdf.ln(1.5)
        rp._chips(pdf, [(f"{f['code']}-C{j}  {s}", titles.get(s, ""), "plain") for j, s in enumerate(f["suggested"], 1)])
        pdf.ln(3)
    if not any_c:
        para(pdf, "No FIR in this packet had such a section, so there is nothing to answer in Part C.")

    return bytes(pdf.output())


def write_sheet(path: Path, a_rows, b_rows, c_rows):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    lines = [
        ("LawMate lawyer evaluation: grading sheet", True),
        ("", False),
        ("Fill in the GRADE column on every row of the Part A, B and C tabs. NOTE is optional.", False),
        ("Part A, judgments: 3 highly relevant, 2 relevant, 1 marginal, 0 not relevant.", False),
        ("Part B, similar FIRs: 2 same kind of incident, 1 related, 0 different.", False),
        ("Part C, suggested sections: Yes if worth considering for the FIR, No if not.", False),
        ("The booklet explains each grade. Please finish Part A before Parts B and C.", False),
    ]
    if not (b_rows or c_rows):
        lines = lines[:2] + [("Fill in the GRADE column on every row of the Part A tab. NOTE is optional.", False),
                             lines[3], ("The booklet explains each grade.", False)]
    for i, (text, bold) in enumerate(lines, 1):
        ws.cell(i, 1, text).font = Font(bold=bold, size=14 if bold else 11)
    ws.column_dimensions["A"].width = 100

    head_fill = PatternFill("solid", fgColor="6D5DF6")
    grade_fill = PatternFill("solid", fgColor="FFF4E5")
    for title, cols, rows, choices, widths in (
        ("Part A - judgments", ["pair_id", "fir", "judgment", "judgment_title", "full_text_page", "GRADE", "NOTE"],
         a_rows, '"0,1,2,3"', [12, 7, 9, 70, 13, 9, 40]),
        ("Part B - similar FIRs", ["pair_id", "fir", "similar_fir", "sections", "GRADE", "NOTE"],
         b_rows, '"0,1,2"', [12, 7, 12, 30, 9, 40]),
        ("Part C - sections", ["item_id", "fir", "section", "offence", "GRADE", "NOTE"],
         c_rows, '"Yes,No"', [12, 7, 10, 40, 9, 40]),
    ):
        if not rows and title != "Part A - judgments":
            continue
        ws = wb.create_sheet(title)
        ws.append(cols)
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = head_fill
            cell.alignment = Alignment(vertical="center")
        for r in rows:
            ws.append(r)
        g = cols.index("GRADE") + 1
        dv = DataValidation(type="list", formula1=choices, allow_blank=True, showErrorMessage=True,
                            errorTitle="Grade", error="Choose a value from the list.")
        ws.add_data_validation(dv)
        letter = ws.cell(1, g).column_letter
        dv.add(f"{letter}2:{letter}{len(rows) + 1}")
        for i in range(2, len(rows) + 2):
            ws.cell(i, g).fill = grade_fill
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = w
        ws.freeze_panes = "A2"
    wb.save(path)


def write_selection_note(test: pd.DataFrame, summary: pd.DataFrame, n_corpus: int, n_pairs: int, n_docs: int):
    table = "\n".join(f"| {r.category} | {r.eligible} | {r.chosen} |" for r in summary.itertuples())
    variants = "\n".join(f"- {v}: {name}" for v, name in VARIANTS.items())
    generic = ", ".join(sorted(GENERIC))
    (HERE / "SELECTION.md").write_text(f"""# How the evaluation FIRs were chosen

Written by `build_lawyer_packet.py`; rerunning it reproduces the same packet (seed {SEED}).

**Source.** The {len(test)} FIRs of the held-out FIR test split. None of them is in the
similar-FIR index, so no FIR can retrieve itself.

**Eligibility, fixed before any retrieval was run.** An FIR qualified if:

- **Narrative:** it has at least {MIN_KANNADA_CHARS} Kannada characters, and legible OCR, meaning at
  least {MIN_SIGN_RATIO} Kannada vowel signs per Kannada character (garbled text scores near 0).
- **Sections:** it states at least one IPC section, or a BNS section with an IPC equivalent.
- **Coverage:** every one of its sections is cited by at least one judgment in the
  {n_corpus:,}-judgment corpus.
- **Main offence:** its main offence section, ignoring {generic}, is cited by at least
  {MIN_MAIN_SECTION_JUDGMENTS} judgments.
- **Offence type:** it falls into one of the offence types below.

These are corpus-coverage and text-quality conditions. They scope the evaluation to FIRs
the corpus can serve, and they say nothing about how any retrieval method performs on an
FIR. Within each offence type, FIRs were drawn at random, with at most two from any one
police station.

| Offence type | Eligible | Chosen |
|---|---|---|
{table}

**Retrieval.** Each FIR was run through four variants, and each variant's top {DEPTH} judgments were
pooled:

{variants}

Bare statute entries, which are not judgments, were excluded from every variant.

**The pool.** It has {n_pairs} FIR–judgment pairs, involving {n_docs} distinct judgments, graded blind
on a 0–3 scale. Variant labels are in `_reveal_key_DO_NOT_SHARE.csv`.

**For the paper.** Report these criteria as the scope of the evaluation. The results apply
to FIRs of these offence types with adequate corpus coverage, not to every FIR.
""")


# ─────────────────────────────────────────────────────────────────────────────
def main():
    eng = IntegratedPipeline()
    test = pd.read_csv(ROOT / "fir_retrieval" / "fir_retrieval" / "data" / "test.csv")
    cited_by = collections.Counter(s for secs in eng.case_meta["_secs"] for s in secs)
    selected, summary = select_firs(test, cited_by)
    print(summary.to_string(index=False))
    print(f"selected {len(selected)} FIRs")

    ipc = (HERE.parent / "frontend" / "src" / "ipc.js").read_text()
    titles = dict(re.findall(r'"(\w+)":\s*"([^"]+)"', ipc))
    variants = Variants(eng)
    by_id = test.set_index("fir_id")

    firs, key_rows = [], []
    for i, row in selected.iterrows():
        fir_id = row["fir_id"]
        r = by_id.loc[fir_id]
        res = variants.run(str(r["kannada_text"]), str(r["acts_and_sections"]))
        own = set(res["own"])
        suggested = [w["section"] for w in res["weighted"]
                     if w["section"] not in own and len([x for x in w["from_firs"] if x != "query FIR"]) >= 2]
        similar = [{"fir_id": s["fir_id"], "sections": s["sections"],
                    "narrative": str(eng.fir_meta.iloc[s["row"]]["kannada_text"])} for s in res["similar_firs"]]
        firs.append({"code": f"F{i + 1:02d}", "fir_id": fir_id, "category": row["category"], "own": res["own"],
                     "station": rp._s(r.get("police_station")), "district": rp._s(r.get("district")),
                     "date": rp._s(r.get("date")), "acts_text": rp._s(r.get("acts_and_sections")),
                     "narrative": str(r["kannada_text"]), "ranked": {v: res[v] for v in VARIANTS},
                     "similar": similar, "suggested": suggested})
        print(f"  {firs[-1]['code']} {fir_id:<42} pool {len({d for v in VARIANTS for d in res[v]})}")

    # Blind codes: one per judgment across the packet, in a random order.
    rng = random.Random(SEED)
    docs = sorted({d for f in firs for v in VARIANTS for d in f["ranked"][v]})
    rng.shuffle(docs)
    code_of = {d: f"J-{i + 1:03d}" for i, d in enumerate(docs)}
    codes = sorted((c, d) for d, c in code_of.items())

    cand = {}
    for code, doc_id in codes:
        full = eng.case_text.get(doc_id, "")
        m = eng.case_meta.iloc[eng._case_pos[doc_id]]
        kind = classify(full, str(m["title"]))
        passage = excerpt(full, str(m["title"]), limit=1600)
        cand[code] = {
            "title": rp.display_title({"title": str(m["title"]), "kind": kind, "excerpt": passage}),
            "kind_label": {"reported": "Reported judgment"}.get(kind, "Judgment"),
            "sections": ", ".join(map(str, list(m["sections"])[:14])) + (" …" if len(m["sections"]) > 14 else ""),
            "acts": "; ".join(list(m["acts"])[:4]),
            "passage": passage,
        }

    for f in firs:
        pool = sorted({d for v in VARIANTS for d in f["ranked"][v]})
        rng.shuffle(pool)
        f["candidates"] = [code_of[d] for d in pool]
        for d in pool:
            ranks = {v: (f["ranked"][v].index(d) + 1 if d in f["ranked"][v] else "") for v in VARIANTS}
            key_rows.append({"pair_id": f"{f['code']}-{code_of[d]}", "fir_code": f["code"], "fir_id": f["fir_id"],
                             "category": f["category"], "judgment_code": code_of[d], "doc_id": d,
                             **{f"rank_{v}": ranks[v] for v in VARIANTS},
                             "found_by": "|".join(v for v in VARIANTS if ranks[v] != "")})

    OUT.mkdir(exist_ok=True)
    print("building full-text appendix …")
    appendix, pages = build_appendix(codes, eng, titles)
    (OUT / "LawMate_Judgments_Full_Text.pdf").write_bytes(appendix)

    a_rows = [[k["pair_id"], k["fir_code"], k["judgment_code"], cand[k["judgment_code"]]["title"],
               pages[k["judgment_code"]], None, None] for k in key_rows]
    b_rows = [[f"{f['code']}-S{j}", f["code"], s["fir_id"], ", ".join(s["sections"]), None, None]
              for f in firs for j, s in enumerate(f["similar"], 1)]
    c_rows = [[f"{f['code']}-C{j}", f["code"], s, titles.get(s, ""), None, None]
              for f in firs for j, s in enumerate(f["suggested"], 1)]

    print("building booklet …")
    booklet = build_booklet(firs, cand, pages, titles, len(a_rows), len(b_rows), len(c_rows))
    (OUT / "LawMate_Evaluation_Booklet.pdf").write_bytes(booklet)
    write_sheet(OUT / "LawMate_Grading_Sheet.xlsx", a_rows, b_rows, c_rows)

    pd.DataFrame(key_rows).to_csv(HERE / "_reveal_key_DO_NOT_SHARE.csv", index=False)
    pd.DataFrame([{"pair_id": f"{f['code']}-S{j}", "fir_code": f["code"], "similar_fir_id": s["fir_id"], "rank": j}
                  for f in firs for j, s in enumerate(f["similar"], 1)]).to_csv(HERE / "_reveal_key_similar_firs.csv", index=False)
    sel = selected.copy()
    sel.insert(0, "fir_code", [f["code"] for f in firs])
    sel.to_csv(HERE / "fir_selection.csv", index=False)
    summary.to_csv(HERE / "fir_selection_by_category.csv", index=False)
    write_selection_note(test, summary, len(eng.case_meta), len(a_rows), len(codes))
    print(f"done: {len(firs)} FIRs, {len(a_rows)} judgment grades, {len(b_rows)} similar-FIR grades, "
          f"{len(c_rows)} section checks, {len(codes)} distinct judgments")


if __name__ == "__main__":
    main()
