import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api.js";
import { useAuth } from "../hooks/useAuth.jsx";
import Logo from "../components/Logo.jsx";
import AuthLayout from "../components/AuthLayout.jsx";

export default function CreateAccount() {
  const { login } = useAuth();
  const [owner, setOwner] = useState(null);      // null = loading, "error" = failed to check
  const [step, setStep] = useState("code");      // code -> edit -> done (only when owner exists)
  const [f, setF] = useState({ u: "", p: "", p2: "", code: "" });
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const loadStatus = () => {
    setErr("");
    setOwner(null);
    api.setupStatus().then((r) => setOwner(r.owner_exists)).catch((e) => { setErr(e.message); setOwner("error"); });
  };
  useEffect(() => { loadStatus(); }, []);

  const run = (fn) => async (e) => {
    e.preventDefault(); setErr(""); setBusy(true);
    try { await fn(); } catch (x) { setErr(x.message); } finally { setBusy(false); }
  };
  const create = run(async () => {
    if (f.p !== f.p2) throw new Error("Passwords do not match");
    await api.setup(f.u.trim(), f.p, f.code);
    await login(f.u.trim(), f.p);
  });
  const verify = run(async () => { await api.verifyCode(f.code); setStep("edit"); setF({ ...f, u: "", p: "", p2: "" }); });
  const update = run(async () => {
    if (!f.u && !f.p) throw new Error("Enter a new username or a new password");
    if (f.p !== f.p2) throw new Error("Passwords do not match");
    await api.ownerUpdate(f.code, f.u.trim(), f.p);
    setStep("done");
  });

  return (
    <AuthLayout>
      <div className="card login">
        <Logo size={64} />
        {owner === null && <p className="muted">Loading…</p>}

        {owner === "error" && (
          <>
            <h2>Connection error</h2>
            <div className="error">{err || "Could not reach server."}</div>
            <button type="button" className="btn primary" onClick={loadStatus}>Retry</button>
          </>
        )}

        {owner === false && (
          <form onSubmit={create}>
            <h2>Create account</h2>
            <p className="muted">Set up the owner login. Keep the secret code safe — it is needed to change these details later.</p>
            <label>Username<input value={f.u} onChange={set("u")} required minLength={3} autoFocus /></label>
            <label>Password<input type="password" value={f.p} onChange={set("p")} required minLength={6} /></label>
            <label>Confirm password<input type="password" value={f.p2} onChange={set("p2")} required /></label>
            <label>Secret code<input type="password" value={f.code} onChange={set("code")} required minLength={4} /></label>
            {err && <div className="error">{err}</div>}
            <button className="btn primary" disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
          </form>
        )}

        {owner === true && step === "code" && (
          <form onSubmit={verify}>
            <h2>Enter secret code</h2>
            <p className="muted">Enter the secret code to change the account username or password.</p>
            <label>Secret code<input type="password" value={f.code} onChange={set("code")} required autoFocus /></label>
            {err && <div className="error">{err}</div>}
            <button className="btn primary" disabled={busy}>{busy ? "Checking…" : "Continue"}</button>
          </form>
        )}

        {owner === true && step === "edit" && (
          <form onSubmit={update}>
            <h2>Change login details</h2>
            <p className="muted">Fill only what you want to change.</p>
            <label>New username<input value={f.u} onChange={set("u")} /></label>
            <label>New password<input type="password" value={f.p} onChange={set("p")} minLength={6} /></label>
            <label>Confirm new password<input type="password" value={f.p2} onChange={set("p2")} /></label>
            {err && <div className="error">{err}</div>}
            <button className="btn primary" disabled={busy}>{busy ? "Saving…" : "Save changes"}</button>
          </form>
        )}

        {owner === true && step === "done" && <><h2>Updated ✅</h2><p className="muted">Your login details were changed.</p></>}
        <small className="muted"><Link to="/login">← Back to login</Link></small>
      </div>
    </AuthLayout>
  );
}
