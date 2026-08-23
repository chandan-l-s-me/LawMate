"""
STEP 2: Prepare fine-tuning dataset
=====================================
- Loads synthetic_500.json
- Splits into train/val/test (70/15/15), stratified by document_type
- Formats into Llama 3 instruction-tuning chat format
- Saves as JSON files ready for Unsloth fine-tuning

Run in Colab after Step 1 is complete.
"""

import json
import random
import pandas as pd
from pathlib import Path

# ────────────────────────────────────────────────────────────
# PATHS — edit to match your Drive
# ────────────────────────────────────────────────────────────
INPUT_PATH  = "/content/drive/MyDrive/CAPSTONE/DRAFTING/synthetic_500.json"
OUTPUT_DIR  = "/content/drive/MyDrive/CAPSTONE/DRAFTING/splits/"

TRAIN_RATIO = 0.70
VAL_RATIO   = 0.15
TEST_RATIO  = 0.15

random.seed(42)


# ────────────────────────────────────────────────────────────
# FORMAT: Llama 3 chat instruction format
# ────────────────────────────────────────────────────────────

def format_instruction(row):
    """
    Converts one dataset row into Llama 3 instruction-tuning format.
    Input to the model = IPC sections + translated facts + doc type
    Output = the gold draft
    """
    instruction = (
        f"You are an expert Indian legal drafter. "
        f"Draft a {row['document_type'].replace('_', ' ').title()} "
        f"for a Karnataka court based on the following FIR details."
    )

    input_text = (
        f"Police Station: {row['police_station']}, {row['district']}\n"
        f"Date: {row['date']}\n"
        f"IPC Sections: {', '.join(row['ipc_sections']) if row['ipc_sections'] else 'Not specified'}\n"
        f"Victim details: {row['victims_age_sex']}\n"
        f"Accused details: {row['accused_age_sex']}\n"
        f"Facts: {row['facts_en']}"
    )

    return {
        "instruction": instruction,
        "input": input_text,
        "output": row['draft'],
        "document_type": row['document_type'],
        "fir_id": row['fir_id'],
    }


# ────────────────────────────────────────────────────────────
# STRATIFIED SPLIT by document_type
# ────────────────────────────────────────────────────────────

def stratified_split(records):
    """Split records maintaining equal doc_type proportions across splits."""
    by_type = {}
    for r in records:
        dt = r['document_type']
        by_type.setdefault(dt, []).append(r)

    train, val, test = [], [], []

    for dt, items in by_type.items():
        random.shuffle(items)
        n = len(items)
        n_train = int(n * TRAIN_RATIO)
        n_val   = int(n * VAL_RATIO)

        train += items[:n_train]
        val   += items[n_train:n_train + n_val]
        test  += items[n_train + n_val:]

        print(f"  {dt}: {n} total -> {len(items[:n_train])} train / "
              f"{len(items[n_train:n_train+n_val])} val / "
              f"{len(items[n_train+n_val:])} test")

    random.shuffle(train)
    random.shuffle(val)
    random.shuffle(test)

    return train, val, test


# ────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────

def run():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

    print(f"Loading {INPUT_PATH}...")
    with open(INPUT_PATH, encoding='utf-8') as f:
        raw = json.load(f)

    # Drop any rows with empty drafts
    raw = [r for r in raw if r.get('draft') and r['draft'].strip()]
    print(f"Loaded {len(raw)} valid examples")

    # Format all records
    formatted = [format_instruction(r) for r in raw]

    # Split
    print("\nSplitting...")
    train, val, test = stratified_split(formatted)
    print(f"\nTotal -> Train: {len(train)} | Val: {len(val)} | Test: {len(test)}")

    # Save splits
    for name, data in [("train", train), ("val", val), ("test", test)]:
        path = OUTPUT_DIR + f"{name}.json"
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Saved {path} ({len(data)} examples)")

    print("\nDone! Your splits are ready for fine-tuning.")
    print(f"Train: {len(train)} | Val: {len(val)} | Test: {len(test)}")


if __name__ == "__main__":
    run()
