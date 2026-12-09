"""Deterministic draft body that preserves user-reviewed English facts verbatim.

This is a document-preparation mode, not generated legal reasoning. Missing
grounds and relief remain explicit fields for the advocate.
"""
def build(doc_type, facts):
    if doc_type not in ('criminal_complaint','anticipatory_bail'):
        raise ValueError('Unsupported document type')
    if not isinstance(facts,str) or not facts.strip():
        raise ValueError('Reviewed English facts are required')
    fields = (
        '[ADVOCATE TO COMPLETE: allegations, applicable provisions and relief sought.]'
        if doc_type=='criminal_complaint' else
        '[ADVOCATE TO COMPLETE: apprehension of arrest, grounds for bail, procedural particulars and relief sought.]'
    )
    prefix='1. Facts supplied for this draft:\n\n'
    return dict(text=prefix+facts+'\n\n2. '+fields,
                facts_start=len(prefix),facts_end=len(prefix)+len(facts),
                done_reason='template',token_limit_reached=False,
                repeated_paragraphs_removed=0,mode='facts_only')
