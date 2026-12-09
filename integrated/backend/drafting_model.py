"""The drafting model: prompts, and the calls that reach it through Ollama.

One module, used by everything that drafts — the backend's `/api/draft` route and the
standalone Streamlit app both import from here. The draft field layout follows the fine-tune, with shared versioned factual
constraints. Translation and generation preserve completion metadata.

Nothing here is a server. Ollama holds the model and listens on its own port; this is
just the client. That is what lets the whole system run as one backend process instead
of two.

Needs:
    ollama create legal-drafter -f Modelfile
    pip install requests
"""
from __future__ import annotations

import os
import re

import requests
from drafting import SYSTEM_PROMPT

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("DRAFTING_MODEL", "legal-drafter")
KEEP_ALIVE = os.environ.get("OLLAMA_KEEP_ALIVE", "60m")

TRANSLATE_MAX_TOKENS = 600

# Capped at 500 to match training. `step1_generate_dataset` generated every gold draft
# with max_new_tokens=500, so 51.7% of the training targets end mid-sentence and never
# show the model how a document finishes. Asked for more than 500 it runs past
# everything it was taught and falls into a repetition loop — reproducibly, at about
# paragraph 7. The real fix is regenerating those drafts and retraining; this cap is
# the mitigation until then.
DRAFT_MAX_TOKENS = 500

# Two different budgets, because the two calls have very different inputs.
#
# Kannada tokenizes badly in Llama-3 — close to one token per character, against
# roughly one per four for English. At the original 2048 window a full FIR narrative
# overflowed, Ollama truncated the prompt from the front, the "translate this"
# instruction disappeared, and the model returned Kannada with no error raised
# anywhere. Both windows are sized against MAX_KANNADA_CHARS below: at 1,200
# characters the worst-case translation prompt is ~1,300 tokens plus 600 generated,
# so 4096 leaves real headroom rather than the margin of an estimate.
NUM_CTX_TRANSLATE = 4096
NUM_CTX_DRAFT = 4096

# A deliberate speed trade. Translation and drafting both scale with input length, and
# on a CPU-only machine the full 2,400-character narrative put a single draft over 15
# minutes. At 1,200 the model writes from a shorter account of the incident — a real
# cost, accepted knowingly — and it matches `pipeline.summarise_facts`, which already
# truncates the facts at 1,200 for retrieval. Raise this on a machine with a GPU or
# Apple Silicon, where the time is not the binding constraint.
MAX_KANNADA_CHARS = 1200

# Greedy decoding on a model with truncated training targets loops readily. A mild
# penalty breaks the loop without disturbing the formulaic phrasing that pleadings are
# supposed to repeat ("That the complainant submits...").
REPEAT_PENALTY = 1.15
REPEAT_LAST_N = 256

# A CPU-only machine takes minutes per draft — measured at 820s for a full 2,400
# character FIR. Long by design: a timeout here throws away work the user has already
# waited for, and the failure reads as a bug rather than a slow machine.
TIMEOUT = 1800

DOC_LABELS = {
    "criminal_complaint": "Criminal Complaint",
    "anticipatory_bail": "Anticipatory Bail Application",
}


class ModelUnavailable(RuntimeError):
    """Ollama is not reachable, or does not have the model."""


