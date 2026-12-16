// Animated brain + </> mark (SVG). Set animate={false} for a static logo.
export default function Logo({ size = 64, animate = false }) {
  const c = animate ? "draw" : "";
  return (
    <svg width={size} height={size * 0.92} viewBox="0 0 120 110" fill="none" stroke="#2a5d86" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">
      <path className={c} pathLength="1" d="M60 18C42 2 12 16 16 46C2 58 10 84 30 88C36 104 58 104 60 90C62 104 84 104 90 88C110 84 118 58 104 46C108 16 78 2 60 18Z" />
      <path className={c} pathLength="1" d="M60 18V90" strokeWidth="2.5" opacity=".6" />
      <path className={`${c} d2`} pathLength="1" d="M46 44L32 58L46 72M74 44L88 58L74 72" />
      <path className={`${c} d2`} pathLength="1" d="M66 42L54 74" />
      {[[30,30],[92,32],[20,66],[100,68],[60,100]].map(([x,y],i)=>(
        <circle key={i} className={animate?"pop":""} style={{animationDelay:`${1.1+i*0.12}s`}} cx={x} cy={y} r="4" fill="#4fa3d1" stroke="none"/>
      ))}
    </svg>
  );
}
