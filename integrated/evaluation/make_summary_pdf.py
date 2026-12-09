"""A short PDF of the evaluation: what LawMate is, why it is novel, the results, and
what comes next.

    python make_summary_pdf.py      -> results/LawMate_Evaluation_Summary.pdf
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))
import report_pdf as rp  # noqa: E402
from fpdf.enums import XPos, YPos  # noqa: E402

from build_lawyer_packet import EvalPDF, bullets, para  # noqa: E402

# Consensus of three graders, 30 FIRs (results/RESULTS.md, results/WITHHELD.md)
VARIANTS = [  # label, sections given?, nDCG@5, P@5, MRR, ours, lower bound
    ("A. Sections only", "Yes", 0.681, 0.213, 0.352, False, False),
    ("C. Sections + facts", "Yes", 0.610, 0.200, 0.361, True, False),
    ("D. LawMate (full)", "Yes", 0.603, 0.193, 0.342, True, False),
    ("E-app. LawMate, no Act & Section field", "No", 0.466, 0.120, 0.258, True, True),
    ("E. LawMate, sections withheld", "No", 0.453, 0.120, 0.253, True, True),
    ("B. Facts only", "No", 0.141, 0.040, 0.084, False, False),
]
GREY = (196, 199, 212)


def section_title(pdf: EvalPDF, num: str, title: str):
    rp._ensure(pdf, 22)
    y = pdf.get_y()
    rp.gradient(pdf, pdf.l_margin, y, 9, 9, rp.BRAND, r=2.4)
    pdf.set_font("display", "B", 10.5)
    pdf.set_text_color(*rp.WHITE)
    pdf.set_xy(pdf.l_margin, y)
    pdf.cell(9, 9, num, align="C")
    pdf.set_font("display", "B", 15)
    pdf.set_text_color(*rp.INK)
    pdf.set_xy(pdf.l_margin + 12.5, y)
    pdf.cell(h=9, text=title)
    pdf.set_xy(pdf.l_margin, y + 13)


def tiles(pdf: EvalPDF, items):
    y = pdf.get_y()
    n = len(items)
    tw = (pdf.cw - 4 * (n - 1)) / n
    for i, (value, label, note, spec) in enumerate(items):
        x = pdf.l_margin + i * (tw + 4)
        pdf.set_fill_color(*rp.WASH)
        pdf.rect(x, y, tw, 30, "F", round_corners=True, corner_radius=2.6)
        rp.gradient(pdf, x + 4, y, tw - 8, 1.1, spec, r=0.55)
        pdf.set_font("display", "B", 19)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(x + 4, y + 4.5)
        pdf.cell(h=9, text=value)
        pdf.set_font("uim", "B", 7.8)
        pdf.set_xy(x + 4, y + 14)
        pdf.multi_cell(tw - 8, 3.6, label, align="L")
        pdf.set_font("ui", "", 7)
        pdf.set_text_color(*rp.MUTED)
        pdf.set_xy(x + 4, y + 22)
        pdf.multi_cell(tw - 8, 3.2, note, align="L")
    pdf.set_xy(pdf.l_margin, y + 36)


def results_table(pdf: EvalPDF):
    cols = [("Variant", 78), ("FIR sections given", 30), ("nDCG@5", 22), ("P@5", 22), ("MRR", 22)]
    rp._ensure(pdf, 8 + 7.2 * len(VARIANTS) + 12)
    y = pdf.get_y()
    x = pdf.l_margin
    for name, w in cols:
        pdf.set_font("uim", "B", 6.8)
        pdf.set_char_spacing(0.4)
        pdf.set_text_color(*rp.MUTED)
        pdf.set_xy(x + 1.5, y)
        pdf.cell(w - 3, 6, name.upper(), align="L" if name == "Variant" else "R")
        pdf.set_char_spacing(0)
        x += w
    pdf.set_draw_color(*rp.LINE)
    pdf.line(pdf.l_margin, y + 6.5, pdf.l_margin + pdf.cw, y + 6.5)
    y += 7.5
    for i, (label, given, ndcg, p5, mrr, ours, lower) in enumerate(VARIANTS):
        if i % 2 == 0:
            pdf.set_fill_color(*rp.WASH)
            pdf.rect(pdf.l_margin, y, pdf.cw, 7.2, "F")
        x = pdf.l_margin
        fmt = (lambda v: f"≥ {v:.3f}") if lower else (lambda v: f"{v:.3f}")
        cells = [label, given, fmt(ndcg), fmt(p5), fmt(mrr)]
        for (name, w), text in zip(cols, cells):
            pdf.set_font("uim" if ours and name == "Variant" else "ui", "B" if ours and name == "Variant" else "", 8.6)
            pdf.set_text_color(*rp.INK)
            pdf.set_xy(x + 1.5, y)
            pdf.cell(w - 3, 7.2, text, align="L" if name == "Variant" else "R")
            x += w
        y += 7.2
    pdf.set_xy(pdf.l_margin, y + 2)
    para(pdf, "Consensus of three blind graders over 30 held-out FIRs; relevant = grade 2–3 on a 0–3 scale. "
              "≥: lower bound, since 20–24% of those results were not in the graded pool and count as not relevant.",
         size=7.4, color=rp.MUTED, lh=3.7)


def bar_chart(pdf: EvalPDF):
    """nDCG@5 per variant: one measure, so one bar each, LawMate in the brand colour."""
    rp._ensure(pdf, 62)
    y0 = pdf.get_y() + 1
    label_w, bar_w, row = 62, pdf.cw - 62 - 16, 8.2
    for i, (label, _, ndcg, *_rest) in enumerate(VARIANTS):
        ours, lower = VARIANTS[i][5], VARIANTS[i][6]
        y = y0 + i * row
        pdf.set_font("ui", "", 8.2)
        pdf.set_text_color(*rp.TEXT)
        pdf.set_xy(pdf.l_margin, y)
        pdf.cell(label_w - 3, 5.6, rp._fit(pdf, label, label_w - 3), align="R")
        w = bar_w * ndcg
        if ours:
            rp.gradient(pdf, pdf.l_margin + label_w, y + 0.8, w, 4, rp.BRAND, r=1)
        else:
            pdf.set_fill_color(*GREY)
            pdf.rect(pdf.l_margin + label_w, y + 0.8, w, 4, "F", round_corners=True, corner_radius=1)
        pdf.set_font("mono", "B", 8)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(pdf.l_margin + label_w + w + 2, y)
        pdf.cell(h=5.6, text=("≥ " if lower else "") + f"{ndcg:.2f}")
    pdf.set_draw_color(*rp.LINE)
    pdf.line(pdf.l_margin + label_w, y0 - 1, pdf.l_margin + label_w, y0 + len(VARIANTS) * row - 2)
    pdf.set_xy(pdf.l_margin, y0 + len(VARIANTS) * row + 1)
    para(pdf, "nDCG@5, consensus of three graders. Coloured: LawMate variants; grey: baselines.", size=7.4, color=rp.MUTED, lh=3.7)


def main():
    pdf = EvalPDF("Evaluation summary")
    pdf.set_title("LawMate: evaluation summary")
    pdf.set_author("LawMate")

    # Cover strip
    pdf.add_page()
    band = 62
    pdf.image(rp.BytesIO(rp._cover_art()), x=0, y=0, w=pdf.w, h=band * rp.COVER_H / band)
    pdf.set_fill_color(*rp.WHITE)
    pdf.rect(0, band, pdf.w, pdf.h - band, "F")
    rp.gradient(pdf, 0, band - 1.2, pdf.w, 1.2, rp.BRAND)
    rp._eyebrow(pdf, pdf.l_margin, 45, "Evaluation summary", color=(206, 210, 236), size=7.4)
    pdf.set_font("display", "B", 19)
    pdf.set_text_color(*rp.WHITE)
    pdf.text(pdf.l_margin, 56, "Kannada FIR to Indian precedent")
    pdf.set_y(band + 8)

    section_title(pdf, "1", "What LawMate does")
    para(pdf, "A police FIR in Kannada goes in; relevant English Indian criminal judgments come out. LawMate reads "
              "the FIR PDF (OCR where the PDF's text is unusable), finds the most similar FIRs on record, weights "
              "each statutory section by how often those FIRs cite it, and ranks judgments on facts plus weighted "
              "sections. A drafting assistant and a full PDF case report sit on top.")
    pdf.ln(3)
    tiles(pdf, [
        ("2,160", "Kannada FIRs", "37 districts, 2021–2026; one record per FIR", rp.COOL),
        ("2,122", "Judgments searched", "English Indian criminal judgments", rp.BRAND),
        ("30", "FIRs evaluated", "held out, 8 offence types, blind", rp.HEAT),
        ("422", "Graded FIR–judgment pairs", "3 graders, 0–3 scale", rp.LEAF),
    ])

    section_title(pdf, "2", "Why it is novel")
    bullets(pdf, [
        "Cross-lingual, end to end: from a Kannada FIR PDF, with a text layer broken by font mapping and recovered "
        "by Kannada OCR, to English judgments in one pipeline.",
        "Sections inferred from similar FIRs: each section is weighted by how many of the nearest FIRs cite it, so "
        "retrieval still works when the FIR states no sections. Section matching cannot run at all in that case.",
        "Statute bridging: BNS sections are mapped to IPC equivalents, so new-code FIRs reach pre-BNS case law.",
        "A real Karnataka FIR corpus, cleaned for this work: district-qualified IDs, 42 wrongly merged FIR "
        "pairs split, 38 duplicates removed.",
    ])

    pdf.new_page("Evaluation summary")
    section_title(pdf, "3", "Results")
    tiles(pdf, [
        ("3.2×", "Better than facts-only search", "no stated sections: nDCG@5 ≥ 0.45 vs 0.14, p < 0.0001", rp.BRAND),
        ("≈", "As good as section matching", "sections given: 0.60 vs 0.68, p = 0.27", rp.COOL),
        ("79%", "Similar FIRs related", "graders rated the retrieved FIRs related or better", rp.HEAT),
        ("0.95", "MRR, FIR-to-FIR search", "hybrid; 257 test FIRs; semantic alone 0.77", rp.LEAF),
    ])
    results_table(pdf)
    pdf.ln(4)
    bar_chart(pdf)
    pdf.ln(2)
    rp._ensure(pdf, 30)
    para(pdf, "What it means", size=10, color=rp.INK, style="B")
    bullets(pdf, [
        "LawMate's value is the FIR without stated sections, the common real-world case for a fresh complaint: it "
        "lifts retrieval from near-useless (facts only) to usable, where section matching has nothing to work with.",
        "When sections are given, LawMate holds level with plain section matching; it does not beat it, and the "
        "similar-FIR weighting adds nothing in that setting.",
        "Inference works best for theft (0.60), road accidents (0.59) and offences against women (0.54); weakest for "
        "hurt and intimidation (0.18) and murder or attempt (0.31).",
    ], size=9)

    pdf.new_page("Evaluation summary")
    section_title(pdf, "4", "Limitations to report")
    bullets(pdf, [
        "Graders: agreement is low (Fleiss' kappa 0.13 on relevant / not relevant). Confirm the grades with "
        "practising advocates on a subset before publication, and state plainly who graded.",
        "Precision is modest: about 1 in 5 of the top-5 judgments is relevant, largely because the corpus holds only "
        "2,122 judgments. The sections-withheld scores are lower bounds until 36 remaining pairs are graded.",
        "Scope: 30 FIRs (3–5 per offence type) whose offences the corpus covers; only 40% of the inferred extra "
        "sections were judged appropriate.",
    ], size=9)

    section_title(pdf, "5", "Future enhancements")
    bullets(pdf, [
        "A larger, targeted judgment corpus: add the 1,415 held-out judgments, Karnataka High Court judgments, and "
        "more road-accident, theft and hurt cases where FIRs concentrate.",
        "Stronger cross-lingual matching: fine-tune the embedding on FIR–judgment pairs, or translate the narrative "
        "to English first; facts-only retrieval is the weakest link (0.14).",
        "Sharper section inference: keep only sections cited by most similar FIRs, and verify them against the "
        "narrative before weighting.",
        "A re-ranking stage, and BNS-era judgments as they appear.",
        "Validation with practising advocates, and a usage study of the LawMate app.",
    ], size=9)

    out = HERE / "results" / "LawMate_Evaluation_Summary.pdf"
    out.write_bytes(bytes(pdf.output()))
    print(out, pdf.pages_count, "pages")


if __name__ == "__main__":
    main()
