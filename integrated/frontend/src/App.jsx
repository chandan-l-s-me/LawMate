import { useCallback, useEffect, useRef, useState } from "react";
import "./App.css";
import DraftStage from "./DraftStage";
import Icon from "./Icon";
import Reader from "./Reader";
import ReportButton from "./ReportButton";
import { ipcTitle } from "./ipc";
import { Paras, displayTitle } from "./text";

const API = "http://localhost:8000";

const SOURCE = {
  declared: { label: "Stated in FIR", tone: "saffron" },
  text: { label: "Read from narrative", tone: "peacock" },
  inferred: { label: "Inferred from similar FIRs", tone: "rose" },
};

// The paper's evaluation fixes alpha at 0.6; the interface default stays 0.5.
const EVALUATED_ALPHA = 0.6;

// Curated samples (integrated/data/demo_samples.json) carry an origin; random corpus
// samples, served when that file is absent, do not.
const SAMPLE_GROUPS = [
  { origin: "evaluation", title: "Evaluation FIRs · graded" },
  { origin: "held-out", title: "Real FIRs · not in the index" },
  { origin: "corpus", title: "Sample FIRs" },
];
const ORIGIN_LABEL = {
  evaluation: "Evaluation FIR · synthetic",
  "held-out": "Real FIR · held out of the index",
};

// The five things the product does, in order. Shown idle on the start screen and
// reused as the live progress display while an FIR is read and searched.
const STEPS = [
  { icon: "scan", label: "Read FIR" },
  { icon: "layers", label: "Similar FIRs" },
  { icon: "scale", label: "Weigh sections" },
  { icon: "book", label: "Rank judgments" },
  { icon: "edit", label: "Draft" },
];

// "[Indian Penal Code, 1860:{379}, THE BHARATIYA NYAYA SANHITA (BNS), 2023:{303(2)}]"
//   -> [{ kind: "ipc", text: "IPC 379" }, { kind: "bns", text: "BNS 303(2)" }]
function statutes(blob) {
  const out = [];
  const re = /([^:[\]{},][^:[\]{}]*?)\s*:\s*\{([^}]*)\}/g;
  let m;
  while ((m = re.exec(blob || ""))) {
    const act = m[1].trim();
    const tag = /penal code/i.test(act) ? "IPC"
      : /nyaya/i.test(act) ? "BNS"
      : /information technology/i.test(act) ? "IT Act"
      : /motor vehicles/i.test(act) ? "MV Act"
      : /police act/i.test(act) ? "KP Act"
      : act.replace(/,?\s*\d{4}$/, "").replace(/^THE\s+/i, "").split(/\s+/).slice(0, 2)
          .map((w) => w[0] + w.slice(1).toLowerCase()).join(" ");
    // 00MP is a placeholder the upstream parser writes when no section was found.
    const secs = m[2].split(",").map((s) => s.trim()).filter((s) => s && s !== "00MP");
    if (secs.length) {
      out.push({ kind: tag === "IPC" ? "ipc" : tag === "BNS" ? "bns" : "other", text: `${tag} ${secs.join(", ")}` });
    }
  }
  return out;
}

// "BelagaviCity_APMCYardPS0002/2023" -> ["BelagaviCity_", "APMCYardPS", "0002/2023"]: the
// district prefix keeps same-named stations in different districts apart, and the case
// number can be set apart.
function splitId(id) {
  const m = /^([A-Za-z0-9]+_)?(.*?)(\d{3,5}\/\d{4})?$/.exec(id || "");
  return [m[1] || "", m[2], m[3] || ""];
}

function Sec({ code, tone = "", titled = true }) {
  const title = ipcTitle(code);
  return (
    <span className={`sec ${tone}`} title={title ? `IPC ${code} — ${title}` : `IPC ${code}`}>
      <b>{code}</b>
      {titled && title && <span>{title}</span>}
    </span>
  );
}

