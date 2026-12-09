"""Deterministic FIR/duplicate-facts grouped splits for drafting datasets."""
import hashlib
import json
import random
import re
from collections import Counter


def normalized_facts(record):
    facts = str(record.get('facts_en') or '')
    if not facts:
        supplied = str(record.get('input') or '')
        facts = supplied.partition('\nFacts: ')[2] if '\nFacts: ' in supplied else supplied
    return re.sub(r'\s+', ' ', facts).strip().casefold()


def grouped_split(records, ratios=(.70, .15, .15), seed=42):
    """Keep all records of an FIR and exact normalized fact duplicates together.

    Document-type balance is approximate: incident isolation takes precedence.
    FIR identifiers must be district-qualified upstream when identifiers repeat.
    """
    if len(ratios) != 3 or any(r <= 0 for r in ratios) or abs(sum(ratios)-1) > 1e-9:
        raise ValueError('Three positive ratios summing to one are required')
    records = list(records)
    parents = list(range(len(records)))
    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    seen = {}
    for i, row in enumerate(records):
        fir = str(row.get('fir_id') or '').strip()
        if not fir:
            raise ValueError('Every drafting record needs an original fir_id')
        facts = normalized_facts(row)
        keys = [('fir', fir)]
        if facts:
            keys.append(('facts', facts))
        for key in keys:
            if key in seen:
                parents[root(i)] = root(seen[key])
            else:
                seen[key] = i
    groups = {}
    for i, row in enumerate(records):
        groups.setdefault(root(i), []).append(row)
    if len(groups) < 3:
        raise ValueError('At least three independent groups are needed')
    # Canonicalize before shuffling so input ordering does not change assignment.
    def identity(group):
        return sorted((str(r['fir_id']), str(r.get('document_type','')), normalized_facts(r)) for r in group)
    groups = sorted(groups.values(), key=identity)
    random.Random(seed).shuffle(groups)
    groups.sort(key=len, reverse=True)
    total = Counter(str(r.get('document_type', 'unknown')) for r in records)
    counts = [Counter() for _ in ratios]
    splits = [[] for _ in ratios]
    for group in groups:
        additions = Counter(str(r.get('document_type', 'unknown')) for r in group)
        costs = []
        for split, ratio in enumerate(ratios):
            # Change in squared deviation from desired per-type counts.
            cost = sum(((counts[split][t]+n-ratio*total[t])**2 -
                        (counts[split][t]-ratio*total[t])**2) / max(1, ratio*total[t])
                       for t,n in additions.items())
            costs.append(cost)
        chosen = min(range(3), key=lambda i:(costs[i],i))
        splits[chosen].extend(group)
        counts[chosen].update(additions)
    if any(not s for s in splits):
        raise ValueError('Grouping produced an empty split; more independent groups are required')
    validate_splits(splits)
    return tuple(splits)


def validate_splits(splits):
    seen_firs, seen_facts = {}, {}
    for split, records in enumerate(splits):
        for row in records:
            fir = str(row.get('fir_id') or '').strip()
            if not fir:
                raise ValueError('Missing original fir_id')
            facts = normalized_facts(row)
            for value, seen in [(fir,seen_firs),(facts,seen_facts)]:
                if value:
                    if value in seen and seen[value] != split:
                        raise ValueError('FIR or duplicate facts cross a split boundary')
                    seen[value] = split


def write_splits(records, output, seed=42):
    from pathlib import Path
    parts = grouped_split(records, seed=seed)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    manifest = dict(seed=seed,policy='FIR and normalized duplicate-facts connected groups',
                    independent_blind_test=False, splits={})
    for name, rows in zip(('train','val','test'), parts):
        data = json.dumps(rows,ensure_ascii=False,indent=2).encode()
        (output/(name+'.json')).write_bytes(data)
        manifest['splits'][name] = dict(records=len(rows),firs=len({r['fir_id'] for r in rows}),
                                       sha256=hashlib.sha256(data).hexdigest())
    (output/'split_manifest.json').write_text(json.dumps(manifest,indent=2))
    return manifest
