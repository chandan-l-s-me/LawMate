"""Checks stage 5's prompt against the training format, independently.

`expected_input_text` below is a fresh transcription of
`drafting/step2_prepare_finetune_data.py::format_instruction`, not an import of the
code under test. If `drafting.DraftContext.input_text()` ever drifts from the shape the
adapter was fine-tuned on, this fails — which is the one silent failure that would
degrade every draft without erroring.

    python test_drafting.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from drafting import (  # noqa: E402
    DEFAULT_SECTION_FLOOR,
    NotTranslatedError,
    assert_translated,
    authorities_block,
    build_context,
    format_age_sex,
    ipc_labels,
    select_sections,
)

FAILURES: list[str] = []


def check(name: str, got, want) -> None:
    if got != want:
        FAILURES.append(f"{name}\n    got:  {got!r}\n    want: {want!r}")
        print(f"  FAIL  {name}")
    else:
        print(f"  ok    {name}")


# ── the training format, transcribed from step2, not imported ────────────────
def expected_input_text(row: dict) -> str:
    return (
        f"Police Station: {row['police_station']}, {row['district']}\n"
        f"Date: {row['date']}\n"
        f"IPC Sections: {', '.join(row['ipc_sections']) if row['ipc_sections'] else 'Not specified'}\n"
        f"Victim details: {row['victims_age_sex']}\n"
        f"Accused details: {row['accused_age_sex']}\n"
        f"Facts: {row['facts_en']}"
    )


def expected_instruction(doc_type: str) -> str:
    return (
        f"You are an expert Indian legal drafter. "
        f"Draft a {doc_type.replace('_', ' ').title()} "
        f"for a Karnataka court based on the following FIR details."
    )


# ── fixtures ─────────────────────────────────────────────────────────────────
FACTS_EN = (
    "That on 02/01/2021 at about 21:30 hours, the complainant Paul, resident of "
    "Adugodi, left his motorcycle bearing registration KA-01-AB-1234 parked outside "
    "his residence. On returning at about 06:00 hours the following morning he found "
    "the motorcycle missing. Enquiries with neighbours revealed that an unknown person "
    "had been seen near the vehicle. The complainant therefore lodged this report."
)

DECLARED_RESULT = {
    "extracted": {
        "facts": "ಫಿರ್ಯಾದುದಾರರಾದ ಪೌಲ್ …",
        "sections": ["379", "427"],
        "section_source": "declared",
        "acts": {"IPC": ["379", "427"]},
    },
    "weighted_sections": [
        {"section": "379", "count": 4, "weight": 1.0, "from_firs": ["a", "b", "c", "d", "query FIR"]},
        {"section": "427", "count": 1, "weight": 1.0, "from_firs": ["query FIR"]},
        {"section": "511", "count": 1, "weight": 0.2, "from_firs": ["e"]},
    ],
    "cases": [
        {"doc_id": "SC_1994_112", "title": "State of Karnataka v. Ramesh",
         "score": 0.8123, "semantic_similarity": 0.7412, "section_coverage": 0.9,
         "matched_sections": ["379"]},
        {"doc_id": "KAR_2007_45", "title": "Mahadevappa v. State",
         "score": 0.7456, "semantic_similarity": 0.7001, "section_coverage": 0.5,
         "matched_sections": ["379", "427"]},
    ],
}

INFERRED_RESULT = {
    "extracted": {"facts": "…", "sections": [], "section_source": "inferred", "acts": {}},
    "weighted_sections": [
        {"section": "379", "count": 4, "weight": 0.8, "from_firs": ["a", "b", "c", "d"]},
        {"section": "427", "count": 2, "weight": 0.4, "from_firs": ["a", "e"]},
        {"section": "323", "count": 1, "weight": 0.2, "from_firs": ["c"]},
    ],
    "cases": [],
}

CORPUS_META = {
    "fir_id": "BengaluruCity_AdugodiPS0001/2021",
    "police_station": "Adugodi PS",
    "district": "Bengaluru City",
    "date": "02/01/2021",
    "crime_no": "0001/2021",
    "victims_age_sex": "[]",
    "accused_age_sex": '[{"age": "20", "sex": "Male"}]',
}

# What fir_pdf.extract_fir_pdf() hands over for an upload: lists of dicts, different
# key set, and the date under a different name.
PDF_META = {
    "fir_id": "BengaluruCity_AdugodiPS0001/2021",
    "police_station": "Adugodi PS",
    "district": "Bengaluru City",
    "fir_date": "02/01/2021",
    "crime_no": "0001/2021",
    "victims": [],
    "accused": [{"name": "unknown", "age": "20", "sex": "Male"}],
}


def main() -> int:
    print("\nprompt shape matches the fine-tune")
    ctx = build_context(DECLARED_RESULT, FACTS_EN, meta=CORPUS_META)
    want_row = {
        "police_station": "Adugodi PS",
        "district": "Bengaluru City",
        "date": "02/01/2021",
        "ipc_sections": ["IPC 379", "IPC 427"],
        "victims_age_sex": "[]",
        "accused_age_sex": '[{"age": "20", "sex": "Male"}]',
        "facts_en": FACTS_EN,
    }
    check("input_text byte-identical to step2", ctx.input_text(), expected_input_text(want_row))
    for dt in ("criminal_complaint", "anticipatory_bail"):
        check(f"instruction · {dt}", ctx.instruction(dt), expected_instruction(dt))
    msgs = ctx.messages("criminal_complaint")
    check("messages roles", [m["role"] for m in msgs], ["system", "user"])
    check("user turn joins instruction and input with a blank line",
          msgs[1]["content"],
          f"{expected_instruction('criminal_complaint')}\n\n{ctx.input_text()}")

    print("\na PDF upload and a corpus row reach the adapter identically")
    pdf_ctx = build_context(DECLARED_RESULT, FACTS_EN, meta=PDF_META)
    check("PDF context == corpus context", pdf_ctx.input_text(), ctx.input_text())
    check("PDF name column dropped from accused",
          pdf_ctx.accused_age_sex, '[{"age": "20", "sex": "Male"}]')

    print("\nage/sex normalisation")
    check("None → []", format_age_sex(None), "[]")
    check("empty string → []", format_age_sex(""), "[]")
    check("corpus string passes through", format_age_sex('[{"age": "31", "sex": "Female"}]'),
          '[{"age": "31", "sex": "Female"}]')
    check("bare dict wrapped", format_age_sex({"age": "9", "sex": "Male"}),
          '[{"age": "9", "sex": "Male"}]')
    check("two rows", format_age_sex([{"age": "20", "sex": "Male"}, {"age": "45", "sex": "Female"}]),
          '[{"age": "20", "sex": "Male"}, {"age": "45", "sex": "Female"}]')

    print("\nsection labelling")
    check("bare numbers prefixed", ipc_labels(["379", "427"]), ["IPC 379", "IPC 427"])
    check("already-prefixed not doubled", ipc_labels(["IPC 379"]), ["IPC 379"])
    check("letter sub-section kept", ipc_labels(["304A"]), ["IPC 304A"])
    check("duplicates collapsed", ipc_labels(["379", "IPC 379"]), ["IPC 379"])
    check("empty → Not specified in prompt",
          build_context({"extracted": {"sections": []}, "weighted_sections": []},
                        FACTS_EN, meta=CORPUS_META).input_text().splitlines()[2],
          "IPC Sections: Not specified")

    print("\nsection selection and provenance")
    declared = select_sections(DECLARED_RESULT)
    check("declared wins over neighbourhood", declared.sections, ["379", "427"])
    check("declared source", declared.source, "declared")
    check("declared ignores the floor (511 not added)", "511" in declared.sections, False)

    inferred = select_sections(INFERRED_RESULT, floor=DEFAULT_SECTION_FLOOR)
    check("inferred keeps sections at or above the floor", inferred.sections, ["379", "427"])
    check("inferred source", inferred.source, "inferred")
    check("below-floor section dropped, not silently",
          [d["section"] for d in inferred.dropped], ["323"])
    check("floor recorded", inferred.floor, DEFAULT_SECTION_FLOOR)
    check("support carries the weights that justify each section",
          [(s["section"], s["weight"]) for s in inferred.supporting],
          [("379", 0.8), ("427", 0.4)])

    print("\ncorrections beat extraction")
    fixed = build_context(DECLARED_RESULT, FACTS_EN, meta=CORPUS_META,
                          overrides={"police_station": "Wilson Garden PS",
                                     "ipc_sections": ["392"]})
    check("station override applied", fixed.police_station, "Wilson Garden PS")
    check("section override applied", fixed.ipc_sections, ["IPC 392"])
    check("override marks its own provenance", fixed.section_source, "user")

    print("\nlanguage guard")
    try:
        assert_translated("ಫಿರ್ಯಾದುದಾರರಾದ ಪೌಲ್ ಅವರು ತಮ್ಮ ಮೋಟಾರ್ ಸೈಕಲ್ ಕಳವು ಆಗಿದೆ ಎಂದು ದೂರು ನೀಡಿದ್ದಾರೆ")
        check("Kannada facts rejected", "no error raised", "NotTranslatedError")
    except NotTranslatedError:
        check("Kannada facts rejected", "NotTranslatedError", "NotTranslatedError")
    try:
        assert_translated(FACTS_EN)
        check("English facts accepted", "accepted", "accepted")
    except NotTranslatedError as exc:
        check("English facts accepted", f"rejected: {exc}", "accepted")
    # A stray Kannada digit or glyph surviving OCR must not block an English draft.
    try:
        assert_translated(FACTS_EN + " (೧೨)")
        check("stray Kannada digits tolerated", "accepted", "accepted")
    except NotTranslatedError:
        check("stray Kannada digits tolerated", "rejected", "accepted")

    print("\nfacts budget")
    long_ctx = build_context(DECLARED_RESULT, "word " * 900, meta=CORPUS_META)
    check("long facts clipped", len(long_ctx.facts_en) <= 1802, True)
    check("clipping is reported", long_ctx.facts_truncated, True)
    check("short facts not flagged", ctx.facts_truncated, False)

    print("\nauthorities are rendered, not generated")
    block = authorities_block(DECLARED_RESULT["cases"])
    check("every retrieved judgment appears",
          all(c["doc_id"] in block for c in DECLARED_RESULT["cases"]), True)
    check("matched sections shown", "sections matched: 379" in block, True)
    check("empty case list → empty block", authorities_block([]), "")
    check("model output cannot reach this block",
          "Ramesh" in block and "Ramesh" not in json.dumps(ctx.as_dict()), True)

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILED\n")
        for f in FAILURES:
            print("  " + f)
        return 1
    print("all checks passed\n")
    print("─" * 76)
    print("prompt the adapter will receive, for an inferred-section FIR:")
    print("─" * 76)
    inf_ctx = build_context(INFERRED_RESULT, FACTS_EN, meta=CORPUS_META)
    for m in inf_ctx.messages("anticipatory_bail"):
        print(f"[{m['role']}]\n{m['content']}\n")
    print(f"section provenance: {inf_ctx.section_source}"
          f" (floor {inf_ctx.section_floor}, dropped "
          f"{[d['section'] for d in inf_ctx.sections_dropped]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
