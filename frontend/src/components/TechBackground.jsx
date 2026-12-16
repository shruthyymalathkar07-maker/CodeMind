// Faint grey tech-icon pattern that drifts very slowly. Pure SVG, no assets.
const ICONS = {
  code: <><polyline points="8 6 2 12 8 18"/><polyline points="16 6 22 12 16 18"/><line x1="14" y1="4" x2="10" y2="20"/></>,
  terminal: <><rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="6 10 9 12.5 6 15"/><line x1="12" y1="15" x2="17" y2="15"/></>,
  db: <><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></>,
  git: <><circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="9" r="2.2"/><path d="M6 7.2v9.6"/><path d="M18 11.2c0 3-3 4.5-12 5.6"/></>,
  braces: <><path d="M9 4c-3 0-3 2-3 4s-1 4-3 4c2 0 3 2 3 4s0 4 3 4"/><path d="M15 4c3 0 3 2 3 4s1 4 3 4c-2 0-3 2-3 4s0 4-3 4"/></>,
  cpu: <><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></>,
  cloud: <path d="M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 9.5a4.2 4.2 0 0 1-.5 8.5z"/>,
  lock: <><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></>,
  server: <><rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01"/></>,
  bug: <><rect x="8" y="8" width="8" height="11" rx="4"/><path d="M12 8V5M9 5l1.5 2M15 5l-1.5 2M4 12h4M16 12h4M5 19l3-2M19 19l-3-2"/></>,
  file: <><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M10 13l-2 2 2 2M14 13l2 2-2 2"/></>,
  search: <><circle cx="11" cy="11" r="6.5"/><line x1="16" y1="16" x2="21" y2="21"/></>,
};
// [icon, x, y, rotation, scale] inside a 360x300 tile
const TILE = [["code",20,20,-8,1.8],["db",150,10,6,1.7],["git",270,30,10,1.7],["terminal",80,110,-6,1.9],["cpu",210,120,8,1.8],
  ["cloud",310,140,-6,1.6],["lock",20,210,6,1.6],["braces",130,215,-10,1.7],["bug",235,225,10,1.6],["server",305,235,-4,1.5],["file",60,160,0,0],["search",185,60,0,0]]
  .filter((t) => t[4]);
export default function TechBackground() {
  return (
    <div className="techbg" aria-hidden="true">
      <svg width="100%" height="100%">
        <defs>
          <pattern id="tech" width="360" height="300" patternUnits="userSpaceOnUse">
            <g fill="none" stroke="#7d8287" strokeWidth="1.15" strokeLinecap="round" strokeLinejoin="round">
              {TILE.map(([k, x, y, r, s], i) => (
                <g key={i} transform={`translate(${x} ${y}) rotate(${r} 12 12) scale(${s})`}>{ICONS[k]}</g>
              ))}
            </g>
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#tech)" />
      </svg>
    </div>
  );
}
