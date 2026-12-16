import { useEffect, useState } from "react";
import { useNavigate, useOutletContext } from "react-router-dom";
import { api } from "../services/api.js";

export default function Repository() {
  const { repo, setRepo } = useOutletContext();
  const [url, setUrl] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [info, setInfo] = useState(null);
  const nav = useNavigate();

  // While indexing, poll the backend every 2.5s so the page shows live progress.
  useEffect(() => {
    if (!repo) return;
    setInfo(null);
    let stop = false, timer;
    const tick = async () => {
      try {
        const s = await api.indexStatus(repo.id);
        if (stop) return;
        setInfo(s);
        if (s.status !== repo.index_status) setRepo({ ...repo, index_status: s.status });
        if (s.status === "indexing") timer = setTimeout(tick, 2500);
      } catch { /* ignore */ }
    };
    tick();
    return () => { stop = true; clearTimeout(timer); };
  }, [repo?.id, repo?.index_status]); // eslint-disable-line

  const connect = async (e) => {
    e.preventDefault(); setErr(""); setBusy(true);
    try { setRepo(await api.connectRepo(url.trim())); setUrl(""); } catch (x) { setErr(x.message); } finally { setBusy(false); }
  };
  const reindex = async () => { setErr(""); try { setRepo(await api.reindex(repo.id)); } catch (x) { setErr(x.message); } };
  const st = repo?.index_status;

  return (
    <div className="page">
      <h2>Repository Connection</h2>
      <form className="card" onSubmit={connect}>
        <label>GitHub repository<input placeholder="https://github.com/company-org/project-app  or  owner/repo" value={url} onChange={(e) => setUrl(e.target.value)} required /></label>
        {err && <div className="error">{err}</div>}
        <button className="btn primary" disabled={busy}>{busy ? "Connecting…" : "Connect repository"}</button>
      </form>
      {repo && (
        <div className="card ok">
          <b>✅ Connected: {repo.full_name}</b>
          <p className="muted">Branch: {repo.branch}</p>
          <p><span className={`status ${st}`}>{st === "ready" ? "Ready" : st === "indexing" ? "Indexing…" : st === "failed" ? "Failed" : "Not indexed"}</span></p>
          {st === "indexing" && <p className="muted">{info?.stage || "Starting…"} {info?.files ? `· ${info.files} files` : ""} {info?.chunks ? `· ${info.chunks} code sections` : ""}<br />The first time can take a few minutes because the AI models download once.</p>}
          {st === "ready" && info && <p className="muted">Read {info.files} files into {info.chunks} searchable code sections. You can now use AI Chat and Search.</p>}
          {st === "failed" && <div className="error">{info?.error || "Indexing failed. Check the backend terminal."}</div>}
          <div className="row">
            <button className="btn primary" onClick={() => nav("/app/chat")} disabled={st !== "ready"}>Ask CodeMind</button>
            <button className="btn" onClick={() => nav("/app/explorer")}>Open file explorer</button>
            {st !== "indexing" && <button className="btn" onClick={reindex}>{st === "ready" ? "Re-index" : "Index now"}</button>}
          </div>
        </div>
      )}
    </div>
  );
}
