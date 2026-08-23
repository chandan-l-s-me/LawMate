"""
STEP 1: Generate synthetic dataset
===================================
- Reads your FIR CSV
- Translates Kannada text to English using Llama 3.2 3B
- Generates Criminal Complaint + Anticipatory Bail drafts
- Saves output as JSON

Run in Colab after:
  - Setting runtime to T4 GPU
  - Running the setup cell below
"""

# ============================================================
# SETUP CELL (run this first in Colab)
# ============================================================
# !pip install -q transformers accelerate torch pandas sentencepiece
# from huggingface_hub import login
# login()  # enter your HF token
# from google.colab import drive
# drive.mount('/content/drive')
# ============================================================

import re
import gc
import json
import time
import pandas as pd
import torch
from transformers import pipeline

# ────────────────────────────────────────────────────────────
# 1. LOAD MODEL (Llama 3.2 3B — fast, fits easily on T4)
# ────────────────────────────────────────────────────────────

def load_model():
    print("Loading Llama 3.2 3B Instruct...")
    pipe = pipeline(
        "text-generation",
        model="meta-llama/Llama-3.2-3B-Instruct",
        device_map="auto",
        torch_dtype=torch.float16,
    )
    print("Model loaded.")
    return pipe


# ────────────────────────────────────────────────────────────
# 2. HELPER: call the model
# ────────────────────────────────────────────────────────────

def call_model(pipe, prompt, max_new_tokens=900):
    messages = [{"role": "user", "content": prompt}]
    try:
        out = pipe(messages, max_new_tokens=max_new_tokens, do_sample=False)
        return out[0]["generated_text"][-1]["content"].strip()
    except Exception as e:
        print(f"  model call failed: {e}")
        return ""
    finally:
        torch.cuda.empty_cache()
        gc.collect()


# ────────────────────────────────────────────────────────────
# 3. TRANSLATION PROMPT
# ────────────────────────────────────────────────────────────

def translate(pipe, kannada_text):
    if not kannada_text or not kannada_text.strip():
        return ""
    prompt = f"""You are a professional Kannada-to-English translator for Indian legal/police documents.

Translate the following Kannada FIR text into clear formal English. Rules:
- Preserve all names of people, places, vehicle numbers, addresses exactly (transliterate, do not translate them as common nouns)
- Do not add or invent any information
- Output ONLY the English translation, nothing else

Kannada text:
{kannada_text.strip()}"""
    return call_model(pipe, prompt, max_new_tokens=600)


# ────────────────────────────────────────────────────────────
# 4. DRAFTING PROMPTS
# ────────────────────────────────────────────────────────────

def draft_criminal_complaint(pipe, row):
    prompt = f"""You are an expert Indian legal drafter. Write the numbered Facts paragraphs for a Criminal Complaint petition to be filed in a Karnataka court.

Case details:
- Police Station: {row['police_station']}, {row['district']}
- Date of Incident: {row['date']}
- IPC Sections: {', '.join(row['ipc_sections'])}
- Victim details: {row['victims_age_sex']}
- Accused details: {row['accused_age_sex']}
- Facts (from FIR): {row['facts_en']}

Write numbered paragraphs 1 onwards in formal Indian legal English ("That the complainant submits...", "That thereafter..."). Rules:
- Refer to the accused consistently as "the accused" or by their name once introduced — never use place names or addresses as a substitute name for the accused
- Do not invent facts not present above
- End with: jurisdiction paragraph, court-fee paragraph, and prayer paragraph citing the IPC sections above
- Output ONLY the numbered paragraphs, nothing else"""
    return call_model(pipe, prompt, max_new_tokens=900)


