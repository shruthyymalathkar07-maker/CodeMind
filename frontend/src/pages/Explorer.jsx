import { useEffect, useMemo, useState } from "react";
import { useNavigate, useOutletContext } from "react-router-dom";
import { api } from "../services/api.js";

function buildTree(files) {
  const root = {};
  files.forEach(({ path }) => {
    path.split("/").reduce((n, part, i, a) => (n[part] ??= i === a.length - 1 ? null : {}), root);
  });
  return root;
}
function Node({ name, node, path, onPick, active }) {
  const [open, setOpen] = useState(false);
  if (node === null)
    return <div className={`file ${active === path ? "sel" : ""}`} onClick={() => onPick(path)}>📄 {name}</div>;
  return (
    <div>
      <div className="folder" onClick={() => setOpen(!open)}>{open ? "📂" : "📁"} {name}</div>
      {open && <div className="indent">
        {Object.entries(node).sort(([, a], [, b]) => (a === null) - (b === null)).map(([n, c]) =>
          <Node key={n} name={n} node={c} path={`${path}/${n}`} onPick={onPick} active={active} />)}
      </div>}
    </div>
  );
}
export default function Explorer() {
  const { repo } = useOutletContext();
  const nav = useNavigate();
  const [files, setFiles] = useState([]);
  const [sel, setSel] = useState(null);
  const [code, setCode] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => { if (repo) api.tree(repo.id).then((r) => setFiles(r.files)).catch((e) => setErr(e.message)); }, [repo]);
  const tree = useMemo(() => buildTree(files), [files]);
  const pick = async (p) => {
    setSel(p); setCode("Loading…");
    try { setCode((await api.file(repo.id, p)).content); } catch (e) { setCode(e.message); }
  };
  if (!repo) return <div className="page"><div className="card">Connect a repository first.</div></div>;
  return (
    <div className="page split">
      <div className="card tree">
        <h3>Repository File Explorer</h3>
        {err && <div className="error">{err}</div>}
        {Object.entries(tree).sort(([, a], [, b]) => (a === null) - (b === null)).map(([n, c]) =>
          <Node key={n} name={n} node={c} path={n} onPick={pick} active={sel} />)}
      </div>
      <div className="card viewer">
        <div className="row between">
          <h3>{sel || "Select a file"}</h3>
          {sel && <button className="btn primary" onClick={() => nav("/app/chat", { state: { q: `Explain the file ${sel}` } })}>Explain this file</button>}
        </div>
        <pre>{code.split("\n").map((l, i) => <div key={i}><i>{i + 1}</i>{l}</div>)}</pre>
      </div>
    </div>
  );
}
