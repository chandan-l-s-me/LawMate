import { useEffect, useRef, useState } from "react";
import Icon from "./Icon";
import { ipcTitle } from "./ipc";
import "./ReportButton.css";

/**
 * The whole case as one PDF: the input FIR, every similar FIR in rank order, the
 * section weights and each retrieved judgment in full. The PDF is typeset by the
 * backend, because Kannada needs real text shaping, which browser PDF libraries lack.
 */

function fileName(disposition, origin) {
  const m = /filename="([^"]+)"/.exec(disposition || "");
  if (m) return m[1];
  const id = origin.doc?.fir_id || origin.sample?.fir_id || "Pasted-FIR";
  return `LawMate_Report_${id.replace(/[^A-Za-z0-9_-]+/g, "-")}.pdf`;
}

export default function ReportButton({ api, origin, text, acts, result, busy }) {
  const [state, setState] = useState("idle");        // idle | building | done | error
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState({ name: "", pages: 0 });
  const timer = useRef(null);

  useEffect(() => () => clearTimeout(timer.current), []);
  // A new search makes the last download's confirmation stale.
  useEffect(() => {
    clearTimeout(timer.current);
    setState("idle");
    setError(null);
  }, [result]);

  const nFirs = result.similar_firs.length;
  const nCases = result.cases.length;

  const download = async () => {
    clearTimeout(timer.current);
    setState("building");
    setError(null);
    try {
      const titles = Object.fromEntries(
        result.weighted_sections.map((w) => [w.section, ipcTitle(w.section)]).filter(([, t]) => t));
      const res = await fetch(`${api}/api/report`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          origin: origin.kind,
          text,
          acts_and_sections: acts || null,
          document: origin.kind === "pdf" ? origin.doc : null,
          sample: origin.kind === "sample" ? origin.sample : null,
          result,
          titles,
        }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `The report could not be built (${res.status}).`);
      }
      const name = fileName(res.headers.get("Content-Disposition"), origin);
      const pages = Number(res.headers.get("X-Report-Pages")) || 0;
      const url = URL.createObjectURL(await res.blob());
      const a = Object.assign(document.createElement("a"), { href: url, download: name });
      document.body.appendChild(a);
      a.click();
      a.remove();
      // Revoking at once can cancel the download in some browsers.
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      setSaved({ name, pages });
      setState("done");
      timer.current = setTimeout(() => setState("idle"), 4500);
    } catch (e) {
      setError(e.message === "Failed to fetch" ? "The LawMate server is not reachable." : e.message);
      setState("error");
    }
  };

  const title = {
    idle: "Download full report",
    building: "Building your report…",
    done: "Report downloaded",
    error: "Download failed — try again",
  }[state];
  const sub = state === "building" ? "Setting every judgment in full"
    : state === "done" ? [saved.pages && `${saved.pages} pages`, saved.name].filter(Boolean).join(" · ")
    : `FIR · ${nFirs} similar FIR${nFirs === 1 ? "" : "s"} · ${nCases} judgment${nCases === 1 ? "" : "s"}`;
  const icon = state === "done" ? "check" : state === "error" ? "alert" : "download";

  return (
    <div className="report">
      <button type="button" className={`report-btn ${state}`} onClick={download}
        disabled={busy || state === "building"} aria-busy={state === "building"}
        title={busy ? "Wait for the search to finish" : "Save this case as a PDF"}>
        <span className="rb-ico" aria-hidden="true">
          {state === "building" ? <i className="spin light" /> : <Icon name={icon} size={19} />}
        </span>
        <span className="rb-text" aria-live="polite">
          <b>{title}</b>
          <small title={sub}>{sub}</small>
        </span>
        <span className="rb-tag" aria-hidden="true">PDF</span>
        {state === "building" && <span className="rb-progress" aria-hidden="true" />}
      </button>
      {state === "error" && <p className="report-err" role="alert">{error}</p>}
    </div>
  );
}