def draft_anticipatory_bail(pipe, row):
    prompt = f"""You are an expert Indian legal drafter. Write the numbered paragraphs for an Anticipatory Bail Application under Section 438 Cr.P.C. to be filed in a Karnataka court.

Case details:
- Police Station: {row['police_station']}, {row['district']}
- Crime No: {row['crime_no']}
- Date: {row['date']}
- IPC Sections: {', '.join(row['ipc_sections'])}
- Applicant (accused) details: {row['accused_age_sex']}
- FIR Facts (prosecution version): {row['facts_en']}

Write exactly 7 numbered paragraphs:
1. Prosecution story in brief (based strictly on facts above)
2. That the applicant is innocent and falsely implicated
3. That no incriminating article has been recovered from the applicant
4. That the applicant has no past criminal record
5. That the applicant apprehends arrest in connection with the above case
6. That the applicant is ready and willing to cooperate with investigation
7. That the applicant undertakes not to misuse bail and to abide by all conditions

End with a Prayer paragraph seeking anticipatory bail citing the IPC sections above.

Rules:
- Refer to applicant consistently as "the applicant" — never use place names as a substitute name
- Use formal Indian legal English throughout
- Output ONLY the numbered paragraphs and prayer, nothing else"""
    return call_model(pipe, prompt, max_new_tokens=900)


# ────────────────────────────────────────────────────────────
# 5. PARSE IPC SECTIONS
# ────────────────────────────────────────────────────────────

SECTION_PATTERN = re.compile(r'([A-Za-z,\.\s]+?\d{4}):\{([\d,\s]+)\}')

def parse_ipc_sections(raw):
    if not raw or not isinstance(raw, str):
        return []
    results = []
    for match in SECTION_PATTERN.finditer(raw.strip().strip('[]')):
        act = match.group(1).strip().rstrip(',').strip()
        sections = [s.strip() for s in match.group(2).split(',') if s.strip()]
        if 'penal code' in act.lower():
            results.extend([f"IPC {s}" for s in sections])
    return results


# ────────────────────────────────────────────────────────────
# 6. MAIN PIPELINE
# ────────────────────────────────────────────────────────────

def run(csv_path, output_path, limit=500):
    df = pd.read_csv(csv_path)

    # Drop rows with empty kannada_text
    df = df[df['kannada_text'].notna() & (df['kannada_text'].str.strip() != '')]
    df = df.head(limit).reset_index(drop=True)

    print(f"Processing {len(df)} rows -> {len(df)*2} total examples (2 doc types per row)")

    pipe = load_model()
    results = []

    for idx, row in df.iterrows():
        fir_id = row.get('fir_id', f'row_{idx}')
        print(f"\nRow {idx+1}/{len(df)} | {fir_id}")

        # Translate
        print("  translating...")
        facts_en = translate(pipe, str(row.get('kannada_text', '')))

        ipc_sections = parse_ipc_sections(str(row.get('acts_and_sections', '')))

        row_data = {
            "fir_id": fir_id,
            "police_station": row.get('police_station', ''),
            "district": row.get('district', ''),
            "subdivision": row.get('subdivision', ''),
            "date": str(row.get('date', '')),
            "crime_no": str(row.get('crime_no', '')),
            "victims_age_sex": str(row.get('victims_age_sex', '')),
            "accused_age_sex": str(row.get('accused_age_sex', '')),
            "ipc_sections": ipc_sections,
            "facts_en": facts_en,
        }

        # Criminal Complaint
        print("  generating criminal complaint...")
        cc_draft = draft_criminal_complaint(pipe, row_data)
        results.append({**row_data, "document_type": "criminal_complaint", "draft": cc_draft})

        # Anticipatory Bail
        print("  generating anticipatory bail...")
        ab_draft = draft_anticipatory_bail(pipe, row_data)
        results.append({**row_data, "document_type": "anticipatory_bail", "draft": ab_draft})

        # Save checkpoint every 10 rows
        if (idx + 1) % 10 == 0:
            pd.DataFrame(results).to_json(output_path, orient='records',
                                          indent=2, force_ascii=False)
            print(f"  ✓ checkpoint saved ({len(results)} examples so far)")

    # Final save
    pd.DataFrame(results).to_json(output_path, orient='records', indent=2, force_ascii=False)
    print(f"\nDone! {len(results)} examples saved to {output_path}")


# ────────────────────────────────────────────────────────────
# RUN (edit paths to match your Drive)
# ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run(
        csv_path="/content/drive/MyDrive/CAPSTONE/CSV_FIR/Fir_dataset_complete.csv",
        output_path="/content/drive/MyDrive/CAPSTONE/DRAFTING/synthetic_500.json",
        limit=500,
    )
