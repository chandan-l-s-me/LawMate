import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from pypdf import PdfReader


ABBREVIATION_TO_ACT = {
    "IPC": "Indian Penal Code",
    "CRPC": "Code of Criminal Procedure",
    "MVACT": "Motor Vehicles Act",
    "NDPS": "Narcotic Drugs and Psychotropic Substances Act",
    "POCSO": "Protection of Children from Sexual Offences Act",
    "ITACT": "Information Technology Act",
}

LEGAL_ACT_HINTS = {
    "penal",
    "procedure",
    "motor",
    "vehicles",
    "technology",
    "epidemic",
    "atrocities",
    "excise",
    "narcotic",
    "psychotropic",
    "children",
    "offences",
    "police",
    "evidence",
    "arms",
    "dowry",
}

ABBREVIATION_PATTERN = re.compile(
    r"\b(?:I\.?P\.?C\.?|C\.?R\.?P\.?C\.?|M\.?V\.?\s*Act|NDPS|POCSO|I\.?T\.?\s*Act)\b",
    flags=re.IGNORECASE,
)

ACT_PATTERN = re.compile(
    r"\b(?:under\s+the\s+|under\s+|of\s+the\s+|the\s+)?"
    r"(?P<name>(?:[A-Z][A-Za-z&()./\-]*\s+){0,8}(?:Act|Code|Rules|Regulation|Law))"
    r"(?:\s*,?\s*(?P<year>18\d{2}|19\d{2}|20\d{2}))?\b",
    flags=re.IGNORECASE,
)

SECTION_BLOCK_PATTERN = re.compile(
    r"\b(?:u\s*/\s*s|u\.?s\.?|under\s+sections?|under\s+sec\.?|sections?|sec\.?|s\.)\s*"
    r"(?P<block>[0-9A-Za-z()/,\-\s\.]+)",
    flags=re.IGNORECASE,
)

SINGLE_SECTION_PATTERN = re.compile(
    r"\b\d{1,4}[A-Za-z]?"
    r"(?:\([0-9A-Za-z]+\))*"
    r"(?:/[0-9A-Za-z]+(?:\([0-9A-Za-z]+\))*)*\b"
)


