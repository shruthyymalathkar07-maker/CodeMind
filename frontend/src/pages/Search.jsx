import { useState } from "react";
import { useOutletContext } from "react-router-dom";
import { api } from "../services/api.js";

export default function Search() {
  const { repo } = useOutletContext();
  const [q, setQ] = useState("");
  const [res, setRes] = useState(null);
  const [err, setErr] = useState("");
  const go = async (e) => {
    e.preventDefault(); setErr("");
    try { setRes((await api.search(repo.id, q)).results); } catch (x) { setErr(x.message); }
  };
  if (!repo) return <div className="page"><div className="card">Connect a repository first.</div></div>;
  return (
    <div className="page">
      <h2>Search Results & Citations</h2>
      <form className="row" onSubmit={go}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search functions, identifiers, concepts…" />
        <button className="btn primary">Search</button>
      </form>
      {err && <div className="error">{err}</div>}
      {res?.length === 0 && <p className="muted">No results.</p>}
      {res?.map((r, i) => (
        <div className="card" key={i}>
          <div className="row between"><b>{r.file}</b><small>lines {r.start_line}–{r.end_line} · score {r.score}</small></div>
          <pre className="snip">{r.snippet}</pre>
        </div>))}
    </div>
  );
}
