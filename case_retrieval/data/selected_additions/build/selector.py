"""Greedy, demand-driven selection of CJPE judgments.

Every FIR-charged section s gets a target T_s ~ 6*sqrt(#FIRs charging s), capped; the
current corpus already supplies cur_s of those, so the need is T_s - cur_s. Documents are
picked one at a time by  sum over their primary sections of (remaining need share) x quality,
so a judgment that covers two under-supplied sections beats two that each cover one.
"""
import heapq, json, math, sys
from collections import Counter, defaultdict

import pandas as pd

sys.path.insert(0, "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad")
from common import GENERIC

KARNATAKA_COURTS = {"karnataka_HC", "Bangalore_District_Court"}


def targets(demand: Counter, current: Counter, mult: float = 1.0) -> dict:
    need = {}
    for k, d in demand.items():
        if k in GENERIC or k[0].startswith("OTHER"):
            continue
        t = min(140, max(5, round(6 * math.sqrt(d)))) if d >= 3 else 3
        n = max(0, t - current.get(k, 0))
        if n:
            need[k] = math.ceil(n * mult)
    return need


def quality(r) -> float:
    # Missing-word traces per 1k words. Intact text (the ILPCSR corpus, AILA) scores <= 1.7 at
    # its 95th percentile, so only that band counts as clean; every CJPE document sits above it.
    g = r.gap_per_1k
    q = (1.0 if g <= 1.5 else 0.9 if g <= 3 else 0.8 if g <= 4.5 else 0.7 if g <= 6 else
         0.55 if g <= 8 else 0.4 if g <= 10 else 0.2)
    q *= 0.6 + 0.4 * min(1.0, r.n_fact_cues / 3)
    q *= 1.0 if 4000 <= r.chars <= 50000 else 0.75
    q *= 1.25 if (r.court in KARNATAKA_COURTS or r.n_karnataka >= 3) else 1.0
    q *= 1.0 if r.year >= 1990 else 0.85 if r.year >= 1970 else 0.6
    if r.is_mact:
        q *= 0.6          # accident-compensation claim: rich facts, but a civil proceeding
    if r.is_bail and r.chars < 5000:
        q *= 0.75         # short bail order: little narrative
    return q


def select(df: pd.DataFrame, need: dict, court_cap: float = 0.35):
    rem = dict(need)
    total = {k: v for k, v in need.items()}
    per_court = defaultdict(Counter)            # section -> court -> picks
    docs = {}
    heap = []
    for i, r in enumerate(df.itertuples()):
        cover = [k for k in r.primary if k in rem]
        if not cover:
            continue
        q = quality(r)
        docs[i] = (r, cover, q)
        heapq.heappush(heap, (-q * sum(1.0 for _ in cover), i))

    def score(i):
        r, cover, q = docs[i]
        s = 0.0
        for k in cover:
            if rem.get(k, 0) <= 0:
                continue
            share = rem[k] / total[k]
            cap_ok = r.court in KARNATAKA_COURTS or per_court[k][r.court] < max(2, court_cap * total[k])
            s += share * (1.0 if cap_ok else 0.3)
        return s * q

    picked = []
    while heap:
        neg, i = heapq.heappop(heap)
        s = score(i)
        if s <= 0:
            continue
        if heap and s < -heap[0][0] - 1e-12:        # stale: re-queue with fresh score
            heapq.heappush(heap, (-s, i))
            continue
        r, cover, q = docs[i]
        picked.append((i, s, [k for k in cover if rem.get(k, 0) > 0]))
        for k in cover:
            if rem.get(k, 0) > 0:
                rem[k] -= 1
                per_court[k][r.court] += 1
    return picked, rem
