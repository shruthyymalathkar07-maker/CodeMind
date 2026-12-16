import { useEffect, useState } from "react";
import { useOutletContext } from "react-router-dom";
import { api } from "../services/api.js";

const colors = ["#2a5d86", "#4fa3d1", "#8cc7e8", "#b9ddf2", "#d9edf8", "#6b8ba4"];
export default function Dashboard() {
  const { repo } = useOutletContext();
  const [d, setD] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { if (repo) api.dashboard(repo.id).then(setD).catch((e) => setErr(e.message)); }, [repo]);
  if (!repo) return <div className="page"><div className="card">Connect a repository first.</div></div>;
  if (err) return <div className="page"><div className="error">{err}</div></div>;
  if (!d) return <div className="page">Loading…</div>;
  let acc = 0;
  const stops = d.languages.map((l, i) => { const s = acc; acc += l.percent; return `${colors[i % 6]} ${s}% ${acc}%`; }).join(",");
  return (
    <div className="page">
      <h2>Code Analysis Dashboard</h2>
      <div className="grid4">
        <div className="card stat"><small>Files</small><b>{d.total_files}</b></div>
        <div className="card stat"><small>Languages</small><b>{d.languages.length}</b></div>
        <div className="card stat"><small>Folders</small><b>{d.total_folders}</b></div>
        <div className="card stat"><small>Index status</small><b>{d.index_status}</b></div>
      </div>
      <div className="split">
        <div className="card">
          <h3>Language mix</h3>
          <div className="donut" style={{ background: `conic-gradient(${stops})` }}><span>{d.total_files}<small>files</small></span></div>
          {d.languages.map((l, i) => <div key={l.name} className="legend"><i style={{ background: colors[i % 6] }} />{l.name}<b>{l.percent}%</b></div>)}
        </div>
        <div className="card">
          <h3>Largest top-level folders</h3>
          {d.top_dirs.map((t) => (
            <div key={t.name} className="barrow"><span>{t.name}</span><div><i style={{ width: `${(t.files / d.top_dirs[0].files) * 100}%` }} /></div><b>{t.files}</b></div>))}
        </div>
      </div>
    </div>
  );
}
