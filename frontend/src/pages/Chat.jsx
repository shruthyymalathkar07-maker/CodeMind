import { useEffect, useRef, useState } from "react";
import { useLocation, useOutletContext } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import "highlight.js/styles/github.css";
import { api } from "../services/api.js";

const suggestions = ["Explain the architecture of this project.", "How does authentication work?", "Where is the login function?",
  "Which functions depend on this function?", "How does the frontend communicate with the backend?"];

export default function Chat() {
  const { repo } = useOutletContext();
  const { state } = useLocation();
  const [msgs, setMsgs] = useState([]);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [active, setActive] = useState(null);
  const end = useRef();
  useEffect(() => { setMsgs([]); setActive(null); }, [repo?.id]);          // new repo = fresh conversation
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs]);
  useEffect(() => { if (state?.q && repo) ask(state.q); /* eslint-disable-next-line */ }, [repo?.id]);

  const ask = async (text) => {
    if (!text.trim() || !repo) return;
    // last few messages give the AI "memory" for follow-ups like "explain that more"
    const history = msgs.slice(-6).map((m) => ({ role: m.role === "user" ? "user" : "assistant", text: m.role === "user" ? m.text : m.answer || "" }));
    setMsgs((m) => [...m, { role: "user", text }]); setQ(""); setBusy(true);
    try {
      const r = await api.chat(repo.id, text, history);
      setMsgs((m) => [...m, { role: "ai", ...r }]); setActive(r);
    } catch (e) { setMsgs((m) => [...m, { role: "ai", answer: `⚠️ ${e.message}`, citations: [] }]); }
    finally { setBusy(false); }
  };
  if (!repo) return <div className="page"><div className="card">Connect a repository first.</div></div>;
  return (
    <div className="page split chat">
      <div className="card chatbox">
        <h3>AI Chat Interface</h3>
        <div className="msgs">
          {!msgs.length && <div className="chips">{suggestions.map((s) => <button key={s} className="chip" onClick={() => ask(s)}>{s}</button>)}</div>}
          {msgs.map((m, i) => m.role === "user"
            ? <div key={i} className="bubble me">{m.text}</div>
            : <div key={i} className="bubble ai" onClick={() => setActive(m)}>
                <div className="md"><ReactMarkdown rehypePlugins={[rehypeHighlight]}>{m.answer || ""}</ReactMarkdown></div>
                {m.citations?.length > 0 && <div className="cites">{m.citations.map((c, j) => <span key={j} className="cite">{c.file}:{c.start_line}-{c.end_line}</span>)}</div>}
              </div>)}
          {busy && <div className="bubble ai">Thinking…</div>}
          <div ref={end} />
        </div>
        <form className="row" onSubmit={(e) => { e.preventDefault(); ask(q); }}>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ask about your codebase…" />
          <button className="btn primary" disabled={busy}>Send</button>
        </form>
      </div>
      <div className="card explain">
        <h3>Code Explanation</h3>
        {!active ? <p className="muted">Click an answer to see its explanation and cited code.</p> : <>
          <p>{active.explanation || active.answer}</p>
          {active.citations?.map((c, i) => (
            <div key={i} className="snippet"><b>{c.file}</b> <small>lines {c.start_line}–{c.end_line}</small><pre>{c.snippet}</pre></div>))}
        </>}
      </div>
    </div>
  );
}
