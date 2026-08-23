"""
STEP 4: Evaluate fine-tuned model on test set
===============================================
Setup cell:
  !pip install -q rouge-score bert-score unsloth
"""

import json
import re
import torch
from unsloth import FastLanguageModel
from rouge_score import rouge_scorer
from bert_score import score as bert_score

# ────────────────────────────────────────────────────────────
# PATHS
# ────────────────────────────────────────────────────────────
TEST_PATH   = "/content/drive/MyDrive/CAPSTONE/DRAFTING/splits/test.json"
MODEL_PATH  = "/content/drive/MyDrive/CAPSTONE/DRAFTING/model_output/final_model"
RESULTS_PATH = "/content/drive/MyDrive/CAPSTONE/DRAFTING/eval_results.json"

# ────────────────────────────────────────────────────────────
# 1. LOAD FINE-TUNED MODEL
# ────────────────────────────────────────────────────────────

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=MODEL_PATH,
    max_seq_length=2048,
    dtype=None,
    load_in_4bit=True,
)
FastLanguageModel.for_inference(model)

# ────────────────────────────────────────────────────────────
# 2. GENERATE DRAFT FROM TEST INPUT
# ────────────────────────────────────────────────────────────

def generate_draft(example):
    prompt = (
        "<|begin_of_text|>"
        "<|start_header_id|>system<|end_header_id|>\n"
        "You are an expert Indian legal drafter specializing in Karnataka court documents.\n"
        "<|eot_id|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        f"{example['instruction']}\n\n{example['input']}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
    )
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=900,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
    # Extract only the assistant's response
    if "<|start_header_id|>assistant<|end_header_id|>" in decoded:
        decoded = decoded.split("<|start_header_id|>assistant<|end_header_id|>")[-1].strip()
    return decoded


# ────────────────────────────────────────────────────────────
# 3. RULE-BASED CHECKS
# ────────────────────────────────────────────────────────────

def check_ipc_sections(generated, expected_sections):
    """Check if all expected IPC sections appear in the generated draft."""
    if not expected_sections:
        return True
    found = sum(1 for s in expected_sections if s.replace("IPC ", "") in generated)
    return found / len(expected_sections)


def check_structure(generated, doc_type):
    """Check if key structural elements are present."""
    if doc_type == "criminal_complaint":
        checks = ["That the complainant", "jurisdiction", "court-fee", "prays"]
    else:
        checks = ["prosecution story", "innocent", "criminal record",
                  "undertakes", "Prayer"]
    found = sum(1 for c in checks if c.lower() in generated.lower())
    return found / len(checks)


# ────────────────────────────────────────────────────────────
# 4. RUN EVALUATION
# ────────────────────────────────────────────────────────────

def run():
    with open(TEST_PATH, encoding='utf-8') as f:
        test_data = json.load(f)
    test_data = [d for d in test_data if d.get('output', '').strip()]
    print(f"Evaluating on {len(test_data)} test examples...")

    scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)

    results = []
    all_preds, all_refs = [], []

    for i, example in enumerate(test_data):
        print(f"  {i+1}/{len(test_data)} | {example.get('fir_id', '')} | {example['document_type']}")

        generated = generate_draft(example)
        reference = example['output']

        # ROUGE
        rouge = scorer.score(reference, generated)

        # Rule-based
        ipc_score  = check_ipc_sections(generated, example.get('ipc_sections', []))
        struct_score = check_structure(generated, example['document_type'])

        results.append({
            "fir_id": example.get('fir_id'),
            "document_type": example['document_type'],
            "generated": generated,
            "reference": reference,
            "rouge1": rouge['rouge1'].fmeasure,
            "rouge2": rouge['rouge2'].fmeasure,
            "rougeL": rouge['rougeL'].fmeasure,
            "ipc_section_accuracy": ipc_score,
            "structure_score": struct_score,
        })

        all_preds.append(generated)
        all_refs.append(reference)

    # BERTScore (runs on all at once)
    print("Computing BERTScore (this takes a minute)...")
    P, R, F1 = bert_score(all_preds, all_refs, lang="en", verbose=False)
    for i, r in enumerate(results):
        r['bertscore_f1'] = F1[i].item()

    # Print summary
    n = len(results)
    print("\n===== EVALUATION RESULTS =====")
    print(f"Examples evaluated: {n}")
    print(f"ROUGE-1:  {sum(r['rouge1'] for r in results)/n:.4f}")
    print(f"ROUGE-2:  {sum(r['rouge2'] for r in results)/n:.4f}")
    print(f"ROUGE-L:  {sum(r['rougeL'] for r in results)/n:.4f}")
    print(f"BERTScore F1: {sum(r['bertscore_f1'] for r in results)/n:.4f}")
    print(f"IPC Section Accuracy: {sum(r['ipc_section_accuracy'] for r in results)/n:.4f}")
    print(f"Structure Score: {sum(r['structure_score'] for r in results)/n:.4f}")

    with open(RESULTS_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDetailed results saved to {RESULTS_PATH}")


if __name__ == "__main__":
    run()
