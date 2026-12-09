import { Fragment, useEffect, useState } from "react";
import "./DraftStage.css";
import Icon from "./Icon";
import { ipcTitle } from "./ipc";

/**
 * Draft tab — a court document from everything the pipeline found.
 *
 * Kept as its own component because the drafting model lives behind a separate
 * service that may be on another machine: it fails independently of retrieval, it is
 * far slower, and it needs its own readiness state.
 *
 * Three things a finished draft would otherwise hide stay visible: whether its
 * sections were stated or inferred, the English the draft was written from (a bad
 * translation produces a fluent and entirely wrong document), and whether the model
 * looped and had to be trimmed.
 */

const DOC_TYPES = [
  { id: "criminal_complaint", label: "Criminal complaint" },
  { id: "anticipatory_bail", label: "Anticipatory bail" },
];

// A private complaint goes to the Magistrate; anticipatory bail (CrPC s.438) lies
// before the Court of Session or the High Court.
const DEFAULT_COURT = {
  criminal_complaint: "Judicial Magistrate First Class",
  anticipatory_bail: "Principal District and Sessions Judge",
};

function Field({ id, label, hint, value, onChange, mono, missing, placeholder }) {
  return (
    <div className="fld">
      <label htmlFor={id}>
        {label}
        {hint && <span> · {hint}</span>}
      </label>
      <input id={id} className={`inp ${mono ? "mono" : ""} ${missing ? "missing" : ""}`}
        value={value} placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />
    </div>
  );
}

/* ── The court document, as the Word file lays it out ──────────────────────
   The backend describes the document once, as layout blocks (docx_export.layout), and
   renders the Word file from them; this draws the same blocks on screen. Sizes and
   spacing arrive in points; 12 pt maps to the page's base font size. */
const pt = (n) => `${n / 12}em`;

// "[ACCUSED NAME]", "[ADVOCATE TO COMPLETE: …]": blanks the advocate still has to fill.
function Marked({ text }) {
  return text.split(/(\[[^\]]+\])/).map((part, i) =>
    /^\[[^\]]+\]$/.test(part) ? <mark key={i} className="ph">{part}</mark> : part);
}

function Lines({ text, mark = true }) {
  return text.split("\n").map((line, i) => (
    <Fragment key={i}>{i > 0 && <br />}{mark ? <Marked text={line} /> : line}</Fragment>
  ));
}

function CourtPage({ blocks }) {
  return (
    <div className="court">
      {blocks.map((b, i) => {
        switch (b.type) {
          case "heading":
            return <p key={i} className="cd-h" style={{ fontSize: pt(b.size), marginBottom: pt(b.after) }}><Marked text={b.text} /></p>;
          case "spacer":
            return <div key={i} aria-hidden="true" style={{ height: pt(14 + b.after) }} />;
          case "para":
            return <p key={i} className={`cd-p ${b.bold ? "b" : ""}`} style={{ marginBottom: pt(b.after) }}><Marked text={b.text} /></p>;
          case "body":
            return <p key={i} className="cd-body"><Marked text={b.text} /></p>;
          case "parties":
            return (
              <table key={i} className="cd-parties">
                <colgroup><col style={{ width: "75%" }} /><col style={{ width: "25%" }} /></colgroup>
                <tbody>
                  {b.rows.map((r, j) => (
                    <tr key={j}><td><Lines text={r.left} /></td><td>{r.right}</td></tr>
                  ))}
                </tbody>
              </table>
            );
          case "signature":
            return (
              <div key={i} className="cd-sign">
                <div><Lines text={b.left} /></div>
                <div><Lines text={b.right} /></div>
              </div>
            );
          case "page_break":
            return <div key={i} className="cd-break" role="separator"><span>Next page</span></div>;
          case "note":
            // Judgment ids are bracketed too ("[train_1983]"); they are not blanks.
            return <p key={i} className="cd-note"><Lines text={b.text} mark={false} /></p>;
          default:
            return null;
        }
      })}
    </div>
  );
}

// The same document as plain text, for Copy and .txt.
function pageText(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.type === "spacer") continue;
    if (b.type === "parties") {
      for (const r of b.rows) out.push(`${r.left}  (${r.right.replace(/^\.+/, "")})`);
    } else if (b.type === "signature") {
      out.push(`${b.left}\n\n${b.right}`);
    } else if (b.type === "page_break") {
      out.push("\n");
    } else {
      out.push(b.text);
    }
  }
  return out.join("\n\n");
}

