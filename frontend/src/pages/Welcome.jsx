import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

const ENDING_START = 13.0; // seconds: where the energy swirl -> CodeMind logo begins in the video

export default function Welcome() {
  const v = useRef();
  const nav = useNavigate();
  const [muted, setMuted] = useState(true);
  const [skipped, setSkipped] = useState(false);
  const [ended, setEnded] = useState(false);

  // Skip = jump to the real ending of the video (swirl -> CodeMind logo) and let it play out.
  const skip = () => {
    const el = v.current;
    if (el.currentTime < ENDING_START) el.currentTime = ENDING_START;
    el.play();
    setSkipped(true);
  };
  const onEnded = () => setEnded(true);
  useEffect(() => {
    if (!ended) return;
    const t = setTimeout(() => nav("/login"), 2500); // hold on the final logo frame, then go to login
    return () => clearTimeout(t);
  }, [ended, nav]);

  return (
    <div className="fullvideo">
      <video ref={v} src="/codemind-intro.mp4" autoPlay muted playsInline onEnded={onEnded} />
      <div className="fv-shade" />
      {!skipped && !ended && <button className="fv-btn skip" onClick={skip}>Skip ⏭</button>}
      <button className="fv-btn sound" onClick={() => { v.current.muted = !v.current.muted; setMuted(v.current.muted); }}>
        {muted ? "🔇 Unmute" : "🔊 Sound on"}
      </button>
      {ended && <button className="fv-btn cont" onClick={() => nav("/login")}>Continue to login →</button>}
    </div>
  );
}
