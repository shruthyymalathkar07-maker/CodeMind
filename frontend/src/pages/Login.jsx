import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../hooks/useAuth.jsx";
import Logo from "../components/Logo.jsx";
import AuthLayout from "../components/AuthLayout.jsx";

export default function Login() {
  const { login } = useAuth();
  const [u, setU] = useState("");
  const [p, setP] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault(); setErr(""); setBusy(true);
    try { await login(u.trim(), p); } catch (x) { setErr(x.message); } finally { setBusy(false); }
  };
  const demoLogin = async () => {
    setU("demo"); setP("demo123"); setErr(""); setBusy(true);
    try { await login("demo", "demo123"); } catch (x) { setErr(x.message); } finally { setBusy(false); }
  };
  return (
    <AuthLayout>
      <form className="card login" onSubmit={submit}>
        <Logo size={72} />
        <h2>CodeMind</h2>
        <p className="muted">Sign in to continue.</p>
        <label>Username<input value={u} onChange={(e) => setU(e.target.value)} autoFocus required /></label>
        <label>Password<input type="password" value={p} onChange={(e) => setP(e.target.value)} required /></label>
        {err && <div className="error">{err}</div>}
        <button className="btn primary" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
        <button type="button" className="btn ghost" disabled={busy} onClick={demoLogin}>
          Try Demo Account (demo / demo123)
        </button>
        <small className="muted">First-time owner? <Link to="/create-account">Create account</Link></small>
      </form>
    </AuthLayout>
  );
}
