import { NavLink } from "react-router-dom";
import Logo from "./Logo.jsx";
import { useAuth } from "../hooks/useAuth.jsx";
const items = [
  ["repository", "Repository", "🔗"], ["explorer", "File Explorer", "📁"], ["chat", "AI Chat", "💬"],
  ["search", "Search & Citations", "🔎"], ["dashboard", "Analysis Dashboard", "📊"],
];
export default function Sidebar() {
  const { user, logout } = useAuth();
  return (
    <aside className="sidebar">
      <div className="brand"><Logo size={34} /><b>CodeMind</b></div>
      <nav>
        {items.map(([to, label, icon]) => (
          <NavLink key={to} to={`/app/${to}`} className={({ isActive }) => (isActive ? "nav active" : "nav")}>
            <span>{icon}</span>{label}
          </NavLink>
        ))}
      </nav>
      <div className="user">
        <div><b>{user?.username}</b><small>{user?.is_admin ? "Admin" : "Staff"}</small></div>
        <button className="btn ghost" onClick={logout}>Logout</button>
      </div>
    </aside>
  );
}
