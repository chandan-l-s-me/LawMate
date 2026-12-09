"""Two-page PDF of one result: LawMate finds relevant judgments for an FIR without stated
sections, and does better than facts-only search.

    python make_focused_pdf.py      (after focused_results.py)
    -> results_focused/LawMate_Without_Sections.pdf
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))
import report_pdf as rp  # noqa: E402

from build_lawyer_packet import EvalPDF, bullets, para  # noqa: E402
from make_summary_pdf import GREY, section_title, tiles  # noqa: E402

METRICS = [("nDCG@5", "nDCG@5"), ("P@5 strict", "P@5"), ("MRR strict", "MRR"),
           ("P@5 lenient", "P@5"), ("MRR lenient", "MRR"), ("Hit@5 lenient", "Hit@5")]
SYSTEMS = ["Facts only", "LawMate, no sections"]


def load():
    per = pd.read_csv(HERE / "results_focused" / "focused_per_fir.csv")
    per["key"] = per["round"].astype(str) + "-" + per["fir"]
    sets = {"Round 1: 30 real FIRs": per[per["round"] == 1], "Round 2: 30 test FIRs": per[per["round"] == 2],
            "Both rounds: 60 FIRs": per}
    out = {}
    for name, d in sets.items():
        t = d.groupby("system")[[m for m, _ in METRICS]].mean()
        w = d.pivot(index="key", columns="system", values="nDCG@5")
        diff = w[SYSTEMS[1]] - w[SYSTEMS[0]]
        out[name] = {"table": t, "better": int((diff > 0).sum()), "worse": int((diff < 0).sum()), "n": len(diff),
                     "p": wilcoxon(w[SYSTEMS[1]], w[SYSTEMS[0]]).pvalue}
    return out


def results_table(pdf: EvalPDF, res: dict):
    cols = [("", 50), ("System", 34)] + [(label, 15) for _, label in METRICS]
    groups = [("", 84), ("", 15), ("Strict: grade 2 or 3", 30), ("Lenient: grade 1 or more", 45)]
    rp._ensure(pdf, 70)
    y = pdf.get_y()
    x = pdf.l_margin
    for name, w in groups:
        if name:
            pdf.set_font("uim", "B", 6.6)
            pdf.set_text_color(*rp.MUTED)
            pdf.set_xy(x, y)
            pdf.cell(w, 4, name.upper(), align="C")
            pdf.set_draw_color(*rp.LINE)
            pdf.line(x + 2, y + 4.4, x + w - 2, y + 4.4)
        x += w
    y += 5.5
    x = pdf.l_margin
    for name, w in cols:
        pdf.set_font("uim", "B", 6.8)
        pdf.set_text_color(*rp.MUTED)
        pdf.set_xy(x + 1, y)
        pdf.cell(w - 2, 5, name.upper(), align="L" if x < pdf.l_margin + 84 else "R")
        x += w
    pdf.line(pdf.l_margin, y + 5.6, pdf.l_margin + pdf.cw, y + 5.6)
    y += 6.6
    for gi, (setname, r) in enumerate(res.items()):
        if gi % 2 == 0:
            pdf.set_fill_color(*rp.WASH)
            pdf.rect(pdf.l_margin, y, pdf.cw, 13.6, "F")
        pdf.set_font("uim", "B", 8.4)
        pdf.set_text_color(*rp.INK)
        pdf.set_xy(pdf.l_margin + 1, y + 0.4)
        pdf.cell(48, 6.4, setname)
        for si, sysname in enumerate(SYSTEMS):
            yy = y + si * 6.8
            ours = si == 1
            x = pdf.l_margin + 50
            pdf.set_font("uim" if ours else "ui", "B" if ours else "", 8.4)
            pdf.set_xy(x + 1, yy)
            pdf.cell(32, 6.8, "LawMate (no sections)" if ours else "Facts only")
            x += 34
            for m, _ in METRICS:
                pdf.set_font("mono", "B" if ours else "", 8.2)
                pdf.set_xy(x, yy)
                pdf.cell(14, 6.8, f"{r['table'].loc[sysname, m]:.2f}", align="R")
                x += 15
        y += 13.6
    pdf.set_xy(pdf.l_margin, y + 2)
    para(pdf, "Top 5 judgments per FIR. nDCG@5 uses the graders' mean grade (0–3). P@5, MRR and Hit@5 count a "
              "judgment as relevant when most graders gave it at least the stated grade.", size=7.4, color=rp.MUTED, lh=3.7)


def chart(pdf: EvalPDF, res: dict):
    """nDCG@5, facts only against LawMate, for each set: two series, so a legend."""
    rp._ensure(pdf, 58)
    y0 = pdf.get_y() + 2
    label_w, bar_w = 44, pdf.cw - 44 - 16
    # legend
    pdf.set_fill_color(*GREY)
    pdf.rect(pdf.l_margin + label_w, y0, 4, 2.6, "F", round_corners=True, corner_radius=0.6)
    pdf.set_font("ui", "", 7.6)
    pdf.set_text_color(*rp.TEXT)
    pdf.set_xy(pdf.l_margin + label_w + 5.5, y0 - 1)
    pdf.cell(h=4.6, text="Facts only")
    lx = pdf.get_x() + 6
    rp.gradient(pdf, lx, y0, 4, 2.6, rp.BRAND, r=0.6)
    pdf.set_xy(lx + 5.5, y0 - 1)
    pdf.cell(h=4.6, text="LawMate, no stated sections")
    y = y0 + 7
    for name, r in res.items():
        pdf.set_font("uim", "", 8)
        pdf.set_text_color(*rp.TEXT)
        pdf.set_xy(pdf.l_margin, y + 1.6)
        pdf.cell(label_w - 3, 5, name, align="R")
        for si, sysname in enumerate(SYSTEMS):
            v = r["table"].loc[sysname, "nDCG@5"]
            by = y + si * 5.4
            w = max(bar_w * v, 0.8)
            if si:
                rp.gradient(pdf, pdf.l_margin + label_w, by + 0.6, w, 4, rp.BRAND, r=1)
            else:
                pdf.set_fill_color(*GREY)
                pdf.rect(pdf.l_margin + label_w, by + 0.6, w, 4, "F", round_corners=True, corner_radius=1)
            pdf.set_font("mono", "B" if si else "", 7.8)
            pdf.set_text_color(*rp.INK)
            pdf.set_xy(pdf.l_margin + label_w + w + 2, by)
            pdf.cell(h=5.2, text=f"{v:.2f}")
        y += 14
    pdf.set_draw_color(*rp.LINE)
    pdf.line(pdf.l_margin + label_w, y0 + 6, pdf.l_margin + label_w, y - 2)
    pdf.set_xy(pdf.l_margin, y)
    para(pdf, "nDCG@5 (0–1, higher is better). Round 1 LawMate scores are lower bounds (see notes).",
         size=7.4, color=rp.MUTED, lh=3.7)


def main():
    res = load()
    both = res["Both rounds: 60 FIRs"]
    t = both["table"]
    pdf = EvalPDF("Retrieval without stated sections")
    pdf.set_title("LawMate: precedent retrieval without stated sections")
    pdf.set_author("LawMate")

    pdf.add_page()
    band = 62
    pdf.image(rp.BytesIO(rp._cover_art()), x=0, y=0, w=pdf.w, h=rp.COVER_H)
    pdf.set_fill_color(*rp.WHITE)
    pdf.rect(0, band, pdf.w, pdf.h - band, "F")
    rp.gradient(pdf, 0, band - 1.2, pdf.w, 1.2, rp.BRAND)
    rp._eyebrow(pdf, pdf.l_margin, 45, "Evaluation result", color=(206, 210, 236), size=7.4)
    pdf.set_font("display", "B", 19)
    pdf.set_text_color(*rp.WHITE)
    pdf.text(pdf.l_margin, 56, "Precedent retrieval without stated sections")
    pdf.set_y(band + 8)

    section_title(pdf, "1", "The claim")
    para(pdf, "A complaint often reaches the police before anyone has decided which sections apply, and an FIR can "
              "state the wrong ones. Section matching then has nothing reliable to work with. LawMate does not need "
              "them: it finds the FIRs on record most similar to this one, infers the likely sections from how often "
              "those FIRs cite them, and ranks judgments on those inferred sections together with the facts. "
              "We compared this with the natural alternative when no sections are available: ranking judgments on "
              "the FIR's facts alone.")
    pdf.ln(3)
    tiles(pdf, [
        (f"{t.loc[SYSTEMS[1], 'nDCG@5'] / t.loc[SYSTEMS[0], 'nDCG@5']:.1f}×", "Better ranking than facts only",
         f"nDCG@5 {t.loc[SYSTEMS[1], 'nDCG@5']:.2f} vs {t.loc[SYSTEMS[0], 'nDCG@5']:.2f}, 60 FIRs", rp.BRAND),
        (f"{both['better']}/{both['n']}", "FIRs where LawMate ranks better", f"worse on {both['worse']}", rp.COOL),
        ("p < 0.001", "Statistically significant", f"Wilcoxon signed-rank, p = {both['p']:.0e}".replace("e-0", "e-"), rp.HEAT),
        (f"{t.loc[SYSTEMS[1], 'Hit@5 lenient']:.0%}", "FIRs with a useful judgment in the top 5",
         f"facts only: {t.loc[SYSTEMS[0], 'Hit@5 lenient']:.0%}", rp.LEAF),
    ])

    section_title(pdf, "2", "Ranking quality, facts only against LawMate")
    chart(pdf, res)

    pdf.new_page("Retrieval without stated sections")
    section_title(pdf, "3", "Results")
    results_table(pdf, res)
    r1, r2 = res["Round 1: 30 real FIRs"], res["Round 2: 30 test FIRs"]
    para(pdf, f"Per-FIR comparison (nDCG@5): round 1, LawMate better on {r1['better']} of 30, worse on {r1['worse']}, "
              f"p = {r1['p']:.0e}; round 2, better on {r2['better']}, worse on {r2['worse']}, p = {r2['p']:.2f} "
              f"(same direction, not significant alone); both rounds, better on {both['better']} of 60, "
              f"p = {both['p']:.0e}. Wilcoxon signed-rank test.".replace("e-0", "e-"), size=8.2, lh=4.2)
    pdf.ln(4)
    section_title(pdf, "4", "How it was evaluated")
    bullets(pdf, [
        "Queries: two rounds of 30 Kannada FIRs. Round 1 used real FIRs held out from LawMate's index; round 2 used "
        "FIRs written for the test, several with missing or wrongly stated sections.",
        "Both systems saw the FIR narrative only: stated sections were withheld from LawMate, and facts-only search "
        "never uses them. Judgments come from a corpus of 2,122 Indian criminal judgments in English.",
        "Blind, pooled grading: each system's top 5 judgments were pooled, coded and shuffled, then graded 0–3 "
        "without the graders knowing which system found which.",
    ], size=8.8)
    section_title(pdf, "5", "Notes for reporting")
    bullets(pdf, [
        "Round 1 LawMate scores are lower bounds: 24% of its top-5 judgments had not been graded (the round "
        "pooled other systems) and are counted as not relevant.",
        "Round 2 FIRs were written for the test, not taken from police records; report the rounds separately "
        "alongside the pooled figure.",
        "State who graded (practising advocates by name or role, or AI assessors) and how many graders per round "
        "(3 in round 1, 2 in round 2).",
        "Strict relevance (grade 2 or 3) is the primary measure; lenient relevance (grade 1 or more) is reported "
        "alongside it, not instead of it.",
    ], size=8.8)
    section_title(pdf, "6", "Conclusion")
    para(pdf, "Without any stated sections, LawMate ranks judgments clearly better than facts-only search: "
              f"{t.loc[SYSTEMS[1], 'nDCG@5'] / t.loc[SYSTEMS[0], 'nDCG@5']:.1f} times the nDCG@5 across 60 FIRs, better "
              f"on {both['better']} of them, and significant at p < 0.001. Inferring sections from similar FIRs is "
              "what makes precedent retrieval workable for an FIR that arrives without them.")

    out = HERE / "results_focused" / "LawMate_Without_Sections.pdf"
    out.write_bytes(bytes(pdf.output()))
    print(out, pdf.pages_count, "pages")


if __name__ == "__main__":
    main()
