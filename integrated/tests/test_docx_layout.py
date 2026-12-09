"""The court document is described once (docx_export.layout) and rendered twice: to Word
and, through /api/draft/preview, on screen. These tests pin what both renderings share."""
import sys
import unittest
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import docx_export  # noqa: E402
from docx import Document  # noqa: E402

DRAFT = ("1. Facts supplied for this draft:\n\nThe cheque was returned unpaid.\n\n"
         "2. [ADVOCATE TO COMPLETE: allegations, applicable provisions and relief sought.]")
AUTH = ("LIST OF AUTHORITIES\n(retrieved by the pipeline, not generated — verify before filing)\n"
        "1. Ganga Ram v. State, 2019  [train_1983]")
BASE = dict(draft=DRAFT, authorities=AUTH, police_station="Basavakalyan Town PS",
            district="Bidar", date="14/10/2022", court_name="Judicial Magistrate First Class")


def texts(page, kind):
    return [b["text"] for b in page["blocks"] if b["type"] == kind]


def word_text(buf: BytesIO) -> str:
    doc = Document(buf)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        parts += [cell.text for row in table.rows for cell in row.cells]
    return "\n".join(parts)


class LayoutTests(unittest.TestCase):
    def test_complaint_subject_names_sections_once_and_agrees_in_number(self):
        one = docx_export.layout("criminal_complaint", **BASE, ipc_sections="IPC 420")
        self.assertIn("A CRIMINAL COMPLAINT UNDER SECTION 420 OF THE INDIAN PENAL CODE, 1860.",
                      texts(one, "para"))
        many = docx_export.layout("criminal_complaint", **BASE,
                                  ipc_sections="IPC 498A, IPC 304B, IPC 34")
        self.assertIn("A CRIMINAL COMPLAINT UNDER SECTIONS 498A, 304B AND 34 OF THE INDIAN "
                      "PENAL CODE, 1860.", texts(many, "para"))
        none = docx_export.layout("criminal_complaint", **BASE, ipc_sections="")
        self.assertTrue(any("[SECTIONS]" in t for t in texts(none, "para")))

    def test_bail_cause_title_does_not_repeat_ipc(self):
        page = docx_export.layout("anticipatory_bail", **BASE, ipc_sections="IPC 420",
                                  complainant_name="Rajkumar Biradar", crime_no="0201/2022")
        parties = next(b for b in page["blocks"] if b["type"] == "parties")
        self.assertIn("Under Section: 420 IPC", parties["rows"][1]["left"])
        self.assertNotIn("IPC 420 IPC", parties["rows"][1]["left"])
        self.assertEqual(parties["rows"][0]["left"].split("\n")[0], "Rajkumar Biradar")

    def test_draft_lines_become_body_blocks_and_blanks_stay_marked(self):
        page = docx_export.layout("criminal_complaint", **BASE, ipc_sections="IPC 420")
        self.assertEqual(texts(page, "body"),
                         [l for l in DRAFT.split("\n") if l.strip()])
        parties = next(b for b in page["blocks"] if b["type"] == "parties")
        self.assertIn("[COMPLAINANT NAME]", parties["rows"][0]["left"])
        self.assertIn("[ACCUSED NAME]", parties["rows"][1]["left"])

    def test_authorities_follow_a_page_break_without_their_header_lines(self):
        page = docx_export.layout("criminal_complaint", **BASE, ipc_sections="IPC 420")
        kinds = [b["type"] for b in page["blocks"]]
        self.assertLess(kinds.index("page_break"), kinds.index("note"))
        self.assertEqual(texts(page, "note"), ["1. Ganga Ram v. State, 2019  [train_1983]"])
        bare = docx_export.layout("criminal_complaint", **{**BASE, "authorities": ""},
                                  ipc_sections="IPC 420")
        self.assertNotIn("page_break", [b["type"] for b in bare["blocks"]])

    def test_word_file_carries_every_text_the_preview_shows(self):
        for doc_type in ("criminal_complaint", "anticipatory_bail"):
            kw = dict(BASE, ipc_sections="IPC 420", complainant_name="Chandan",
                      accused_name="Nirmal", crime_no="0201/2022")
            page = docx_export.layout(doc_type, **kw)
            word = word_text(docx_export.build(doc_type, **kw))
            for b in page["blocks"]:
                if b["type"] in ("heading", "para", "body", "note"):
                    self.assertIn(b["text"], word, f"{doc_type}: {b['text'][:40]}")
                elif b["type"] == "parties":
                    for row in b["rows"]:
                        self.assertIn(row["left"], word)
                        self.assertIn(row["right"], word)


if __name__ == "__main__":
    unittest.main()
