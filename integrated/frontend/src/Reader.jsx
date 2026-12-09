import { useEffect, useRef, useState } from "react";
import "./Reader.css";
import Icon from "./Icon";
import { RichText, displayTitle } from "./text";
import { ipcTitle } from "./ipc";

/**
 * A retrieved judgment in full. The text arrives cleaned from /api/judgment — page
 * marks removed, line-broken sentences rejoined — with the index of the paragraph where
 * the substance begins, so the court header and cause title can be folded away and the
 * reader opens on what the case is about.
 */

const REPORTER_FIELDS = [
  ["petitioner", "Petitioner"],
  ["respondent", "Respondent"],
  ["date_of_judgment", "Date of judgment"],
  ["bench", "Bench"],
  ["citation", "Citation"],
  ["act", "Subject"],
];

export default function Reader({ api, item, onClose }) {
  const [doc, setDoc] = useState(null);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(false);
  const closeRef = useRef(null);

  useEffect(() => {
    let live = true;
    setDoc(null);
    setError(null);
    fetch(`${api}/api/judgment/${encodeURIComponent(item.doc_id)}`)
      .then(async (r) => {
        const body = await r.json();
        if (!r.ok) throw new Error(body.detail || `Could not load the judgment (${r.status})`);
        return body;
      })
      .then((body) => live && setDoc(body))
      .catch((e) => live && setError(e.message));
    return () => { live = false; };
  }, [api, item.doc_id]);

  useEffect(() => {
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", onKey);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    closeRef.current?.focus();
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = overflow;
    };
  }, [onClose]);

  const head = doc ? doc.paragraphs.slice(0, doc.start) : [];
  const body = doc ? doc.paragraphs.slice(doc.start) : [];
  const kind = doc?.kind || item.kind;
  const title = displayTitle({ ...item, kind });

  const copy = async () => {
    if (!doc) return;
    const text = [doc.reporter?.headnote && `HEADNOTE\n${doc.reporter.headnote}`, ...doc.paragraphs]
      .filter(Boolean).join("\n\n");
    await navigator.clipboard?.writeText(`${title}\n\n${text}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  };

  return (
    <div className="reader" role="dialog" aria-modal="true" aria-label={title}
      onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <aside className="reader-panel">
        <header className="reader-head">
          <div className="rh-main">
            <span className="rh-kind">
              <Icon name="book" size={13} />
              {kind === "statute" ? "Statute text" : kind === "reported" ? "Reported judgment" : "Judgment"}
              {item.rank && <em>Rank {String(item.rank).padStart(2, "0")}</em>}
            </span>
            <h2>{title}</h2>
            {item.matched_sections?.length > 0 && (
              <div className="rh-secs">
                <span>Shares with this FIR</span>
                {item.matched_sections.map((s) => (
                  <span key={s} className="sec match" title={ipcTitle(s) ? `IPC ${s} — ${ipcTitle(s)}` : `IPC ${s}`}>
                    <b>{s}</b>{ipcTitle(s) && <span>{ipcTitle(s)}</span>}
                  </span>
                ))}
              </div>
            )}
          </div>
          <div className="rh-actions">
            <button className="btn ghost sm" onClick={copy} disabled={!doc}>
              <Icon name={copied ? "check" : "copy"} size={14} /> {copied ? "Copied" : "Copy text"}
            </button>
            <button ref={closeRef} className="rh-close" onClick={onClose} aria-label="Close reader">
              <Icon name="x" size={18} />
            </button>
          </div>
        </header>

        <div className="reader-body">
          {error && <div className="banner bad"><Icon name="alert" /><span>{error}</span></div>}

          {!doc && !error && (
            <div className="sheet sheet-loading">
              {[72, 96, 90, 94, 60, 92, 88, 97, 70].map((w, i) => (
                <span key={i} className="sk" style={{ width: `${w}%` }} />
              ))}
            </div>
          )}

          {doc && (
            <article className="sheet">
              <p className="sheet-note">
                Names, statute references and case numbers were redacted in the source corpus.
                {doc.chars > 0 && <> · {Math.max(1, Math.round(doc.chars / 1500))} min read</>}
              </p>

              {doc.reporter && (
                <>
                  <dl className="reporter">
                    {REPORTER_FIELDS.filter(([k]) => doc.reporter[k]).map(([k, label]) => (
                      <div key={k} className={k === "act" ? "wide" : ""}>
                        <dt>{label}</dt>
                        <dd>{doc.reporter[k]}</dd>
                      </div>
                    ))}
                  </dl>
                  {doc.reporter.headnote && (
                    <section className="headnote">
                      <h4>Headnote</h4>
                      <p><RichText text={doc.reporter.headnote} /></p>
                    </section>
                  )}
                  <h4 className="sheet-rule"><span>Judgment</span></h4>
                </>
              )}

              {head.length > 0 && (
                <details className="sheet-head">
                  <summary>
                    <Icon name="chevron" size={13} /> Court header and cause title
                    <span>{head.length} {head.length === 1 ? "line" : "lines"}</span>
                  </summary>
                  {head.map((p, i) => <p key={i}><RichText text={p} /></p>)}
                </details>
              )}

              {body.map((p, i) => <p key={i}><RichText text={p} /></p>)}
            </article>
          )}
        </div>
      </aside>
    </div>
  );
}
