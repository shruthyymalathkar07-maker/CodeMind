import { useMemo } from "react";
import TechBackground from "./TechBackground.jsx";

// d = stagger delay. Boxes rise from behind the card, then scatter to its left and right.
const feats = [
  { i: "💬", t: "Ask in plain English", d: "“How does authentication work?” — answers grounded in your code.", sx: -1, sy: -1, fx: -340, fy: -300, rot: -5, dl: 0 },
  { i: "🕸️", t: "Trace dependencies", d: "See which functions depend on which, instantly.", sx: -1, sy: 1, fx: -113, fy: -300, rot: 4, dl: 0.12 },
  { i: "📎", t: "Cited answers", d: "Every explanation links back to the exact files and lines.", sx: 1, sy: -1, fx: 113, fy: -300, rot: 5, dl: 0.24 },
  { i: "⚡", t: "Onboard faster", d: "No more reading 500 files by hand.", sx: 1, sy: 1, fx: 340, fy: -300, rot: -4, dl: 0.36 },
];

export default function AuthLayout({ children }) {
  const shards = useMemo(() => Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2 + Math.random() * 0.4, d = 180 + Math.random() * 260;
    return { dx: Math.cos(a) * d, dy: Math.sin(a) * d * 0.55 - 120, r: Math.random() * 400 - 200, w: 10 + Math.random() * 18, h: 10 + Math.random() * 18 };
  }), []);
  return (
    <div className="auth-stage">
      <TechBackground />
      <div className="auth-glow" />
      <div className="shards">
        {shards.map((s, i) => <i key={i} style={{ "--dx": `${s.dx}px`, "--dy": `${s.dy}px`, "--r": `${s.r}deg`, width: s.w, height: s.h }} />)}
      </div>
      {feats.map((f) => (
        <div key={f.t} className="fbox" style={{
          "--sx": f.sx, "--sy": f.sy, "--fx": `${f.fx}px`, "--fy": `${f.fy}px`, "--rot": `${f.rot}deg`, animationDelay: `${0.3 + f.dl}s`,
        }}>
          <div className="fin" style={{ animationDelay: `${2.6 + f.dl}s` }}><span>{f.i}</span><b>{f.t}</b><small>{f.d}</small></div>
        </div>
      ))}
      <div className="auth-card-wrap">{children}</div>
    </div>
  );
}