# ─────────────────────────────────────────────
# Talking to Ollama
# ─────────────────────────────────────────────
def health() -> dict:
    """Whether the model is actually there — checked before drafting, so the UI can say
    what is wrong instead of failing five minutes into a generation."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
    except Exception as exc:
        return {"status": "ollama unreachable", "error": str(exc),
                "ollama_url": OLLAMA_URL, "model": MODEL}
    return {
        "status": "ready" if any(m.startswith(MODEL) for m in models) else "model missing",
        "ollama_url": OLLAMA_URL,
        "model": MODEL,
        "models_installed": models,
        "doc_types": list(DOC_LABELS),
    }


def _generate_result(prompt: str, max_tokens: int, num_ctx: int = NUM_CTX_DRAFT) -> dict:
    """One call to Ollama.

    `raw: True` is the load-bearing flag. Without it Ollama wraps the prompt in its own
    chat template, the fine-tune stops seeing the exact format it was trained on, and
    the drafts quietly get worse with no error anywhere. The Modelfile's
    `TEMPLATE {{ .Prompt }}` guards the same thing from the other side.
    """
    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "raw": True,
                # Ollama unloads an idle model after 5 minutes by default, and reloading
                # 4.9 GB adds seconds to the next request.
                "keep_alive": KEEP_ALIVE,
                "stream": False,
                "options": {
                    "temperature": 0.0,
                    "num_predict": max_tokens,
                    "num_ctx": num_ctx,
                    "repeat_penalty": REPEAT_PENALTY,
                    "repeat_last_n": REPEAT_LAST_N,
                    "stop": ["<|eot_id|>"],
                },
            },
            timeout=TIMEOUT,
        )
    except requests.exceptions.ConnectionError as exc:
        raise ModelUnavailable(
            f"Cannot reach Ollama at {OLLAMA_URL}. Is it running? Check with `ollama list`."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise ModelUnavailable(
            f"Ollama did not answer within {TIMEOUT}s. On a CPU-only machine a draft can "
            f"take several minutes; on Apple Silicon it should not."
        ) from exc

    if r.status_code == 404:
        raise ModelUnavailable(
            f"Ollama has no model called '{MODEL}'. Create it with:\n"
            f"    ollama create {MODEL} -f Modelfile"
        )
    r.raise_for_status()
    payload = r.json()
    return {
        "text": (payload.get("response") or "").strip(),
        "done_reason": payload.get("done_reason", "unknown"),
        "output_tokens": payload.get("eval_count"),
        "token_limit_reached": payload.get("done_reason") == "length",
    }


def _generate(prompt: str, max_tokens: int, num_ctx: int = NUM_CTX_DRAFT) -> str:
    """Compatibility interface for callers that only need text."""
    return _generate_result(prompt, max_tokens, num_ctx)["text"]


# ─────────────────────────────────────────────
# TRANSLATION — prompt verbatim from step5_app.py
# ─────────────────────────────────────────────
def _trim_kannada(text: str, limit: int = MAX_KANNADA_CHARS) -> tuple[str, bool]:
    """Cut an over-long narrative at the last sentence end before the limit."""
    clean = re.sub(r"[ \t]+", " ", str(text or "")).strip()
    if len(clean) <= limit:
        return clean, False
    head = clean[:limit]
    # Kannada uses the danda and the full stop; fall back to any whitespace.
    cut = max(head.rfind("."), head.rfind("।"), head.rfind("\n"))
    if cut < limit // 2:
        cut = head.rfind(" ")
    return head[:cut + 1].strip(), True


def translate_with_metadata(text: str) -> dict:
    original_chars = len(str(text or ""))
    text, trimmed = _trim_kannada(text)
    prompt = (
        "<|begin_of_text|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        "You are a professional Kannada-to-English translator for Indian legal/police documents.\n"
        "Translate the following Kannada FIR text into clear formal English.\n"
        "Rules:\n"
        "- Preserve all names of people, places, vehicle numbers, addresses exactly\n"
        "- ಫಿರ್ಯಾದಿ / ಪಿರ್ಯಾದಿ / ಫಿರ್ಯಾದಿದಾರರು means 'the complainant' and "
        "ಆರೋಪಿ / ಆರೋಪಿತನಾದ means 'the accused'. These are roles, not personal names — "
        "never transliterate them as a person's name\n"
        "- A name introduced by ಆರೋಪಿತನಾದ belongs to the accused, not the complainant\n"
        "- Do not add or invent any information\n"
        "- Output ONLY the English translation, nothing else\n\n"
        f"Kannada text:\n{text.strip()}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
    )
    result = _generate_result(prompt, TRANSLATE_MAX_TOKENS, num_ctx=NUM_CTX_TRANSLATE)
    result.update(input_truncated=trimmed, original_chars=original_chars, used_chars=len(text))
    return result


def translate_kannada(text: str) -> str:
    return translate_with_metadata(text)["text"]


# ─────────────────────────────────────────────
# DRAFTING — original field layout plus versioned factual constraints
# ─────────────────────────────────────────────
def build_draft_prompt(doc_type: str, ipc_sections: str, facts_en: str,
                       police_station: str, district: str, date_str: str,
                       accused: str, victim: str) -> str:
    instruction = (f"You are an expert Indian legal drafter. "
                   f"Draft a {DOC_LABELS[doc_type]} for a Karnataka court "
                   f"based on the following FIR details.")
    input_text = (
        f"Police Station: {police_station}, {district}\n"
        f"Date: {date_str}\n"
        f"IPC Sections: {ipc_sections}\n"
        f"Victim details: {victim}\n"
        f"Accused details: {accused}\n"
        f"Facts: {facts_en}"
    )
    return (
        "<|begin_of_text|>"
        "<|start_header_id|>system<|end_header_id|>\n"
        f"{SYSTEM_PROMPT}\n"
        "<|eot_id|>"
        "<|start_header_id|>user<|end_header_id|>\n"
        f"{instruction}\n\n{input_text}\n"
        "<|eot_id|>"
        "<|start_header_id|>assistant<|end_header_id|>\n"
    )


_PARA_RE = re.compile(r"^\s*\d+\.\s*", re.MULTILINE)


def _normalise(p: str) -> str:
    return re.sub(r"\s+", " ", _PARA_RE.sub("", p)).strip().lower()


def strip_repetition(text: str) -> tuple[str, int]:
    """Drop numbered paragraphs that repeat one already written, and renumber.

    Reported rather than done silently: a draft that needed trimming is a draft the
    model could not finish, and whoever reviews it should know. Only exact repeats go —
    near-identical formulaic phrasing is normal in pleadings and is left alone.
    """
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    kept, seen, dropped = [], set(), 0
    for p in paras:
        key = _normalise(p)
        if key and key in seen:
            dropped += 1
            continue
        seen.add(key)
        kept.append(p.strip())
    if not dropped:
        return text, 0
    renumbered, n = [], 0
    for p in kept:
        if _PARA_RE.match(p):
            n += 1
            p = _PARA_RE.sub(f"{n}. ", p, count=1)
        renumbered.append(p)
    return "\n\n".join(renumbered), dropped


def generate_draft(**kw) -> tuple[str, int]:
    """Returns the draft and how many repeated paragraphs were removed."""
    result = generate_draft_with_metadata(**kw)
    return result["text"], result["repeated_paragraphs_removed"]


def generate_draft_with_metadata(**kw) -> dict:
    result = _generate_result(build_draft_prompt(**kw), DRAFT_MAX_TOKENS, num_ctx=NUM_CTX_DRAFT)
    result["text"], result["repeated_paragraphs_removed"] = strip_repetition(result["text"])
    return result


# ─────────────────────────────────────────────
# SELF TEST
# ─────────────────────────────────────────────
KANNADA_SAMPLE = (
    "ದಿನಾಂಕ 02/01/2021 ರಂದು ರಾತ್ರಿ 9-30 ಗಂಟೆ ಸಮಯದಲ್ಲಿ ನನ್ನ ಮನೆಯ ಮುಂದೆ ನಿಲ್ಲಿಸಿದ್ದ "
    "ಮೋಟಾರ್ ಸೈಕಲ್ ನಂಬರ್ KA-01-AB-1234 ಕಳವು ಆಗಿದೆ. ಬೆಳಿಗ್ಗೆ 6-00 ಗಂಟೆಗೆ ನೋಡಿದಾಗ "
    "ಮೋಟಾರ್ ಸೈಕಲ್ ಇರಲಿಲ್ಲ."
)


def selftest() -> int:
    import time
    info = health()
    print(f"Ollama : {info['ollama_url']}")
    print(f"Model  : {info['model']}")
    print(f"Status : {info['status']}\n")
    if info["status"] != "ready":
        print(f"Create the model with:  ollama create {MODEL} -f Modelfile")
        return 1

    print("[1/2] translating Kannada -> English ...")
    t0 = time.time()
    facts_en = translate_kannada(KANNADA_SAMPLE)
    print(f"      ({time.time() - t0:.0f}s)\n{facts_en or '(EMPTY)'}\n")

    print("[2/2] drafting a criminal complaint ...")
    t0 = time.time()
    text, repeats = generate_draft(
        doc_type="criminal_complaint",
        ipc_sections="IPC 379",
        facts_en=facts_en,
        police_station="Adugodi PS",
        district="Bengaluru City",
        date_str="02/01/2021",
        accused="Male, 25 years",
        victim="Male, 40 years",
    )
    print(f"      ({time.time() - t0:.0f}s)\n{text or '(EMPTY)'}")

    ok = bool(facts_en.strip()) and bool(text.strip())
    print("\n" + "─" * 60)
    print("SELFTEST", "PASSED" if ok else "FAILED")
    if repeats:
        print(f"NOTE: removed {repeats} repeated paragraph(s) — the model looped.")
    elif ok:
        print("No repetition: the draft ended on its own.")
    if ok and "that the complainant" not in text.lower():
        print("WARNING: this does not read like the fine-tune's output. Check the "
              "Modelfile has:  TEMPLATE \"\"\"{{ .Prompt }}\"\"\"")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(selftest())