function Ring({ value, tone = "brand", size = 56 }) {
  const v = Math.max(0, Math.min(1, Number(value) || 0));
  return (
    <span className={`ring ${tone}`} style={{ "--p": v * 100, "--s": `${size}px` }}>
      <b>{v.toFixed(2)}</b>
    </span>
  );
}

function Dots({ n, of }) {
  return (
    <span className="dots" aria-label={`${n} of ${of}`}>
      {Array.from({ length: of }, (_, i) => <i key={i} className={i < n ? "on" : ""} />)}
    </span>
  );
}

function Pipeline({ phase = "idle" }) {
  const state = (i) => {
    if (phase === "reading") return i === 0 ? "active" : "";
    if (phase === "searching") return i === 0 ? "done" : i <= 3 ? "active" : "";
    return "";
  };
  return (
    <ol className={`pipe ${phase}`}>
      {STEPS.map((s, i) => (
        <li key={s.label} className={`pipe-step s${i} ${state(i)}`}>
          <span className="pipe-ico">
            <Icon name={state(i) === "done" ? "check" : s.icon} size={19} />
          </span>
          <span className="pipe-label">{s.label}</span>
        </li>
      ))}
    </ol>
  );
}

function Stepper({ label, value, min, max, onChange }) {
  return (
    <div className="stp">
      <span>{label}</span>
      <div className="stp-ctl">
        <button type="button" aria-label={`Fewer ${label.toLowerCase()}`}
          onClick={() => onChange(Math.max(min, value - 1))}>−</button>
        <output>{value}</output>
        <button type="button" aria-label={`More ${label.toLowerCase()}`}
          onClick={() => onChange(Math.min(max, value + 1))}>+</button>
      </div>
    </div>
  );
}

function Status({ label, state }) {
  const map = { ready: ["ok", "Online"], loading: ["wait", "Loading"] };
  const [cls, text] = map[state] || ["off", "Offline"];
  return (
    <div className={`st ${cls}`}>
      <i className="dot" />
      <span>{label}</span>
      <em>{text}</em>
    </div>
  );
}

function Sidebar({ health, draftSvc, samples, activeId, onNew, onSample,
                   settings, setSettings, dirty, onApply, busy }) {
  const set = (k) => (v) => setSettings((s) => ({ ...s, [k]: v }));
  const facts = Math.round(settings.alpha * 100);
  return (
    <aside className="side">
      <div className="brand">
        {/* Decorative: the wordmark beside it already names the product. */}
        <img className="logo" src="/brand/lawmate-logo.png" alt="" width="64" height="64" />
        <div>
          <b>Law<span className="gtext">Mate</span></b>
          <small>FIR to precedent &amp; drafting</small>
        </div>
      </div>

      <button className="btn primary block" onClick={onNew}>
        <Icon name="plus" /> New case
      </button>

      <details className="side-sec settings">
        <summary>
          <h4>Retrieval settings</h4>
          <span className="set-sum">
            α {settings.alpha.toFixed(2)}
            <Icon name="chevron" size={14} />
          </span>
        </summary>
        <div className="settings-body">
          <Stepper label="Similar FIRs" value={settings.firK} min={1} max={20} onChange={set("firK")} />
          <Stepper label="Judgments" value={settings.caseK} min={1} max={50} onChange={set("caseK")} />
          <div className="mix">
            <div className="mix-top">
              <span>Ranking weight</span>
              <output>{100 - facts} / {facts}</output>
            </div>
            <input type="range" min="0" max="1" step="0.05" value={settings.alpha}
              aria-label="Ranking weight between sections and facts"
              onChange={(e) => set("alpha")(Number(e.target.value))} />
            <div className="mix-ends"><span>Sections</span><span>Facts</span></div>
            <button type="button" className="preset"
              aria-pressed={settings.alpha === EVALUATED_ALPHA}
              onClick={() => set("alpha")(EVALUATED_ALPHA)}>
              {settings.alpha === EVALUATED_ALPHA
                ? <><Icon name="check" size={13} /> Evaluated setting (α = 0.6)</>
                : <>Use the evaluated setting (α = 0.6)</>}
            </button>
          </div>
          {dirty && (
            <button className="apply" onClick={onApply} disabled={busy}>
              <Icon name="refresh" size={14} /> Apply to this case
            </button>
          )}
        </div>
      </details>

      {SAMPLE_GROUPS.map(({ origin, title }) => {
        const group = samples.filter((s) => (s.origin || "corpus") === origin);
        if (!group.length) return null;
        return (
          <nav key={origin} className="side-sec" aria-label={title}>
            <h4>{title}</h4>
            {group.map((s) => (
              <button key={s.fir_id} className={`smp ${activeId === s.fir_id ? "on" : ""}`}
                onClick={() => onSample(s)} title={s.note || undefined}>
                <span className="smp-top">
                  <b>{s.label || s.police_station || s.fir_id}</b>
                  {s.eval_code ? <em>{s.eval_code}</em> : s.date && <em>{s.date}</em>}
                </span>
                <span className="smp-dist">
                  {s.label ? [s.police_station, s.district].filter(Boolean).join(" · ") : s.district}
                </span>
                <span className="smp-acts">
                  {statutes(s.acts_and_sections).map((a) => (
                    <i key={a.text} className={`act act-${a.kind}`}>{a.text}</i>
                  ))}
                </span>
              </button>
            ))}
          </nav>
        );
      })}

      <div className="side-status">
        <Status label="Retrieval" state={health?.status} />
        <Status label="Drafting" state={draftSvc?.status} />
      </div>
    </aside>
  );
}

