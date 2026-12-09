"""Label-free, independent semantic/statutory candidate union.

Metadata Act/section arrays are not verified citation pairs. Matching therefore
uses paired corpus citations plus explicit text citations, never their Cartesian product.
"""
import re
import numpy as np

ACT_PATTERNS = {
    'IPC': r'(?:I\.?P\.?C\.?|Indian Penal Code)',
    'NI Act': r'(?:N\.?\s*I\.?\s*Act|Negotiable Instruments Act)',
    'CrPC': r'(?:Cr\.?\s*P\.?\s*C\.?|Code of Criminal Procedure)',
    'POCSO Act': r'(?:POCSO(?: Act)?|Protection of Children from Sexual Offences Act)',
    'NDPS Act': r'(?:NDPS(?: Act)?|Narcotic Drugs and Psychotropic Substances Act)',
}


def citation_provisions(text):
    out = set()
    number = r'\d{1,3}(?:\s*\([A-Za-z0-9]+\)|[A-Za-z])?'
    sequence = rf'{number}(?:(?:\s*[,/&]\s*|\s+and\s+){number})*'
    for act, pattern in ACT_PATTERNS.items():
        expressions = [rf'\bsections?\s+({sequence})\s+(?:of\s+)?(?:the\s+)?{pattern}\b',
                       rf'\b{pattern}\s*[,;:]?\s*(?:sections?|s\.)?\s*({sequence})']
        for expression in expressions:
            for match in re.finditer(expression, text, re.I):
                for token in re.findall(number, match.group(1)):
                    token = re.sub(r'\(\d+\)', '', token)
                    token = re.sub(r'[^0-9A-Za-z]', '', token).upper()
                    out.add(f'{act}:{token}')
    return out


def rank_candidates(semantic, provisions, weights, pool=200, alpha=0.5):
    semantic = np.asarray(semantic, dtype=float)
    if semantic.ndim != 1 or len(semantic) != len(provisions):
        raise ValueError('Embedding scores and provisions are not aligned')
    if not np.isfinite(semantic).all() or not 0 <= alpha <= 1 or pool < 1:
        raise ValueError('Invalid retrieval inputs')
    total = sum(weights.values()) or 1.0
    matched = [sorted(set(p) & weights.keys()) for p in provisions]
    statutory = np.array([sum(weights[p] for p in m) / total for m in matched])
    facts = sorted(range(len(semantic)), key=lambda i: (-semantic[i], i))[:pool]
    sections = sorted((i for i in range(len(semantic)) if statutory[i] > 0),
                      key=lambda i: (-statutory[i], -semantic[i], i))[:pool]
    fs, ss = set(facts), set(sections)
    ids = sorted(fs | ss)
    if not ids:
        return []
    def norm(values):
        span = np.ptp(values)
        return np.zeros(len(values)) if span < 1e-12 else (values - values.min()) / span
    scores = alpha * norm(semantic[ids]) + (1-alpha) * norm(statutory[ids])
    rows = [dict(pos=i, semantic=float(semantic[i]), section_score=float(statutory[i]),
                 score=float(score), matched=[p.split(':', 1)[1] for p in matched[i]],
                 matched_provisions=matched[i], candidate_source=(
                     'facts+sections' if i in fs & ss else 'facts' if i in fs else 'sections'))
            for i, score in zip(ids, scores)]
    return sorted(rows, key=lambda r: (-r['score'], -r['semantic'], r['pos']))
