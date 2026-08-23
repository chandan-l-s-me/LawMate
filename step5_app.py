"""
STEP 5: Streamlit App — Legal Drafting Module
===============================================
Run locally or in Colab after fine-tuning is complete.

Install:
  pip install streamlit unsloth python-docx

Run:
  streamlit run step5_app.py

Or in Colab:
  !pip install streamlit python-docx unsloth pyngrok
  from pyngrok import ngrok
  !streamlit run step5_app.py &
  ngrok.set_auth_token("your_ngrok_token")
  public_url = ngrok.connect(8501)
  print(public_url)
"""

import re
import gc
import torch
import streamlit as st
from docx import Document
from io import BytesIO

# ────────────────────────────────────────────────────────────
# CONFIG
# ────────────────────────────────────────────────────────────
MODEL_PATH = "/content/drive/MyDrive/CAPSTONE/DRAFTING/model_output/final_model"
# Change to "meta-llama/Llama-3.2-3B-Instruct" if you want to run without fine-tuned model

st.set_page_config(
    page_title="Legal Drafting Module",
    page_icon="⚖️",
    layout="wide"
)

# ────────────────────────────────────────────────────────────
# LOAD MODEL (cached so it only loads once)
# ────────────────────────────────────────────────────────────

@st.cache_resource
def load_model():
    from unsloth import FastLanguageModel
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=MODEL_PATH,
        max_seq_length=2048,
        dtype=None,
        load_in_4bit=True,
    )
    FastLanguageModel.for_inference(model)
    return model, tokenizer


# ────────────────────────────────────────────────────────────
# TRANSLATION
# ────────────────────────────────────────────────────────────

def translate_kannada(model, tokenizer, kannada_text):
    prompt = (
        "<|begin_of_text|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        "Translate the following Kannada FIR text into formal English. "
        "Preserve all names, places, vehicle numbers exactly. Output ONLY the translation.\n\n"
        f"{kannada_text}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
    )
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=600, do_sample=False,
                             pad_token_id=tokenizer.eos_token_id)
    decoded = tokenizer.decode(out[0], skip_special_tokens=True)
    if "<|start_header_id|>assistant<|end_header_id|>" in decoded:
        decoded = decoded.split("<|start_header_id|>assistant<|end_header_id|>")[-1].strip()
    torch.cuda.empty_cache()
    gc.collect()
    return decoded


# ────────────────────────────────────────────────────────────
# DRAFT GENERATION
# ────────────────────────────────────────────────────────────

def generate_draft(model, tokenizer, doc_type, ipc_sections, facts_en,
                   police_station, district, date, accused, victim):
    doc_label = "Criminal Complaint" if doc_type == "criminal_complaint" else "Anticipatory Bail Application"

    instruction = f"You are an expert Indian legal drafter. Draft a {doc_label} for a Karnataka court based on the following FIR details."
    input_text = (
        f"Police Station: {police_station}, {district}\n"
        f"Date: {date}\n"
        f"IPC Sections: {ipc_sections}\n"
        f"Victim details: {victim}\n"
        f"Accused details: {accused}\n"
        f"Facts: {facts_en}"
    )

    prompt = (
        "<|begin_of_text|>"
        "<|start_header_id|>system<|end_header_id|>\n"
        "You are an expert Indian legal drafter specializing in Karnataka court documents.\n"
        "<|eot_id|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        f"{instruction}\n\n{input_text}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
    )

    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=900, do_sample=False,
                             pad_token_id=tokenizer.eos_token_id)
    decoded = tokenizer.decode(out[0], skip_special_tokens=True)
    if "<|start_header_id|>assistant<|end_header_id|>" in decoded:
        decoded = decoded.split("<|start_header_id|>assistant<|end_header_id|>")[-1].strip()
    torch.cuda.empty_cache()
    gc.collect()
    return decoded


# ────────────────────────────────────────────────────────────
# EXPORT TO WORD DOC
# ────────────────────────────────────────────────────────────

def export_to_docx(draft_text, doc_type, police_station, district, date, ipc_sections):
    doc = Document()
    doc.add_heading("IN THE COURT OF THE HON'BLE JUDICIAL MAGISTRATE", level=1)
    doc.add_paragraph(f"AT {district.upper()}")
    doc.add_paragraph("")

    if doc_type == "criminal_complaint":
        doc.add_heading("CRIMINAL COMPLAINT", level=2)
    else:
        doc.add_heading("ANTICIPATORY BAIL APPLICATION UNDER SECTION 438 CR.P.C.", level=2)

    doc.add_paragraph(f"Police Station: {police_station}  |  Date: {date}")
    doc.add_paragraph(f"IPC Sections: {ipc_sections}")
    doc.add_paragraph("")
    doc.add_paragraph(draft_text)

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf


# ────────────────────────────────────────────────────────────
# STREAMLIT UI
# ────────────────────────────────────────────────────────────

def main():
    st.title("⚖️ Legal Drafting Module")
    st.markdown("Generate court-ready drafts from Kannada FIR text and IPC sections.")
    st.divider()

    # Load model
    with st.spinner("Loading model (first time takes ~1 min)..."):
        model, tokenizer = load_model()

    # ── INPUT FORM ──
    col1, col2 = st.columns(2)

    with col1:
        doc_type = st.selectbox(
            "Document Type",
            options=["criminal_complaint", "anticipatory_bail"],
            format_func=lambda x: "Criminal Complaint" if x == "criminal_complaint"
                                  else "Anticipatory Bail Application"
        )
        ipc_sections = st.text_input(
            "IPC Sections",
            placeholder="e.g. IPC 379, IPC 506"
        )
        police_station = st.text_input("Police Station", placeholder="e.g. Adugodi PS")
        district = st.text_input("District", placeholder="e.g. Bengaluru City")

    with col2:
        date = st.text_input("Date of Incident", placeholder="e.g. 02/01/2021")
        accused = st.text_input("Accused Details", placeholder="e.g. Male, 25 years")
        victim = st.text_input("Victim Details", placeholder="e.g. Female, 30 years")

    st.markdown("#### FIR Facts in Kannada")
    kannada_text = st.text_area(
        label="Paste Kannada FIR text here",
        height=200,
        placeholder="ದಿನ ಬೆಳಿಗ್ಗೆ, 08-30 ಗಂಟೆ ಸಮಯದಲ್ಲಿ..."
    )

    # ── GENERATE BUTTON ──
    if st.button("Generate Draft", type="primary", use_container_width=True):
        if not kannada_text.strip():
            st.error("Please enter Kannada FIR text.")
            return
        if not ipc_sections.strip():
            st.error("Please enter IPC sections.")
            return

        # Step 1: Translate
        with st.spinner("Step 1/2: Translating Kannada → English..."):
            facts_en = translate_kannada(model, tokenizer, kannada_text)
        st.success("Translation complete")
        with st.expander("View translated facts"):
            st.write(facts_en)

        # Step 2: Generate draft
        with st.spinner("Step 2/2: Generating legal draft..."):
            draft = generate_draft(
                model, tokenizer, doc_type, ipc_sections,
                facts_en, police_station, district, date, accused, victim
            )

        # ── OUTPUT ──
        st.divider()
        st.markdown("### Generated Draft")
        st.text_area("Draft", value=draft, height=500, label_visibility="collapsed")

        # ── DOWNLOAD ──
        docx_file = export_to_docx(draft, doc_type, police_station, district, date, ipc_sections)
        st.download_button(
            label="⬇️ Download as Word Document (.docx)",
            data=docx_file,
            file_name=f"{doc_type}_{date.replace('/', '-')}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True
        )


if __name__ == "__main__":
    main()
