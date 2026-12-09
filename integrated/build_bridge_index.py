"""Build the cross-lingual bridge index that lets a Kannada FIR query English judgments.

The case-retrieval module embeds with BGE (English-only), so its own index cannot be
queried in Kannada. This re-embeds the same case corpus with multilingual-e5-large —
the model the FIR module already uses — producing a second index in a shared
cross-lingual space. The BGE index is left untouched, so the case module's own
benchmark remains valid.

Measured viability: Kannada FIR -> English judgment retrieval scores 5.98x over random
on statutory overlap, against 4.08x for BGE monolingual on the same corpus.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import faiss
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "case_retrieval" / "data"
OUT = ROOT / "integrated" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)

MODEL = "intfloat/multilingual-e5-large"
BATCH = 16

DEVICE = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
print(f"Device: {DEVICE}")

# The case module's train split plus the selected CJPE judgments; build it first with
# build_case_corpus.py. The case module's own train.pkl and BGE index are not touched.
train = pd.read_pickle(OUT / "case_corpus.pkl")
print(f"Case corpus: {len(train)} judgments  {train['source'].value_counts().to_dict()}")

model = SentenceTransformer(MODEL, device=DEVICE)

# Embed the facts segment. mE5 requires the passage:/query: prefix convention, and the
# same convention must be used at query time in the service.
texts = ["passage: " + str(t) for t in train["facts_segment"].fillna("")]
print(f"Embedding with {MODEL} ...")
emb = model.encode(texts, batch_size=BATCH, normalize_embeddings=True,
                   convert_to_numpy=True, show_progress_bar=True).astype(np.float32)

index = faiss.IndexFlatIP(emb.shape[1])
index.add(emb)

np.save(OUT / "case_me5_matrix.npy", emb)
faiss.write_index(index, str(OUT / "case_me5.index"))

# Slim metadata sidecar: everything the service needs to render a result, nothing more.
meta = pd.DataFrame({
    "doc_id": train["doc_id"].values,
    "title": train["title"].values,
    "sections": [sorted(s) for s in train["section_set"]],
    "acts": [sorted(a) for a in train["act_tokens"]],
    "facts": train["facts_segment"].fillna("").values,
})
meta.to_json(OUT / "case_meta.json", orient="records")

(OUT / "bridge_config.json").write_text(json.dumps({
    "model": MODEL, "dim": int(emb.shape[1]), "n_vectors": int(index.ntotal),
    "embedded_column": "facts_segment", "prefix": "passage: ",
}, indent=2))

print(f"\nWrote -> {OUT/'case_me5.index'}  ({index.ntotal} vectors, dim={emb.shape[1]})")
print(f"Wrote -> {OUT/'case_meta.json'}")
print(f"Wrote -> {OUT/'bridge_config.json'}")