def normalize_whitespace(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_joined_tokens(text: str) -> str:
    # OCR often joins words like "FatalMale" or "CirclePS"; split likely boundaries.
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    text = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", text)
    text = re.sub(r"(?<=[A-Za-z])(?=\d{1,3}\b)", " ", text)
    text = re.sub(r"(?<=\d)(?=[A-Za-z])", " ", text)
    return normalize_whitespace(text)


def extract_best_age(
    text: str,
    excluded_numbers: set[str] | None = None,
    min_age: int = 0,
    max_age: int = 120,
) -> str:
    excluded = excluded_numbers or set()
    probe = split_joined_tokens(text)

    m_years = re.search(r"\b(\d{1,3})\s*years?\b", probe, flags=re.IGNORECASE)
    if m_years:
        age_val = int(m_years.group(1))
        if min_age <= age_val <= max_age and m_years.group(1) not in excluded:
            return m_years.group(1)

    m_age_label = re.search(r"\bAge\s*[:\-]?\s*(\d{1,3})\b", probe, flags=re.IGNORECASE)
    if m_age_label:
        age_val = int(m_age_label.group(1))
        if min_age <= age_val <= max_age and m_age_label.group(1) not in excluded:
            return m_age_label.group(1)

    m_after_sex = re.search(r"\b(?:Male|Female|Transgender)\s*(\d{1,3})\b", probe, flags=re.IGNORECASE)
    if m_after_sex:
        age_val = int(m_after_sex.group(1))
        if min_age <= age_val <= max_age and m_after_sex.group(1) not in excluded:
            return m_after_sex.group(1)

    return ""


def normalize_abbreviation(raw: str) -> str:
    key = re.sub(r"[^A-Za-z]", "", raw).upper()
    return ABBREVIATION_TO_ACT.get(key, raw.strip())


def is_probable_legal_act(act: str) -> bool:
    low = act.lower()

    # Common FIR header noise such as police station names ending in "PS Act".
    if re.search(r"\bps\b|\bpolice\s+station\b|\bcen\s+crime\b", low):
        return False

    if "act" not in low and "code" not in low and "rules" not in low and "law" not in low:
        return False

    return any(hint in low for hint in LEGAL_ACT_HINTS)


def canonicalize_act_name(name: str, year: str | None = None) -> str:
    clean = normalize_whitespace(name)
    clean = re.sub(r"\b(the|under|of)\b", "", clean, flags=re.IGNORECASE)
    clean = normalize_whitespace(clean)
    clean = " ".join(word.capitalize() if word.isalpha() else word for word in clean.split())
    if year and year not in clean:
        clean = f"{clean}, {year}"
    return clean


def extract_acts(sentence: str) -> set[str]:
    acts: set[str] = set()

    for match in ABBREVIATION_PATTERN.finditer(sentence):
        acts.add(normalize_abbreviation(match.group(0)))

    for match in ACT_PATTERN.finditer(sentence):
        name = match.group("name")
        year = match.group("year")
        act = canonicalize_act_name(name, year)
        # Skip very generic accidental matches.
        if len(act.split()) >= 2 and is_probable_legal_act(act):
            acts.add(act)

    return acts


def parse_section_block(block: str) -> set[str]:
    out: set[str] = set()
    block = block.strip(" .,:;-")

    # Remove connector words that sometimes appear inside OCR text.
    block = re.sub(r"\b(and|to|read\s+with|r/w|rw)\b", ",", block, flags=re.IGNORECASE)

    for token in re.split(r"[,;]", block):
        token = token.strip()
        if not token:
            continue

        # Extract section-like chunks from each token.
        for sec_match in SINGLE_SECTION_PATTERN.finditer(token):
            sec = sec_match.group(0).strip()
            if not sec:
                continue
            # Split chained values like 3/4 into both 3 and 4, but keep 120B/34 style too.
            if "/" in sec:
                parts = [p.strip() for p in sec.split("/") if p.strip()]
                if len(parts) > 1 and all(re.fullmatch(r"\d{1,4}[A-Za-z]?(?:\([0-9A-Za-z]+\))*", p) for p in parts):
                    out.update(parts)
                else:
                    out.add(sec)
            else:
                out.add(sec)

    return out


def extract_sections(sentence: str) -> set[str]:
    sections: set[str] = set()
    for match in SECTION_BLOCK_PATTERN.finditer(sentence):
        block = match.group("block")
        sections.update(parse_section_block(block))
    return sections


def read_first_page_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    if not reader.pages:
        return ""
    return reader.pages[0].extract_text() or ""


def extract_fir_metadata(first_page_text: str) -> tuple[str, str, str]:
    clean = normalize_whitespace(first_page_text)

    crime_no = ""
    ps_name = ""

    crime_match = re.search(r"Crime\s*No\s*:\s*([0-9]{1,8}\s*/\s*[0-9]{4})", clean, flags=re.IGNORECASE)
    if crime_match:
        crime_no = re.sub(r"\s+", "", crime_match.group(1).strip())

    act_match = re.search(r"Act\s*&\s*Section\s*:", clean, flags=re.IGNORECASE)
    if act_match:
        prefix = clean[: act_match.start()]
        ps_candidates = list(re.finditer(r"PS\s*:\s*", prefix, flags=re.IGNORECASE))
        if ps_candidates:
            start = ps_candidates[-1].end()
            ps_name = normalize_whitespace(prefix[start:])
            # Trim if OCR smears into known next labels.
            ps_name = re.split(r"\b(?:Act\s*&\s*Section|Crime\s*No|FIR\s*Date|Circle/Sub\s*Division)\b", ps_name, flags=re.IGNORECASE)[0].strip()

    if not ps_name:
        # Fallback: explicit header-aligned pattern.
        ps_match = re.search(
            r"Circle/Sub\s*Division\s*:\s*.*?PS\s*:\s*(.*?)\s*Act\s*&\s*Section\s*:",
            clean,
            flags=re.IGNORECASE,
        )
        if ps_match:
            ps_name = normalize_whitespace(ps_match.group(1))

    ps_compact = re.sub(r"[^A-Za-z0-9]", "", ps_name)
    if ps_compact and crime_no:
        fir_id = f"{ps_compact}{crime_no}"
    else:
        fir_id = ps_compact or crime_no

    return crime_no, ps_name, fir_id


def qualified_fir_id(district: str, fir_id: str) -> str:
    """Station name plus crime number is not unique across Karnataka: Ballari and
    Belagavi City each have an "APMC Yard PS" that registered crime 0002/2023. The
    district makes the id unique: "BelagaviCity_APMCYardPS0002/2023"."""
    district_compact = re.sub(r"[^A-Za-z0-9]", "", district or "")
    if not district_compact or not fir_id:
        return fir_id
    return f"{district_compact}_{fir_id}"


def extract_first_page_fields(first_page_text: str) -> dict:
    clean = normalize_whitespace(first_page_text)

    district = ""
    subdivision = ""
    fir_date = ""
    address = ""

    district_match = re.search(r"\bDistrict\s*:\s*(.*?)(?=\s*Crime\s*No\s*:|\s*FIR\s*Date\s*:|\s*Circle/Sub\s*Division\s*:)", clean, flags=re.IGNORECASE)
    if district_match:
        district = normalize_whitespace(district_match.group(1))

    # Regex + split fallback handles OCR cases where spaces disappear between labels.
    sub_match = re.search(r"Circle/Sub\s*Division\s*:\s*(.*?)(?=PS\s*:|Act\s*&\s*Section\s*:)", clean, flags=re.IGNORECASE)
    if sub_match:
        subdivision = normalize_whitespace(sub_match.group(1))
    else:
        parts = re.split(r"Circle/Sub\s*Division\s*:\s*", clean, flags=re.IGNORECASE)
        if len(parts) > 1:
            subdivision = normalize_whitespace(re.split(r"PS\s*:\s*|Act\s*&\s*Section\s*:", parts[1], flags=re.IGNORECASE)[0])

    date_match = re.search(r"FIR\s*Date\s*:\s*([0-9]{2}/[0-9]{2}/[0-9]{4})", clean, flags=re.IGNORECASE)
    if date_match:
        fir_date = date_match.group(1).strip()
    else:
        parts = re.split(r"FIR\s*Date\s*:\s*", clean, flags=re.IGNORECASE)
        if len(parts) > 1:
            m = re.search(r"([0-9]{2}/[0-9]{2}/[0-9]{4})", parts[1])
            if m:
                fir_date = m.group(1).strip()

    addr_match = re.search(
        r"4\.\(a\)\s*Place\s*of\s*occurence\s*with\s*full\s*address\s*(.*?)(?=\(b\)\s*Distance\s*from\s*PS\s*:)",
        clean,
        flags=re.IGNORECASE,
    )
    if addr_match:
        address = normalize_whitespace(addr_match.group(1))

    return {
        "district": district,
        "subdivision": subdivision,
        "fir_date": fir_date,
        "address": address,
    }


def extract_between(full_text: str, start_pattern: str, end_pattern: str) -> str:
    s = re.search(start_pattern, full_text, flags=re.IGNORECASE)
    if not s:
        return ""
    e = re.search(end_pattern, full_text[s.end() :], flags=re.IGNORECASE)
    if not e:
        return full_text[s.end() :]
    return full_text[s.end() : s.end() + e.start()]


def extract_fir_contents(full_text: str) -> str:
    if not full_text:
        return ""

    text = full_text.replace("\r\n", "\n").replace("\r", "\n")

    start = re.search(
        r"10\.\s*F\.?\s*I\.?\s*R\.?\s*Contents(?:\s*\([^\)]*\))?\s*:?",
        text,
        flags=re.IGNORECASE,
    )
    if not start:
        return ""

    tail = text[start.end() :]

    end_idx = -1

    numbered_next_block = re.search(r"(?<!\d)(?:11|12|13)\.\s*(?:\([ab]\))?", tail, flags=re.IGNORECASE)
    if numbered_next_block:
        end_idx = numbered_next_block.start()

    if end_idx == -1:
        marker_fallback = re.search(r"\b(?:Action\s*Taken|Signature\s*/\s*Thumb|Date\s*and\s*time\s*of\s*dispatch)\b", tail, flags=re.IGNORECASE)
        if marker_fallback:
            end_idx = marker_fallback.start()

    contents = tail[:end_idx] if end_idx != -1 else tail
    return contents.strip("\n ")


def _parse_accused_name_first(clean: str, expected: int) -> list[dict]:
    """Rows laid out as '<n> NAME(A<k>) ,<address> Accused <type> <sex> <age> <occupation>'.

    In the KSP layout the sex and age come before the name, and the main parser reads
    them from the text preceding each (A<k>) mark. In this layout they follow the mark,
    so reading backwards picks up the previous accused's sex and age. Used only when
    every (A<k>) mark is found as the start of a row; otherwise the caller falls back.
    """
    rows = list(re.finditer(r"(?<!\S)(\d{1,3})\s+([A-Z][A-Z0-9 .'/&@\-]{0,80}?)\s*\(\s*(A\s*\d+)\s*\)", clean))
    if len(rows) != expected:
        return []
    out = []
    for i, m in enumerate(rows):
        end = rows[i + 1].start() if i + 1 < len(rows) else len(clean)
        tail = clean[m.end():end]
        sa = re.search(r"(Male|Female|Transgender)\s*(\d{1,3})", tail, flags=re.IGNORECASE)
        out.append({
            "accused_id": re.sub(r"\s+", "", m.group(3)).upper(),
            "name": normalize_whitespace(m.group(2)).strip(" ,;:-"),
            "sex": sa.group(1).title() if sa else "",
            "age": sa.group(2) if sa and int(sa.group(2)) <= 120 else "",
            "address": normalize_whitespace(re.split(r"\bAccused\b", tail, maxsplit=1)[0]).strip(" ,;:-"),
            "raw": normalize_whitespace(clean[m.start():end]),
        })
    return out


def parse_accused_table(full_text: str) -> list[dict]:
    clean_full = normalize_whitespace(full_text)
    victim_start = re.search(
        r"7\.\s*Details\s*of\s*Victims\s*with\s*full\s*particulars",
        clean_full,
        flags=re.IGNORECASE,
    )
    clean = clean_full[: victim_start.start()] if victim_start else clean_full

    out: list[dict] = []
    row_starts = list(re.finditer(r"(?<!\d)(\d{1,3})\s*Accused\b", clean, flags=re.IGNORECASE))
    id_marks = list(re.finditer(r"\(A\s*\d+\)", clean, flags=re.IGNORECASE))

    if not id_marks:
        return []

    if not row_starts:
        # No "<n> Accused" row starts: the name-first layout, handled separately so
        # the KSP layout below keeps exactly its original behaviour.
        name_first = _parse_accused_name_first(clean, len(id_marks))
        if name_first:
            return name_first

    row_start_positions = [m.start() for m in row_starts]

    for i, idm in enumerate(id_marks):
        accused_id = re.sub(r"\s+", "", idm.group(0).strip("()")).upper()

        prev_id_end = id_marks[i - 1].end() if i > 0 else 0
        next_id_start = id_marks[i + 1].start() if i + 1 < len(id_marks) else len(clean)
        next_row_starts = [p for p in row_start_positions if p > idm.start()]
        next_row_start = next_row_starts[0] if next_row_starts else len(clean)
        row_end = min(next_row_start, next_id_start)

        candidate_row_starts = [p for p in row_start_positions if prev_id_end <= p <= idm.start()]
        row_start = candidate_row_starts[-1] if candidate_row_starts else max(prev_id_end, idm.start() - 180)

        row_chunk = clean[row_start:row_end].strip()
        row_chunk_norm = split_joined_tokens(row_chunk)

        name_part = row_chunk_norm.split(accused_id, 1)[0]
        if "Accused" in name_part:
            name_part = name_part.split("Accused", 1)[1]

        name_part = re.sub(r"\b(Common\s*man|Unknown|Male|Female|Transgender|Others?|Adult|Minor|PI\s*Specify|Age|Occupation|Person\s*Type|Type|Sl\.No\.)\b", " ", name_part, flags=re.IGNORECASE)
        name_part = re.sub(r"\b\d{1,3}\b", " ", name_part)
        name = normalize_whitespace(name_part).strip(" ,;:-")

        sex_age_match = re.search(r"(Male|Female|Transgender)\s*(\d{1,3})", row_chunk_norm, flags=re.IGNORECASE)
        sex = ""
        age = ""
        if sex_age_match:
            sex = sex_age_match.group(1).title()
            if int(sex_age_match.group(2)) <= 120:
                age = sex_age_match.group(2)

        if not sex:
            sex_match = re.search(r"(Male|Female|Transgender)", row_chunk_norm, flags=re.IGNORECASE)
            sex = sex_match.group(1).title() if sex_match else ""

        if not age:
            row_no_match = re.match(r"\s*(\d{1,3})\s*Accused\b", row_chunk_norm, flags=re.IGNORECASE)
            row_no = row_no_match.group(1) if row_no_match else ""
            accused_no_match = re.search(r"\(A\s*(\d+)\)", row_chunk_norm, flags=re.IGNORECASE)
            accused_no = accused_no_match.group(1) if accused_no_match else ""
            age = extract_best_age(
                row_chunk_norm,
                excluded_numbers={n for n in {row_no, accused_no} if n},
                min_age=0,
                max_age=120,
            )

        address = ""
        after_id = row_chunk_norm.split(accused_id, 1)
        if len(after_id) > 1:
            address = normalize_whitespace(after_id[1]).strip(" ,;:-")

        out.append(
            {
                "accused_id": accused_id,
                "name": name,
                "sex": sex,
                "age": age,
                "address": address,
                "raw": normalize_whitespace(row_chunk),
            }
        )

    # Deduplicate while preserving order.
    deduped: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for row in out:
        key = (row["accused_id"], row["name"], row["address"])
        if key not in seen:
            seen.add(key)
            deduped.append(row)
    return deduped


def parse_victim_table(full_text: str) -> list[dict]:
    block = extract_between(
        full_text,
        r"7\.\s*Details\s*of\s*Victims\s*with\s*full\s*particulars",
        r"8\.\s*Particulars\s*of\s*Property",
    )
    if not block:
        return []

    clean = normalize_whitespace(block)

    # Victim rows begin with a serial number followed by an uppercase name. The
    # whitespace between them is not optional: `normalize_whitespace` above collapses
    # the table's column gap to a single space, so a pattern that required the number
    # and the name to be adjacent matched nothing at all and every FIR parsed as
    # having no victims. `parse_accused_table` allows the same gap with `\s*`.
    # Not after ';', ',' or '/': that is a house or ward number inside an address
    # ("R/O;5TH WARD"), which would otherwise start a phantom victim row. Likewise an
    # ordinal ("2ND STAGE", "4TH BLOCK") is part of an address, not a serial number.
    row_starts = list(re.finditer(r"(?<![\d;,/])(\d{1,2})(?!(?:ST|ND|RD|TH)\b)\s*(?=[A-Z]{2,})", clean))
    if not row_starts:
        return []

    rows: list[str] = []
    for i, m in enumerate(row_starts):
        start = m.start()
        end = row_starts[i + 1].start() if i + 1 < len(row_starts) else len(clean)
        rows.append(clean[start:end].strip())

    out: list[dict] = []
    injury_keywords = r"Fatal|Minor|Simple|Grievious|Grievous|Hurt|No\s*Injury|Injury"
    sex_keywords = r"Male|Female|Transgender|Others?"
    occupation_keywords = r"Driver|Housewife|Businessman|Labourer|Farmer|Student|Police\s*officer|Worker|Coolie"

    for row in rows:
        row_norm = split_joined_tokens(row)
        row_no = ""
        name = ""
        sex = ""
        age = ""
        injury = ""

        m_no = re.match(r"(\d{1,2})", row_norm)
        if m_no:
            row_no = m_no.group(1)
            body = row_norm[m_no.end() :].strip()
        else:
            body = row_norm

        m_name = re.match(
            r"([A-Z][A-Za-z .'/\-]{2,220}?)(?=(?:\b(?:"
            + injury_keywords
            + r"|"
            + sex_keywords
            + r"|"
            + occupation_keywords
            + r")\b|\b\d{1,3}\s*years?\b|$))",
            body,
            flags=re.IGNORECASE,
        )
        if m_name:
            name = normalize_whitespace(m_name.group(1)).strip(" ,;:-")
        else:
            name = normalize_whitespace(" ".join(body.split()[:6]))

        m_sex = re.search(r"\b(" + sex_keywords + r")\b", body, flags=re.IGNORECASE)
        if m_sex:
            sex = m_sex.group(1).title()

        age = extract_best_age(body, excluded_numbers={row_no} if row_no else set(), min_age=0, max_age=120)

        m_injury = re.search(r"\b(" + injury_keywords + r")\b", body, flags=re.IGNORECASE)
        if m_injury:
            injury = normalize_whitespace(m_injury.group(1)).title()

        out.append(
            {
                "sl_no": row_no,
                "name": name,
                "sex": sex,
                "age": age,
                "injury": injury,
                "raw": normalize_whitespace(row),
            }
        )

    deduped: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for row in out:
        key = (row["sl_no"], row["raw"])
        if key not in seen:
            seen.add(key)
            deduped.append(row)
    return deduped


def extract_act_section_block(first_page_text: str) -> str:
    clean = normalize_whitespace(first_page_text)
    match = re.search(
        r"Act\s*&\s*Section\s*:\s*(.+?)(?=\s*\d+\.\([a-z]\)|\s*\d+\.\s|\s*Information\s+received|$)",
        clean,
        flags=re.IGNORECASE,
    )
    if not match:
        return ""

    block = match.group(1).strip()
    block = re.sub(r"\s*2\.\(b\)\s*$", "", block, flags=re.IGNORECASE)
    return block.strip(" ;,.")


def find_matching_paren(text: str, open_idx: int) -> int:
    depth = 0
    for i in range(open_idx, len(text)):
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
    return -1


def find_section_paren_start(text: str, start_idx: int) -> int:
    i = start_idx
    while i < len(text):
        open_idx = text.find("(", i)
        if open_idx == -1:
            return -1
        tail = text[open_idx + 1 : open_idx + 40]
        if re.match(r"\s*(u\s*/\s*s|u\.?s\.?|under\s+sections?|sec\.?|sections?|ch(?:apter)?\.?)", tail, flags=re.IGNORECASE):
            return open_idx
        i = open_idx + 1
    return -1


def normalize_act_text(raw_act: str) -> str:
    act = normalize_whitespace(raw_act).strip(" ,;:-")
    upper = act.upper().replace(".", "").strip()
    if upper in {"IPC", "IPC 1860"}:
        return "Indian Penal Code, 1860"
    if upper in {"CRPC", "CRPC 1973", "CR PC", "CR.P.C", "CR.P.C 1973"}:
        return "Code of Criminal Procedure, 1973"
    return act


def parse_sections_text(sections_text: str) -> list[str]:
    text = normalize_whitespace(sections_text)
    text = re.sub(r"^(u\s*/\s*s|u\.?s\.?|under\s+sections?|under\s+section|sections?|section|sec\.?|ch(?:apter)?\.?)[\s\-:]*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(and|read\s+with|r/w|rw)\b", ",", text, flags=re.IGNORECASE)

    raw_tokens = [t.strip() for t in re.split(r"[,;]", text) if t.strip()]
    out: list[str] = []
    for token in raw_tokens:
        token = re.sub(r"\s*\(\s*", "(", token)
        token = re.sub(r"\s*\)\s*", ")", token)
        token = token.strip(" .:-")
        if not token:
            continue

        if "/" in token:
            parts = [p.strip() for p in token.split("/") if p.strip()]
            if len(parts) > 1 and all(re.fullmatch(r"\d{1,4}[A-Za-z]?(?:\([^)]+\))*", p) for p in parts):
                out.extend(parts)
                continue

        out.append(token)

    # Deduplicate while preserving order.
    deduped: list[str] = []
    seen: set[str] = set()
    for sec in out:
        if sec not in seen:
            seen.add(sec)
            deduped.append(sec)
    return deduped


def parse_act_section_pairs(block: str) -> list[tuple[str, list[str]]]:
    pairs: list[tuple[str, list[str]]] = []
    cursor = 0

    while cursor < len(block):
        open_idx = find_section_paren_start(block, cursor)
        if open_idx == -1:
            break

        close_idx = find_matching_paren(block, open_idx)
        if close_idx == -1:
            break

        act_text = normalize_act_text(block[cursor:open_idx])
        sec_text = block[open_idx + 1 : close_idx]
        sections = parse_sections_text(sec_text)

        if act_text and sections:
            pairs.append((act_text, sections))

        cursor = close_idx + 1
        while cursor < len(block) and block[cursor] in " ;,":
            cursor += 1

    return pairs


def read_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    chunks: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text:
            chunks.append(text)
    return "\n".join(chunks)


def split_sentences(text: str) -> list[str]:
    # FIRs can be noisy; split on punctuation while keeping robust behavior for OCR text.
    parts = re.split(r"(?<=[.;:!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def process_pdf(pdf_path: Path) -> dict:
    first_page = read_first_page_text(pdf_path)
    crime_no, ps_name, fir_id = extract_fir_metadata(first_page)
    header_fields = extract_first_page_fields(first_page)
    fir_id = qualified_fir_id(header_fields.get("district", ""), fir_id)
    act_section_block = extract_act_section_block(first_page)
    raw_text = read_pdf_text(pdf_path)

    accused_rows = parse_accused_table(raw_text)
    victim_rows = parse_victim_table(raw_text)

    acts: set[str] = set()
    sections: set[str] = set()
    act_to_sections: dict[str, set[str]] = defaultdict(set)

    if act_section_block:
        for act, sec_list in parse_act_section_pairs(act_section_block):
            acts.add(act)
            sections.update(sec_list)
            act_to_sections[act].update(sec_list)
    else:
        # Fallback for files where heading text is not OCR-extracted reliably.
        normalized = normalize_whitespace(raw_text)
        sentences = split_sentences(normalized)

        for sentence in sentences:
            sent_acts = extract_acts(sentence)
            sent_sections = extract_sections(sentence)

            acts.update(sent_acts)
            sections.update(sent_sections)

            if sent_acts and sent_sections:
                for act in sent_acts:
                    act_to_sections[act].update(sent_sections)

    # If sections exist with no local act context, keep them visible.
    mapped_sections = set().union(*act_to_sections.values()) if act_to_sections else set()
    unlinked_sections = sections - mapped_sections

    return {
        "pdf": pdf_path.name,
        "crime_no": crime_no,
        "ps": ps_name,
        "fir_id": fir_id,
        "district": header_fields.get("district", ""),
        "subdivision": header_fields.get("subdivision", ""),
        "fir_date": header_fields.get("fir_date", ""),
        "address": header_fields.get("address", ""),
        "act_section_block": act_section_block,
        "acts": sorted(acts),
        "sections": sorted(sections, key=section_sort_key),
        "act_to_sections": {
            act: sorted(sec_set, key=section_sort_key)
            for act, sec_set in sorted(act_to_sections.items(), key=lambda x: x[0])
        },
        "unlinked_sections": sorted(unlinked_sections, key=section_sort_key),
        "accused_rows": accused_rows,
        "victim_rows": victim_rows,
    }


def section_sort_key(value: str):
    m = re.match(r"^(\d+)", value)
    if m:
        return (0, int(m.group(1)), value)
    return (1, 0, value)


def print_result(result: dict) -> None:
    print(f"\n=== {result['pdf']} ===")

    if result["acts"]:
        print("Acts found:")
        for act in result["acts"]:
            print(f"  - {act}")
    else:
        print("Acts found: none")

    if result["sections"]:
        print("Sections found:")
        print("  - " + ", ".join(result["sections"]))
    else:
        print("Sections found: none")

    if result["act_to_sections"]:
        print("Act -> Sections:")
        for act, sec_list in result["act_to_sections"].items():
            print(f"  - {act}: {', '.join(sec_list)}")

    if result["unlinked_sections"]:
        print("Sections with no nearby Act mention:")
        print("  - " + ", ".join(result["unlinked_sections"]))


def write_json_output(path: Path, per_pdf_results: list[dict], combined: dict) -> None:
    payload = {
        "per_pdf": per_pdf_results,
        "combined_summary": combined,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_csv_output(path: Path, per_pdf_results: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["fir_id", "crime_no", "ps", "pdf", "act", "section", "link_type"])

        for result in per_pdf_results:
            pdf_name = result["pdf"]
            fir_id = result.get("fir_id", "")
            crime_no = result.get("crime_no", "")
            ps_name = result.get("ps", "")

            for act, sections in result["act_to_sections"].items():
                for sec in sections:
                    writer.writerow([fir_id, crime_no, ps_name, pdf_name, act, sec, "act_mapped"])

            for sec in result["unlinked_sections"]:
                writer.writerow([fir_id, crime_no, ps_name, pdf_name, "", sec, "unlinked"])


def write_detailed_case_csv(path: Path, per_pdf_results: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "fir_id",
                "police_station",
                "district",
                "subdivision",
                "address",
                "act",
                "section",
                "victims",
                "accused",
                "date",
                "pdf",
                "crime_no",
            ]
        )

        for result in per_pdf_results:
            acts = sorted(result.get("acts", []))
            sections = sorted(result.get("sections", []), key=section_sort_key)

            victims = result.get("victim_rows", [])
            accused = result.get("accused_rows", [])

            writer.writerow(
                [
                    result.get("fir_id", ""),
                    result.get("ps", ""),
                    result.get("district", ""),
                    result.get("subdivision", ""),
                    result.get("address", ""),
                    json.dumps(acts, ensure_ascii=False),
                    json.dumps(sections, ensure_ascii=False),
                    json.dumps(victims, ensure_ascii=False),
                    json.dumps(accused, ensure_ascii=False),
                    result.get("fir_date", ""),
                    result.get("pdf", ""),
                    result.get("crime_no", ""),
                ]
            )


def simplify_people_age_sex(
    rows: list[dict],
    dedupe_age_spillover: bool = False,
    min_age: int | None = None,
    max_age: int = 120,
) -> list[dict]:
    out: list[dict] = []
    for row in rows:
        age = str(row.get("age", "")).strip()
        sex = str(row.get("sex", "")).strip()

        if sex:
            sex = sex.title()
            if sex not in {"Male", "Female", "Transgender"}:
                sex = ""

        if age and age.isdigit():
            age_i = int(age)
            if age_i > max_age:
                age = ""
            if min_age is not None and age and age_i < min_age:
                age = ""
        else:
            age = ""

        # Preserve one tuple per parsed person row, even if age is blank.
        out.append({"age": age, "sex": sex})
    return out


SPLIT_COLUMNS = [
    "fir_id",
    "police_station",
    "district",
    "subdivision",
    "address",
    "act",
    "section",
    "victims_age_sex",
    "accused_age_sex",
    "date",
    "pdf",
    "crime_no",
]
CONSOLIDATED_COLUMNS = [
    "fir_id",
    "police_station",
    "district",
    "subdivision",
    "address",
    "acts_and_sections",
    "victims_age_sex",
    "accused_age_sex",
    "date",
    "pdf",
    "crime_no",
]


def split_rows(per_pdf_results: list[dict]):
    """One row per (FIR, act, section), with only age/sex kept for people."""
    for result in per_pdf_results:
        victim_age_sex = simplify_people_age_sex(result.get("victim_rows", []), max_age=120)
        accused_age_sex = simplify_people_age_sex(
            result.get("accused_rows", []),
            dedupe_age_spillover=True,
            max_age=120,
        )
        pairs = [(act, sec) for act, sec_list in result.get("act_to_sections", {}).items() for sec in sec_list]
        # Keep unlinked sections if any, and one row even for an FIR with no sections.
        pairs += [("", sec) for sec in result.get("unlinked_sections", [])]
        for act, sec in pairs or [("", "")]:
            yield [
                result.get("fir_id", ""),
                result.get("ps", ""),
                result.get("district", ""),
                result.get("subdivision", ""),
                result.get("address", ""),
                act,
                sec,
                json.dumps(victim_age_sex, ensure_ascii=False),
                json.dumps(accused_age_sex, ensure_ascii=False),
                result.get("fir_date", ""),
                result.get("pdf", ""),
                result.get("crime_no", ""),
            ]


def write_detailed_split_csv(path: Path, per_pdf_results: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(SPLIT_COLUMNS)
        writer.writerows(split_rows(per_pdf_results))


def consolidate_split_rows(rows) -> list[dict]:
    """One row per FIR from split rows (dicts keyed by SPLIT_COLUMNS), with the acts
    and sections folded into "[Act:{s1,s2}, ...]". Rows merge only when they share a
    fir_id: since the id carries the district, two different FIRs never combine,
    while the same FIR saved as two PDFs does. Other fields come from its first PDF."""
    first: dict[str, dict] = {}
    acts: dict[str, dict[str, set]] = {}
    for row in rows:
        fir_id = row["fir_id"]
        if fir_id not in first:
            first[fir_id] = row
            acts[fir_id] = defaultdict(set)
        if row["section"]:
            acts[fir_id][row["act"]].add(row["section"])
    out = []
    for fir_id, row in first.items():
        groups = ", ".join(f"{act}:{{{','.join(sorted(secs))}}}" for act, secs in sorted(acts[fir_id].items()))
        out.append({col: row.get(col, "") for col in CONSOLIDATED_COLUMNS} | {"acts_and_sections": f"[{groups}]"})
    return out


def write_consolidated_csv(path: Path, per_pdf_results: list[dict]) -> None:
    rows = [dict(zip(SPLIT_COLUMNS, r)) for r in split_rows(per_pdf_results)]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CONSOLIDATED_COLUMNS)
        writer.writeheader()
        writer.writerows(consolidate_split_rows(rows))


def safe_output_path(path: Path) -> Path:
    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix
    parent = path.parent

    for i in range(1, 100):
        candidate = parent / f"{stem}_new{i}{suffix}"
        if not candidate.exists():
            return candidate
    return parent / f"{stem}_new{suffix}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract Acts and Sections from FIR PDFs (handles common wording variations)."
    )
    parser.add_argument(
        "--input",
        default=".",
        help="Folder containing FIR PDF files (default: current directory)",
    )
    parser.add_argument(
        "--pattern",
        default="*.pdf",
        help="Glob pattern for FIR files (default: *.pdf)",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="Optional output JSON file path, e.g. results.json",
    )
    parser.add_argument(
        "--csv-out",
        default=None,
        help="Optional output CSV file path, e.g. results.csv",
    )
    parser.add_argument(
        "--detailed-csv-out",
        default=None,
        help="Optional detailed one-row-per-FIR CSV path with victims/accused JSON columns",
    )
    parser.add_argument(
        "--detailed-split-csv-out",
        default=None,
        help="Optional exploded CSV path with one row per act-section and only age/sex for victims and accused",
    )
    parser.add_argument(
        "--consolidated-csv-out",
        default=None,
        help="Optional one-row-per-FIR CSV path with acts and sections as '[Act:{s1,s2}]'",
    )
    args = parser.parse_args()

    input_dir = Path(args.input)
    pdf_files = sorted(input_dir.glob(args.pattern))

    if not pdf_files:
        print("No PDF files found.")
        return

    all_acts: set[str] = set()
    all_sections: set[str] = set()
    per_pdf_results: list[dict] = []

    for pdf_path in pdf_files:
        result = process_pdf(pdf_path)
        print_result(result)
        per_pdf_results.append(result)
        all_acts.update(result["acts"])
        all_sections.update(result["sections"])

    print("\n=== Combined Summary (All PDFs) ===")
    if all_acts:
        print("Unique Acts:")
        for act in sorted(all_acts):
            print(f"  - {act}")
    else:
        print("Unique Acts: none")

    if all_sections:
        print("Unique Sections:")
        print("  - " + ", ".join(sorted(all_sections, key=section_sort_key)))
    else:
        print("Unique Sections: none")

    combined_summary = {
        "unique_acts": sorted(all_acts),
        "unique_sections": sorted(all_sections, key=section_sort_key),
        "total_pdfs": len(pdf_files),
    }

    if args.json_out:
        json_path = Path(args.json_out)
        try:
            write_json_output(json_path, per_pdf_results, combined_summary)
            print(f"\nJSON exported to: {json_path}")
        except PermissionError:
            alt_json = safe_output_path(json_path)
            write_json_output(alt_json, per_pdf_results, combined_summary)
            print(f"\nJSON path was locked; exported to: {alt_json}")

    if args.csv_out:
        csv_path = Path(args.csv_out)
        try:
            write_csv_output(csv_path, per_pdf_results)
            print(f"CSV exported to: {csv_path}")
        except PermissionError:
            alt_csv = safe_output_path(csv_path)
            write_csv_output(alt_csv, per_pdf_results)
            print(f"CSV path was locked; exported to: {alt_csv}")

    if args.detailed_csv_out:
        detailed_path = Path(args.detailed_csv_out)
        try:
            write_detailed_case_csv(detailed_path, per_pdf_results)
            print(f"Detailed CSV exported to: {detailed_path}")
        except PermissionError:
            alt_detailed = safe_output_path(detailed_path)
            write_detailed_case_csv(alt_detailed, per_pdf_results)
            print(f"Detailed CSV path was locked; exported to: {alt_detailed}")

    if args.detailed_split_csv_out:
        detailed_split_path = Path(args.detailed_split_csv_out)
        try:
            write_detailed_split_csv(detailed_split_path, per_pdf_results)
            print(f"Detailed split CSV exported to: {detailed_split_path}")
        except PermissionError:
            alt_split = safe_output_path(detailed_split_path)
            write_detailed_split_csv(alt_split, per_pdf_results)
            print(f"Detailed split CSV path was locked; exported to: {alt_split}")

    if args.consolidated_csv_out:
        consolidated_path = Path(args.consolidated_csv_out)
        try:
            write_consolidated_csv(consolidated_path, per_pdf_results)
            print(f"Consolidated CSV exported to: {consolidated_path}")
        except PermissionError:
            alt_consolidated = safe_output_path(consolidated_path)
            write_consolidated_csv(alt_consolidated, per_pdf_results)
            print(f"Consolidated CSV path was locked; exported to: {alt_consolidated}")


if __name__ == "__main__":
    main()
