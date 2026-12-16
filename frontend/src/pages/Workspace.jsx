import { useEffect, useState } from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "../components/Sidebar.jsx";
import { api } from "../services/api.js";

// Each browser remembers ITS OWN selected repository, so one employee switching repos never changes another's view.
export default function Workspace() {
  const [repos, setRepos] = useState([]);
  const [selId, setSelId] = useState(() => Number(localStorage.getItem("cm_repo")) || null);
  useEffect(() => { api.repos().then(setRepos).catch(() => setRepos([])); }, []);

  const repo = repos.find((r) => r.id === selId) || repos[0] || null;
  const selectRepo = (id) => { localStorage.setItem("cm_repo", String(id)); setSelId(id); };
  const setRepo = (r) => {                       // add a new repo or update one in place
    setRepos((prev) => (prev.some((x) => x.id === r.id) ? prev.map((x) => (x.id === r.id ? r : x)) : [r, ...prev]));
    selectRepo(r.id);
  };
  return (
    <div className="app">
      <Sidebar />
      <section className="content">
        <div className="topbar">
          {repo ? (
            <div className="row">
              <span className="pill">🔗</span>
              <select className="repo-select" value={repo.id} onChange={(e) => selectRepo(Number(e.target.value))}>
                {repos.map((r) => <option key={r.id} value={r.id}>{r.full_name} · {r.branch}{r.index_status !== "ready" ? ` (${r.index_status})` : ""}</option>)}
              </select>
            </div>
          ) : <span className="pill warn">No repository connected</span>}
        </div>
        <Outlet context={{ repo, setRepo, repos, selectRepo }} />
      </section>
    </div>
  );
}
