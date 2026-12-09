// The judgment corpus is anonymised: names, statute references, cited cases and case
// numbers were replaced by bracketed placeholders. They are rendered as small labelled
// tokens so a sentence still reads naturally ("complainant ‹name› without his consent").
const LABEL = {
  ENTITY: "name",
  SECTION: "section",
  ACT: "Act",
  PRECEDENT: "cited case",
  "CASE NUMBER": "case no.",
};

export function RichText({ text }) {
  const s = String(text || "");
  const re = /\[(ENTITY|SECTION|ACT|PRECEDENT|CASE NUMBER)\]/g;
  const out = [];
  let last = 0;
  let m;
  while ((m = re.exec(s))) {
    if (m.index > last) out.push(s.slice(last, m.index));
    out.push(
      <span key={m.index} className="redact" title="Redacted in the source corpus">{LABEL[m[1]]}</span>,
    );
    last = m.index + m[0].length;
  }
  if (last < s.length) out.push(s.slice(last));
  return <>{out}</>;
}

export function Paras({ text, className = "" }) {
  return String(text || "")
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p, i) => <p key={i} className={className}><RichText text={p} /></p>);
}

// Untitled statute entries are named by their own heading ("Punishment for dacoity.").
export function displayTitle(c) {
  const t = (c.title || "").trim();
  if (t && t !== "(untitled)") return t;
  if (c.kind === "statute") {
    const head = String(c.excerpt || c.facts || "").split(/\.(?=\S|\s)/)[0].trim();
    if (head && head.length <= 90) return head;
    return "Statute text";
  }
  return "Untitled judgment";
}
