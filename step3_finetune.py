"""
STEP 3: Fine-tune Llama 3 8B with Unsloth + QLoRA
====================================================
Run in Colab (T4 GPU) after Steps 1 and 2 are complete.

Setup cell (run first in Colab):
  !pip install -q unsloth
  !pip install -q --no-deps trl peft accelerate bitsandbytes

Expected training time: ~1-2 hours on Colab T4 for 2 epochs
"""

import json
import torch
from unsloth import FastLanguageModel
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import Dataset

# ────────────────────────────────────────────────────────────
# PATHS — edit to match your Drive
# ────────────────────────────────────────────────────────────
TRAIN_PATH  = "/content/drive/MyDrive/CAPSTONE/DRAFTING/splits/train.json"
VAL_PATH    = "/content/drive/MyDrive/CAPSTONE/DRAFTING/splits/val.json"
OUTPUT_DIR  = "/content/drive/MyDrive/CAPSTONE/DRAFTING/model_output/"

# ────────────────────────────────────────────────────────────
# 1. LOAD BASE MODEL (4-bit quantized for T4)
# ────────────────────────────────────────────────────────────

max_seq_length = 2048

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Meta-llama-3.1-8b-instruct-bnb-4bit",
    max_seq_length=max_seq_length,
    dtype=None,       # auto-detect
    load_in_4bit=True,
)

# ────────────────────────────────────────────────────────────
# 2. ADD LoRA ADAPTERS
# ────────────────────────────────────────────────────────────

model = FastLanguageModel.get_peft_model(
    model,
    r=16,                          # LoRA rank
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    lora_alpha=32,
    lora_dropout=0.05,
    bias="none",
    use_gradient_checkpointing="unsloth",
    random_state=42,
)

# ────────────────────────────────────────────────────────────
# 3. FORMAT DATA INTO LLAMA 3 CHAT TEMPLATE
# ────────────────────────────────────────────────────────────

def format_prompt(example):
    """Convert instruction/input/output into Llama 3 chat format."""
    text = (
        "<|begin_of_text|>"
        "<|start_header_id|>system<|end_header_id|>\n"
        "You are an expert Indian legal drafter specializing in Karnataka court documents.\n"
        "<|eot_id|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        f"{example['instruction']}\n\n{example['input']}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
        f"{example['output']}\n"
        "<|eot_id|>"
    )
    return {"text": text}


# Load data
with open(TRAIN_PATH, encoding='utf-8') as f:
    train_data = json.load(f)
with open(VAL_PATH, encoding='utf-8') as f:
    val_data = json.load(f)

# Filter out empty outputs
train_data = [d for d in train_data if d.get('output', '').strip()]
val_data   = [d for d in val_data   if d.get('output', '').strip()]

# Convert to HuggingFace Dataset
train_dataset = Dataset.from_list(train_data).map(format_prompt)
val_dataset   = Dataset.from_list(val_data).map(format_prompt)

print(f"Train: {len(train_dataset)} | Val: {len(val_dataset)}")

# ────────────────────────────────────────────────────────────
# 4. TRAINING ARGUMENTS
# ────────────────────────────────────────────────────────────

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=2,            # 2 epochs is enough for 500 examples
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4, # effective batch size = 8
    warmup_steps=20,
    learning_rate=2e-4,
    fp16=not torch.cuda.is_bf16_supported(),
    bf16=torch.cuda.is_bf16_supported(),
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=50,
    save_strategy="no",
    save_steps=50,
    load_best_model_at_end=False,
    metric_for_best_model="eval_loss",
    optim="adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    report_to="none",              # set to "wandb" if you use wandb
)

# ────────────────────────────────────────────────────────────
# 5. TRAIN
# ────────────────────────────────────────────────────────────

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    dataset_text_field="text",
    max_seq_length=max_seq_length,
    args=training_args,
)

print("Starting fine-tuning...")
trainer.train()

# ────────────────────────────────────────────────────────────
# 6. SAVE MODEL
# ────────────────────────────────────────────────────────────

model.save_pretrained(OUTPUT_DIR + "final_model")
tokenizer.save_pretrained(OUTPUT_DIR + "final_model")
print(f"Model saved to {OUTPUT_DIR}final_model")