function Start({ health, uploading, error, onFile, onPaste }) {
  const [over, setOver] = useState(false);
  const [paste, setPaste] = useState(false);
  const [t, setT] = useState("");
  const [a, setA] = useState("");
  const ready = health?.status === "ready";
  const offline = health && !ready && health.status !== "loading";

  return (
    <div className="start">
      <span className={`live ${offline ? "off" : ""}`}>
        <i className="dot" />
        {ready
          ? <>{health.fir_corpus.toLocaleString()} FIRs · {health.case_corpus.toLocaleString()} judgments indexed</>
          : offline ? "Retrieval service offline" : "Connecting…"}
      </span>
      <h1>From FIR to <span className="gtext">precedent</span>,<br />in one drop.</h1>
      <p className="start-lede">
        Drop a Karnataka Police FIR. LawMate finds the most similar cases, weighs the
        sections, ranks the judgments worth reading and drafts the court document.
      </p>

      {offline && (
        <div className="banner bad">
          <Icon name="alert" />
          <span>
            Start the retrieval service with <code>uvicorn app:app --port 8000</code> in{" "}
            <code>integrated/backend</code>, then reload.
          </span>
        </div>
      )}
      {error && <div className="banner bad"><Icon name="alert" /><span>{error}</span></div>}

      <label
        className={`drop ${over ? "over" : ""} ${uploading ? "busy" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); if (!uploading) onFile(e.dataTransfer.files?.[0]); }}
      >
        <input id="pdf" type="file" accept="application/pdf,.pdf" hidden disabled={uploading}
          onChange={(e) => { onFile(e.target.files?.[0]); e.target.value = ""; }} />
        <span className="drop-ico">
          {uploading ? <i className="spin lg light" /> : <Icon name="upload" size={26} />}
        </span>
        {uploading ? (
          <>
            <b>Reading the FIR…</b>
            <span>Running Kannada OCR on the narrative page</span>
          </>
        ) : (
          <>
            <b>Drop the FIR PDF here</b>
            <span>or <u>browse your files</u></span>
          </>
        )}
        <small>Karnataka State Police format · Kannada narrative read by OCR</small>
      </label>

      {!paste ? (
        <button className="linkbtn start-alt" onClick={() => setPaste(true)}>
          <Icon name="text" /> Paste FIR text instead
        </button>
      ) : (
        <div className="pane-card paste">
          <div className="fld">
            <label htmlFor="paste-t">FIR narrative</label>
            <textarea id="paste-t" className="inp kn" rows={7} value={t}
              onChange={(e) => setT(e.target.value)}
              placeholder="Paste the narrative — Kannada or English" />
          </div>
          <div className="fld">
            <label htmlFor="paste-a">Act &amp; Section <span>optional</span></label>
            <input id="paste-a" className="inp mono" value={a} onChange={(e) => setA(e.target.value)}
              placeholder="[Indian Penal Code, 1860:{379,427}]" />
          </div>
          <div className="row">
            <button className="btn primary" disabled={t.trim().length < 20 || offline}
              onClick={() => onPaste(t, a)}>
              Find judgments <Icon name="chevron" size={14} />
            </button>
            <button className="btn ghost" onClick={() => setPaste(false)}>Cancel</button>
          </div>
        </div>
      )}

      <Pipeline phase={uploading ? "reading" : "idle"} />
    </div>
  );
}

function CaseHero({ origin, result, busy, onTab, action }) {
  const doc = origin.kind === "pdf" ? origin.doc : null;
  const smp = origin.kind === "sample" ? origin.sample : null;
  const ex = result?.extracted;
  const src = ex && SOURCE[ex.section_source];
  const bns = Object.entries(ex?.bns_translated || {});
  const [district, head, tail] = splitId(doc?.fir_id || smp?.fir_id || "Pasted FIR");

  const where = [doc?.police_station || smp?.police_station, doc?.district || smp?.district]
    .filter(Boolean).join(" · ");
  const date = doc?.occurrence_date || smp?.date;
  const crime = doc?.crime_no || smp?.crime_no;
  const kind = origin.kind === "sample"
    ? ORIGIN_LABEL[smp?.origin] || "Sample from corpus"
    : { pdf: "Uploaded PDF", text: "Pasted text" }[origin.kind];
  const victims = doc?.victims?.length || 0;

  return (
    <header className="hero">
      <div className="hero-main">
        <span className="kind">
          <Icon name={origin.kind === "text" ? "text" : "file"} size={13} /> {kind}
          {smp?.eval_code && <em>{smp.eval_code}</em>}
          {doc?.extraction?.narrative_source === "ocr" && <em>Kannada OCR</em>}
          {doc?.extraction?.narrative_source === "text-layer" && <em>PDF text layer</em>}
        </span>
        <h1 className="fir-id">
          {district && <span className="fir-dist">{district}</span>}
          <span>{head}</span>{tail && <span className="gtext">{tail}</span>}
        </h1>
        <div className="meta">
          {where && <span className="meta-pill"><Icon name="pin" size={14} />{where}</span>}
          {date && <span className="meta-pill"><Icon name="calendar" size={14} />Offence {date}</span>}
          {crime && <span className="meta-pill"><Icon name="hash" size={14} />Crime No. {crime}</span>}
          {doc && (
            <span className="meta-pill">
              <Icon name="users" size={14} />
              {doc.accused?.length || 0} accused · {victims} victim{victims === 1 ? "" : "s"}
            </span>
          )}
        </div>
        {smp?.note && <p className="hero-note">{smp.note}</p>}
        <div className="hero-secs">
          {ex ? (
            <>
              {ex.sections.length > 0
                ? ex.sections.map((s) => <Sec key={s} code={s} tone={ex.section_source === "declared" ? "stated" : ""} />)
                : <span className="muted">No IPC sections</span>}
              {src && <span className={`tag ${src.tone}`}>{src.label}</span>}
              {bns.length > 0 && (
                <span className="tag violet" title={bns.map(([b, i]) => `BNS ${b} → IPC ${i.join(", ")}`).join("\n")}>
                  Translated from BNS
                </span>
              )}
            </>
          ) : busy ? (
            <><span className="skel chip" /><span className="skel chip" /><span className="skel chip" /></>
          ) : null}
        </div>
      </div>

      {result && (
        <div className="hero-side">
          <div className="stats">
            <button className="stat" onClick={() => onTab("judgments")}>
              <Ring value={result.cases[0]?.score ?? 0} size={60} />
              <span className="lbl">Best match</span>
            </button>
            <button className="stat" onClick={() => onTab("judgments")}>
              <span className="num gtext">{result.cases.length}</span>
              <span className="lbl">Judgments</span>
            </button>
            <button className="stat" onClick={() => onTab("firs")}>
              <span className="num gtext cool">{result.similar_firs.length}</span>
              <span className="lbl">Similar FIRs</span>
            </button>
          </div>
          {action}
        </div>
      )}
    </header>
  );
}

function Loading({ health }) {
  return (
    <div className="loading pane-card">
      <div className="loading-top">
        <b>Finding precedent</b>
        <span>
          Searching {health?.fir_corpus?.toLocaleString() ?? "the"} FIRs and ranking{" "}
          {health?.case_corpus?.toLocaleString() ?? "the"} judgments
        </span>
      </div>
      <Pipeline phase="searching" />
      <div className="skel-list">
        {[0, 1, 2].map((i) => (
          <div key={i} className="skel-card">
            <span className="skel" style={{ width: "44%" }} />
            <span className="skel" style={{ width: "86%" }} />
            <span className="skel" style={{ width: "68%" }} />
          </div>
        ))}
      </div>
    </div>
  );
}

function Judgments({ cases, alpha, onRead }) {
  const [open, setOpen] = useState({});
  const facts = Math.round(alpha * 100);
  return (
    <div className="pane">
      <div className="pane-head">
        <span>Most relevant first</span>
        <span className="weighting">
          <em>Sections {100 - facts}%</em>
          <span className="wmix"><i style={{ width: `${100 - facts}%` }} /></span>
          <em>Facts {facts}%</em>
        </span>
      </div>
      <ol className="jl">
        {cases.map((c, i) => {
          const untitled = (!c.title || c.title === "(untitled)") && c.kind !== "statute";
          const passage = c.excerpt || c.facts || "";
          const long = passage.length > 420;
          const isOpen = !!open[c.doc_id];
          return (
            <li key={c.doc_id} className={`jc ${i === 0 ? "best" : ""}`} style={{ "--i": i }}>
              <span className="rank"><span>{String(c.rank).padStart(2, "0")}</span></span>
              <div className="jc-body">
                <div className="jc-title">
                  <h3 className={untitled ? "untitled" : ""}>{displayTitle(c)}</h3>
                  {i === 0 && <span className="tag grad"><Icon name="sparkle" size={12} /> Best match</span>}
                  {c.kind === "statute" && <span className="tag rose">Statute text, not a judgment</span>}
                  {c.kind === "reported" && <span className="tag peacock">Reported · headnote</span>}
                </div>
                <div className="j-match">
                  {c.matched_sections.length > 0
                    ? c.matched_sections.map((s) => <Sec key={s} code={s} tone="match" />)
                    : <span className="muted">No shared sections — matched on the facts</span>}
                </div>
                <div className={`j-excerpt ${long && !isOpen ? "clamped" : ""}`}>
                  <Paras text={passage} />
                </div>
                <div className="j-actions">
                  <button className="readbtn" onClick={() => onRead(c)}>
                    <Icon name="book" size={14} /> Read full judgment
                  </button>
                  {long && (
                    <button className="more"
                      onClick={() => setOpen((o) => ({ ...o, [c.doc_id]: !o[c.doc_id] }))}>
                      {isOpen ? "Show less" : "Show more of the excerpt"}
                    </button>
                  )}
                </div>
              </div>
              <div className="jc-side"
                title={`Facts ${c.semantic_similarity.toFixed(2)} · Section coverage ${c.section_coverage.toFixed(2)}`}>
                <Ring value={c.score} size={58} />
                <small>relevance</small>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function SimilarFirs({ firs }) {
  const [open, setOpen] = useState({});
  return (
    <div className="pane">
      <div className="pane-head"><span>FIRs on record most like this one</span></div>
      <div className="fgrid">
        {firs.map((f, i) => (
          <article key={f.fir_id} className="fc" style={{ "--i": i }}>
            <div className="fc-top">
              <Ring value={f.similarity} tone="cool" size={54} />
              <div className="fc-id">
                <b>{splitId(f.fir_id).map((part, j) => (j === 0 ? part && <span key={j}>{part}</span> : part))}</b>
                <span>{[f.police_station, f.district].filter(Boolean).join(" · ")}</span>
              </div>
              {f.date && <span className="fc-date"><Icon name="calendar" size={13} /> {f.date}</span>}
            </div>
            <div className="secs">
              {f.sections.length
                ? f.sections.map((s) => <Sec key={s} code={s} titled={false} />)
                : <span className="muted">No sections stated</span>}
            </div>
            <p className={`fc-text kn ${open[f.fir_id] ? "open" : ""}`}>{f.text}</p>
            <button className="more" onClick={() => setOpen((o) => ({ ...o, [f.fir_id]: !o[f.fir_id] }))}>
              {open[f.fir_id] ? "Show less" : "Read narrative"}
            </button>
          </article>
        ))}
      </div>
    </div>
  );
}

function Sections({ weighted, extracted, nFirs }) {
  const bns = Object.entries(extracted.bns_translated || {});
  const unmapped = extracted.bns_unmapped || [];
  const note = extracted.section_source === "inferred"
    ? `This FIR states no sections — each one here is inferred from the ${nFirs} most similar FIRs.`
    : `Sections stated in the FIR carry full weight. The rest are weighted by how many of the ${nFirs} similar FIRs cite them.`;
  return (
    <div className="pane">
      <div className="pane-head"><span>{note}</span></div>
      <div className="wcard">
        {weighted.map((w, i) => {
          const stated = w.from_firs.includes("query FIR");
          const n = w.from_firs.filter((x) => x !== "query FIR").length;
          return (
            <div key={w.section} className="w" style={{ "--i": i }}>
              <span className={`wcode ${stated ? "stated" : ""}`}>{w.section}</span>
              <span className="w-title">{ipcTitle(w.section) || <span className="muted">Untitled section</span>}</span>
              <span className="hbar" style={{ "--w": w.weight }}><i /></span>
              <b className="w-val">{w.weight.toFixed(2)}</b>
              <span className="w-src">
                {stated && <span className="tag saffron">In FIR</span>}
                {n > 0 && <><Dots n={n} of={nFirs} /><span>{n}/{nFirs}</span></>}
              </span>
            </div>
          );
        })}
      </div>
      {(bns.length > 0 || unmapped.length > 0) && (
        <div className="bns">
          <b>Charged under the Bharatiya Nyaya Sanhita</b>
          <p>The judgments predate the BNS, so its sections are matched through their IPC equivalents.</p>
          <div className="bns-list">
            {bns.map(([b, ipc]) => (
              <span key={b} className="bns-map">BNS {b} <i>→</i> IPC {ipc.join(", ")}</span>
            ))}
            {unmapped.length > 0 && <span className="muted">No IPC equivalent: BNS {unmapped.join(", ")}</span>}
          </div>
        </div>
      )}
    </div>
  );
}

function FirText({ origin, text, acts, busy, onRerun }) {
  const [edit, setEdit] = useState(false);
  const [t, setT] = useState(text);
  const [a, setA] = useState(acts);
  const doc = origin.kind === "pdf" ? origin.doc : null;

  useEffect(() => { setT(text); setA(acts); }, [text, acts]);

  return (
    <div className="pane-card">
      <div className="ft-head">
        <div className="ft-title">
          <h3>FIR narrative</h3>
          {doc?.extraction?.narrative_source === "ocr" && (
            <span className="tag grad"><Icon name="scan" size={12} /> Recovered by Kannada OCR</span>
          )}
          {doc?.extraction?.narrative_source === "text-layer" && (
            <span className="tag peacock"><Icon name="file" size={12} /> Read from the PDF text layer</span>
          )}
        </div>
        {!edit && (
          <button className="btn ghost sm" onClick={() => setEdit(true)}>
            <Icon name="edit" size={14} /> Edit &amp; re-run
          </button>
        )}
      </div>

      {edit ? (
        <div className="ft-edit">
          <div className="fld">
            <label htmlFor="ft-t">Narrative</label>
            <textarea id="ft-t" className="inp kn" rows={12} value={t} onChange={(e) => setT(e.target.value)} />
          </div>
          <div className="fld">
            <label htmlFor="ft-a">Act &amp; Section</label>
            <input id="ft-a" className="inp mono" value={a} onChange={(e) => setA(e.target.value)}
              placeholder="[Indian Penal Code, 1860:{379,427}]" />
          </div>
          <div className="row">
            <button className="btn primary" disabled={busy || t.trim().length < 20}
              onClick={() => { onRerun(t, a); setEdit(false); }}>
              <Icon name="refresh" size={14} /> Re-run search
            </button>
            <button className="btn ghost" onClick={() => { setT(text); setA(acts); setEdit(false); }}>Cancel</button>
          </div>
        </div>
      ) : (
        <>
          <p className="narrative kn">{text}</p>
          <dl className="ft-acts">
            <dt>Act &amp; Section</dt>
            <dd className="mono">{doc?.act_section_block || acts || "Not stated"}</dd>
          </dl>
        </>
      )}
    </div>
  );
}

export default function App() {
  const [health, setHealth] = useState(null);
  const [draftSvc, setDraftSvc] = useState(null);
  const [samples, setSamples] = useState([]);

  const [origin, setOrigin] = useState(null);   // { kind: "pdf"|"sample"|"text", doc?, sample? }
  const [caseKey, setCaseKey] = useState(0);
  const [text, setText] = useState("");
  const [acts, setActs] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [tab, setTab] = useState("judgments");
  const [reading, setReading] = useState(null);     // the judgment open in the reader
  // Stable identity: the reader's keyboard and scroll-lock effect depends on it.
  const closeReader = useCallback(() => setReading(null), []);

  const [settings, setSettings] = useState({ firK: 5, caseK: 10, alpha: 0.5 });
  const [applied, setApplied] = useState(null);

  // Opening a second FIR while the first is still searching must not let the older
  // response land on top of the newer case.
  const runId = useRef(0);

  useEffect(() => {
    fetch(`${API}/api/health`).then((r) => r.json()).then(setHealth)
      .catch(() => setHealth({ status: "offline" }));
    fetch(`${API}/api/draft/health`).then((r) => r.json()).then(setDraftSvc)
      .catch(() => setDraftSvc({ status: "unreachable" }));
    fetch(`${API}/api/sample?n=5`).then((r) => r.json()).then(setSamples)
      .catch(() => setSamples([]));
  }, []);

  const run = async (t, a, s = settings) => {
    const id = ++runId.current;
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${API}/api/pipeline`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: t, acts_and_sections: a || null,
          fir_k: Number(s.firK), case_k: Number(s.caseK), alpha: Number(s.alpha),
        }),
      });
      const body = await res.json();
      if (id !== runId.current) return;
      if (!res.ok) throw new Error(body.detail || `Search failed (${res.status})`);
      setResult(body);
      setApplied(s);
    } catch (e) {
      if (id === runId.current) setError(e.message);
    } finally {
      if (id === runId.current) setBusy(false);
    }
  };

  const openCase = (next, t, a) => {
    setReading(null);
    setOrigin(next);
    setCaseKey((k) => k + 1);
    setText(t);
    setActs(a || "");
    setResult(null);
    setTab("judgments");
    run(t, a);
  };

  const reset = () => {
    runId.current++;
    setReading(null);
    setOrigin(null);
    setText("");
    setActs("");
    setResult(null);
    setBusy(false);
    setError(null);
    setTab("judgments");
  };

  const ingest = async (file) => {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await fetch(`${API}/api/upload`, { method: "POST", body: fd });
      const body = await res.json();
      if (!res.ok) throw new Error(body.detail || `Upload failed (${res.status})`);
      if (!body.narrative) {
        throw new Error("No narrative could be read from this PDF. Check that the scan is legible.");
      }
      openCase({ kind: "pdf", doc: body }, body.narrative, body.acts_and_sections);
    } catch (e) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  };

  const rerun = (t, a) => {
    setText(t);
    setActs(a);
    run(t, a);
  };

  const dirty = !!result && !!applied && (
    applied.firK !== settings.firK || applied.caseK !== settings.caseK || applied.alpha !== settings.alpha);
  const cfg = applied || settings;

  const TABS = result ? [
    ["judgments", "Judgments", "book", result.cases.length],
    ["firs", "Similar FIRs", "layers", result.similar_firs.length],
    ["sections", "Section weights", "scale", result.weighted_sections.length],
    ["text", "FIR text", "scan"],
    ["draft", "Draft", "sparkle"],
  ] : [];

  return (
    <>
      <div className="aurora" aria-hidden="true">
        <i className="a1" /><i className="a2" /><i className="a3" /><i className="a4" />
      </div>

      <div className="app">
        <Sidebar
          health={health} draftSvc={draftSvc} samples={samples}
          activeId={origin?.kind === "sample" ? origin.sample.fir_id : null}
          onNew={reset}
          onSample={(s) => openCase({ kind: "sample", sample: s }, s.text, s.acts_and_sections)}
          settings={settings} setSettings={setSettings}
          dirty={dirty} busy={busy} onApply={() => run(text, acts)}
        />

        <main className="main">
          {!origin ? (
            <Start health={health} uploading={uploading} error={error} onFile={ingest}
              onPaste={(t, a) => openCase({ kind: "text" }, t, a)} />
          ) : (
            <div className="ws">
              <CaseHero origin={origin} result={result} busy={busy} onTab={setTab}
                action={result && (
                  <ReportButton api={API} origin={origin} text={text} acts={acts} result={result} busy={busy} />
                )} />

              {error && (
                <div className="banner bad">
                  <Icon name="alert" />
                  <span>{error}</span>
                  <button className="linkbtn" onClick={() => run(text, acts)}>Try again</button>
                </div>
              )}

              {!result && busy && <Loading health={health} />}

              {result && (
                <>
                  <div className="tabs" role="tablist">
                    {TABS.map(([id, label, icon, n]) => (
                      <button key={id} role="tab" aria-selected={tab === id}
                        className={`tab ${tab === id ? "on" : ""}`} onClick={() => setTab(id)}>
                        <Icon name={icon} size={15} />
                        {label}
                        {n !== undefined && <span className="n">{n}</span>}
                      </button>
                    ))}
                    {busy && <span className="tabs-busy"><i className="spin" /> Updating</span>}
                  </div>

                  <div key={tab} className={`tabpane ${busy ? "stale" : ""}`}>
                    {tab === "judgments" && (
                      <Judgments cases={result.cases} alpha={result.config.alpha} onRead={setReading} />
                    )}
                    {tab === "firs" && <SimilarFirs firs={result.similar_firs} />}
                    {tab === "sections" && (
                      <Sections weighted={result.weighted_sections} extracted={result.extracted}
                        nFirs={result.similar_firs.length} />
                    )}
                    {tab === "text" && (
                      <FirText origin={origin} text={text} acts={acts} busy={busy} onRerun={rerun} />
                    )}
                  </div>

                  {/* Kept mounted while hidden so a finished draft survives a look at the
                      judgments; keyed by case so a new FIR starts a clean form. */}
                  <div hidden={tab !== "draft"}>
                    <DraftStage key={caseKey} api={API} svc={draftSvc}
                      text={text} acts={acts}
                      doc={origin.kind === "pdf" ? origin.doc : null}
                      sample={origin.kind === "sample" ? origin.sample : null}
                      sectionSource={result.extracted.section_source}
                      firK={cfg.firK} caseK={cfg.caseK} alpha={cfg.alpha} />
                  </div>
                </>
              )}
            </div>
          )}
        </main>
      </div>

      {reading && <Reader api={API} item={reading} onClose={closeReader} />}
    </>
  );
}