export default function DraftStage({ api, svc, text, acts, doc, sample, sectionSource,
                                     firK, caseK, alpha }) {
  const [docType, setDocType] = useState("criminal_complaint");
  const [draftMode, setDraftMode] = useState("facts_only");
  const [reviewedFacts, setReviewedFacts] = useState("");
  const [floor, setFloor] = useState(0.4);

  const [station, setStation] = useState("");
  const [district, setDistrict] = useState("");
  const [date, setDate] = useState("");
  const [accused, setAccused] = useState("[]");
  const [victim, setVictim] = useState("[]");

  // Printed on the Word document only — the model never sees these.
  const [courtName, setCourtName] = useState(DEFAULT_COURT.criminal_complaint);
  // Switching document type moves the court with it, unless the user typed their own.
  const chooseType = (id) => {
    setDocType(id);
    setCourtName((c) => (Object.values(DEFAULT_COURT).includes(c) ? DEFAULT_COURT[id] : c));
  };
  const [partyName, setPartyName] = useState("");
  const [accusedName, setAccusedName] = useState("");
  const [crimeNo, setCrimeNo] = useState("");
  const [withAuthorities, setWithAuthorities] = useState(true);

  const [busy, setBusy] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [translating, setTranslating] = useState(false);
  const [tElapsed, setTElapsed] = useState(0);
  const [translated, setTranslated] = useState(null);   // { warnings, seconds }
  const [out, setOut] = useState(null);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(false);
  const [page, setPage] = useState(null);             // layout blocks for the preview
  const [pageFailed, setPageFailed] = useState(false);

  // Prefill from whatever the FIR came with, so the common case needs no typing. Left
  // unfilled, these reach the model empty and it writes "[Police Station]" into the
  // finished document.
  useEffect(() => {
    if (doc) {
      const shape = (rows) => JSON.stringify(
        (rows || []).map((r) => ({ age: String(r.age || ""), sex: String(r.sex || "") })));
      setStation(doc.police_station || "");
      setDistrict(doc.district || "");
      // The offence date, not the registration date — an FIR filed on the 15th for
      // an accident on the 14th must not produce a draft pleading the 15th.
      setDate(doc.occurrence_date || doc.fir_date || "");
      setAccused(shape(doc.accused));
      setVictim(shape(doc.victims));
      setCrimeNo(doc.crime_no || "");
    } else if (sample) {
      setStation(sample.police_station || "");
      setDistrict(sample.district || "");
      setDate(sample.date || "");
      setAccused(sample.accused_age_sex || "[]");
      setVictim(sample.victims_age_sex || "[]");
      setCrimeNo(sample.crime_no || "");
    }
  }, [doc, sample]);

  useEffect(() => {
    setReviewedFacts("");
    setTranslated(null);
    setOut(null);
  }, [text]);

  useEffect(() => {
    if (!translating) return;
    const t0 = Date.now();
    const id = setInterval(() => setTElapsed(Math.round((Date.now() - t0) / 1000)), 1000);
    return () => clearInterval(id);
  }, [translating]);

  // Kannada -> English by the local model, into the review box. The result is a
  // starting point: the facts-preserving mode copies whatever English is there.
  const translate = async () => {
    setTranslating(true); setError(null); setTElapsed(0);
    const t0 = Date.now();
    try {
      const res = await fetch(`${api}/api/translate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.detail || `Translation failed (${res.status})`);
      setReviewedFacts(body.facts_en);
      setTranslated({ warnings: body.warnings || [], seconds: Math.round((Date.now() - t0) / 1000) });
    } catch (e) {
      setError(e.message);
    } finally {
      setTranslating(false);
    }
  };

  useEffect(() => {
    if (!busy) return;
    const t0 = Date.now();
    const id = setInterval(() => setElapsed(Math.round((Date.now() - t0) / 1000)), 1000);
    return () => clearInterval(id);
  }, [busy]);

  const ready = svc?.status === "ready";
  const typeLabel = DOC_TYPES.find((t) => t.id === docType).label.toLowerCase();

  // Blocked rather than explained: given a blank, the model writes the gap into the
  // document as a literal placeholder.
  const missing = [
    !station.trim() && "police station",
    !district.trim() && "district",
    !date.trim() && "date of offence",
  ].filter(Boolean);

  const generate = async () => {
    setBusy(true); setError(null); setOut(null); setElapsed(0);
    // Drop the previous document so it never shows around the new draft.
    setPage(null); setPageFailed(false);
    try {
      const res = await fetch(`${api}/api/draft`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text, acts_and_sections: acts ?? null, doc_type: docType,
          draft_mode: draftMode, facts_en: reviewedFacts.trim() || null,
          fir_k: Number(firK), case_k: Number(caseK), alpha: Number(alpha),
          section_floor: Number(floor),
          authorities: withAuthorities,
          overrides: {
            police_station: station, district, date,
            accused_age_sex: accused, victims_age_sex: victim,
          },
        }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.detail || `Drafting failed (${res.status})`);
      setOut(body);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const ctx = out?.context;

  // What the preview and the Word file are both built from. The document type is the
  // one the draft was written for; a court left at a default follows that type.
  const docPayload = out ? {
    doc_type: out.doc_type,
    draft: out.draft,
    authorities: out.authorities || "",
    police_station: station,
    district,
    date,
    ipc_sections: (ctx.ipc_sections || []).join(", "),
    court_name: Object.values(DEFAULT_COURT).includes(courtName.trim()) ? "" : courtName,
    complainant_name: partyName,
    accused_name: accusedName,
    crime_no: crimeNo,
  } : null;
  const payloadKey = docPayload ? JSON.stringify(docPayload) : "";

  useEffect(() => {
    if (!payloadKey) return undefined;
    const ctl = new AbortController();
    // Short debounce: the court and party fields refresh the page as they are typed.
    const id = setTimeout(async () => {
      try {
        const res = await fetch(`${api}/api/draft/preview`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: payloadKey,
          signal: ctl.signal,
        });
        if (!res.ok) throw new Error(String(res.status));
        setPage(await res.json());
        setPageFailed(false);
      } catch (e) {
        if (e.name !== "AbortError") setPageFailed(true);
      }
    }, 200);
    return () => { clearTimeout(id); ctl.abort(); };
  }, [api, payloadKey]);

  const full = page?.blocks
    ? pageText(page.blocks)
    : out ? [out.draft, out.authorities].filter(Boolean).join("\n\n\n") : "";

  const save = (blob, name) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  const downloadDocx = async () => {
    setExporting(true);
    setError(null);
    try {
      const res = await fetch(`${api}/api/draft/docx`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: payloadKey,
      });
      if (!res.ok) throw new Error(`Word export failed (${res.status})`);
      const disp = res.headers.get("Content-Disposition") || "";
      const marker = 'filename="';
      save(await res.blob(), disp.includes(marker) ? disp.split(marker)[1].split('"')[0] : "draft.docx");
    } catch (e) {
      setError(e.message);
    } finally {
      setExporting(false);
    }
  };

  const copy = async () => {
    await navigator.clipboard?.writeText(full);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  };

  return (
    <div className="draft">
      {svc && !ready && draftMode === "model" && (
        <div className="banner bad">
          <Icon name="alert" />
          <span>
            {svc.status === "model missing" ? (
              <>Ollama is running but the <code>legal-drafter</code> model isn&apos;t installed.
                Run <code>ollama create legal-drafter -f Modelfile</code>.</>
            ) : (
              <>The drafting service is offline. Start Ollama with the <code>legal-drafter</code>{" "}
                model, then reload this page.</>
            )}
          </span>
        </div>
      )}
      {error && <div className="banner bad"><Icon name="alert" /><span>{error}</span></div>}

      <div className="draft-grid">
        <form className="pane-card dform" onSubmit={(e) => { e.preventDefault(); generate(); }}>
          <div className="seg" role="radiogroup" aria-label="Document type">
            {DOC_TYPES.map((t) => (
              <button key={t.id} type="button" role="radio" aria-checked={docType === t.id}
                className={docType === t.id ? "on" : ""} onClick={() => chooseType(t.id)}>
                {t.label}
              </button>
            ))}
          </div>

          <fieldset>
            <legend>Drafting approach</legend>
            <label htmlFor="d-mode">Method</label>
            <select id="d-mode" className="inp" value={draftMode}
              onChange={(e) => setDraftMode(e.target.value)}>
              <option value="facts_only">Preserve reviewed facts</option>
              <option value="model">Model-written draft (experimental)</option>
            </select>
            <p className="hint">
              {draftMode === "facts_only"
                ? "Copies your reviewed account exactly and leaves legal grounds and relief for the advocate."
                : "The model can add unsupported details. Check every factual assertion against the FIR."}
            </p>
            <div className="facts-head">
              <label htmlFor="d-facts">Reviewed English facts {draftMode === "facts_only" ? "(required)" : "(optional)"}</label>
              <button type="button" className="btn ghost sm" onClick={translate}
                disabled={!ready || translating || busy || (text || "").trim().length < 20}
                title={ready ? "Translate the Kannada narrative with the local model" : "Start Ollama with the legal-drafter model"}>
                {translating
                  ? <><i className="spin" /> Translating… {tElapsed}s</>
                  : <><Icon name="text" size={14} /> {reviewedFacts.trim() ? "Translate again" : "Translate narrative"}</>}
              </button>
            </div>
            <textarea id="d-facts" className="inp" rows={9} value={reviewedFacts}
              onChange={(e) => setReviewedFacts(e.target.value)}
              placeholder="Translate the Kannada narrative, or enter the complete English account checked against the FIR." />
            {translated && (
              <p className="hint tnote">
                Machine translation ({translated.seconds}s). Check it against the FIR and correct names,
                amounts and events before drafting.
              </p>
            )}
            {(translated?.warnings || []).map((w) => (
              <p key={w} className="hint twarn"><Icon name="alert" size={12} /> {w}</p>
            ))}
            {!ready && svc && (
              <p className="hint">Translation needs the local model (Ollama with <code>legal-drafter</code>).</p>
            )}
          </fieldset>

          <fieldset>
            <legend>Case details</legend>
            <Field id="d-station" label="Police station" value={station} onChange={setStation}
              missing={!station.trim()} />
            <div className="two">
              <Field id="d-district" label="District" value={district} onChange={setDistrict}
                missing={!district.trim()} />
              <Field id="d-date" label="Date of offence" value={date} onChange={setDate}
                placeholder="dd/mm/yyyy" missing={!date.trim()} />
            </div>
          </fieldset>

          <fieldset>
            <legend>Word document <span>· optional</span></legend>
            <Field id="d-court" label="Court" value={courtName} onChange={setCourtName} />
            <div className="two">
              <Field id="d-party"
                label={docType === "criminal_complaint" ? "Complainant" : "Applicant"}
                value={partyName} onChange={setPartyName} placeholder="Name" />
              {docType === "criminal_complaint" ? (
                <Field id="d-accname" label="Accused" value={accusedName}
                  onChange={setAccusedName} placeholder="Name" />
              ) : (
                <Field id="d-crime" label="Crime no." value={crimeNo} onChange={setCrimeNo} mono />
              )}
            </div>
          </fieldset>

          <label className="check">
            <input type="checkbox" checked={withAuthorities}
              onChange={(e) => setWithAuthorities(e.target.checked)} />
            <span>Attach the retrieved judgments as authorities</span>
          </label>

          <details className="adv">
            <summary><Icon name="chevron" size={13} /> Advanced</summary>
            <div className="adv-body">
              <Field id="d-accused" label="Accused" hint="age & sex" mono value={accused} onChange={setAccused} />
              <Field id="d-victim" label="Victim" hint="age & sex" mono value={victim} onChange={setVictim} />
              {sectionSource === "inferred" && (
                <div className="fld">
                  <label htmlFor="d-floor">
                    Inferred-section threshold <span>· {Number(floor).toFixed(2)}</span>
                  </label>
                  <input id="d-floor" type="range" min="0" max="1" step="0.05" value={floor}
                    onChange={(e) => setFloor(e.target.value)} />
                  <small>How much of the neighbourhood must cite a section before it enters the draft.</small>
                </div>
              )}
            </div>
          </details>

          <button type="submit" className="btn primary block lg"
            disabled={busy || translating || (draftMode === "model" && !ready) ||
              (draftMode === "facts_only" && !reviewedFacts.trim()) ||
              missing.length > 0 || (text || "").trim().length < 20}>
            {busy
              ? <><i className="spin light" /> Drafting… {elapsed}s</>
              : <><Icon name="sparkle" size={16} /> Generate {typeLabel}</>}
          </button>
          <p className="hint">
            {missing.length > 0
              ? `Add the ${missing.join(", ")} — blanks end up as placeholders in the document.`
              : draftMode === "facts_only"
                ? "Preserves the reviewed facts; legal grounds and relief remain for the advocate."
                : "Translates the narrative, then drafts. Time depends on input length and your computer."}
          </p>
        </form>

        <section className="paper-col" aria-live="polite">
          {out && (
            <div className="paper-bar">
              <div className="paper-secs">
                {ctx.ipc_sections.map((s) => {
                  // The drafting API returns these pre-labelled ("IPC 34") for the model.
                  const code = String(s).replace(/^IPC\s*/i, "");
                  const title = ipcTitle(code);
                  return (
                    <span key={s} className="sec stated" title={title ? `IPC ${code} — ${title}` : `IPC ${code}`}>
                      <b>{code}</b>
                    </span>
                  );
                })}
                <span className={`tag ${ctx.section_source === "inferred" ? "rose" : "saffron"}`}>
                  {ctx.section_source === "inferred" ? "Inferred sections" : ctx.section_source === "user" ? "User-corrected sections" : "Sections from FIR"}
                </span>
              </div>
              <div className="paper-actions">
                <button className="btn ghost sm" onClick={copy}>
                  <Icon name={copied ? "check" : "copy"} size={14} /> {copied ? "Copied" : "Copy"}
                </button>
                <button className="btn ghost sm" onClick={() => save(
                  new Blob([full], { type: "text/plain;charset=utf-8" }),
                  `LawMate_${docType}_${(district || "draft").replace(/\s+/g, "-")}.txt`)}>
                  .txt
                </button>
                <button className="btn primary sm" onClick={downloadDocx} disabled={exporting}>
                  <Icon name="download" size={14} /> {exporting ? "Building…" : "Download Word"}
                </button>
              </div>
            </div>
          )}

          {(out?.warnings || []).map((message) => (
            <div className="banner warn" key={message}>
              <Icon name="alert" /><span>{message}</span>
            </div>
          ))}
          {out && ctx.section_source === "inferred" && (
            <div className="banner warn">
              <Icon name="alert" />
              <span>The FIR states no sections. The ones cited here are inferred from similar FIRs — confirm them before filing.</span>
            </div>
          )}
          {out && out.doc_type !== docType && (
            <div className="banner warn">
              <Icon name="alert" />
              <span>
                This is the {DOC_TYPES.find((t) => t.id === out.doc_type)?.label.toLowerCase()} you
                generated. Generate again to draft the {typeLabel}.
              </span>
            </div>
          )}
          {out?.repeated_paragraphs_removed > 0 && (
            <div className="banner warn">
              <Icon name="alert" />
              <span>
                {out.repeated_paragraphs_removed} repeated paragraph
                {out.repeated_paragraphs_removed > 1 ? "s were" : " was"} trimmed. Read the closing paragraphs closely.
              </span>
            </div>
          )}

          <div className={`paper-wrap ${out && !busy ? "lit" : ""}`}>
            <article className={`paper ${busy ? "busy" : ""} ${!out && !busy ? "empty" : ""}`}>
              {busy ? (
                <div className="paper-msg">
                  <span className="orb"><Icon name="sparkle" size={22} /></span>
                  <b>Drafting the {typeLabel}</b>
                  <span>{elapsed}s · translating the narrative, then writing</span>
                </div>
              ) : out && page?.blocks ? (
                <CourtPage blocks={page.blocks} />
              ) : out && pageFailed ? (
                // Preview unavailable (an older backend): the draft text on its own.
                <>
                  <pre>{out.draft}</pre>
                  {out.authorities && (<><hr /><pre className="auth">{out.authorities}</pre></>)}
                </>
              ) : out ? null : (
                <div className="paper-msg">
                  <span className="orb dim"><Icon name="file" size={22} /></span>
                  <b>No draft yet</b>
                  <span>Check the case details, then generate a {typeLabel}.</span>
                </div>
              )}
            </article>
          </div>

          {out && (
            <>
              <details className="trans">
                <summary><Icon name="chevron" size={13} /> English facts used for the draft</summary>
                <p>{out.facts_en}</p>
              </details>
              <p className="disclaimer">
                {out.config?.draft_mode === "facts_only"
                  ? "Prepared from reviewed facts. A qualified advocate must complete the legal grounds and relief and review the document before filing."
                  : "Drafted by LawMate using AI. It must be reviewed by a qualified advocate before filing."}
              </p>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
