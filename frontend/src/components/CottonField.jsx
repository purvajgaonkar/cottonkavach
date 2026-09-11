// A layered, illustrated cotton field used in the hero and problem section.
// Built as SVG (not a stock photo) so it's crisp on every screen, loads
// instantly on slow rural connections, and matches the brand palette exactly.
export default function CottonField({ className = "" }) {
  return (
    <svg viewBox="0 0 640 480" className={className} xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#F3EDDF" />
          <stop offset="100%" stopColor="#FBF8F1" />
        </linearGradient>
        <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2F7859" />
          <stop offset="100%" stopColor="#1C4A37" />
        </linearGradient>
      </defs>
      <rect width="640" height="480" fill="url(#sky)" />
      <circle cx="530" cy="90" r="46" fill="#E3B24F" opacity="0.85" />
      <path d="M0 300 C 120 260, 220 270, 320 300 C 420 330, 520 260, 640 290 L640 480 L0 480 Z" fill="url(#ground)" />

      {/* row of cotton plants */}
      {Array.from({ length: 9 }).map((_, i) => {
        const x = 40 + i * 68;
        const y = 340 + (i % 3) * 12;
        return (
          <g key={i} transform={`translate(${x} ${y})`}>
            <line x1="0" y1="0" x2="0" y2="60" stroke="#4E301A" strokeWidth="4" strokeLinecap="round" />
            <line x1="0" y1="20" x2="-16" y2="8" stroke="#256048" strokeWidth="4" strokeLinecap="round" />
            <line x1="0" y1="32" x2="18" y2="20" stroke="#256048" strokeWidth="4" strokeLinecap="round" />
            <g transform="translate(0 -4)">
              <circle cx="0" cy="0" r="11" fill="#FFFEFB" />
              <circle cx="-9" cy="7" r="8" fill="#FFFEFB" />
              <circle cx="9" cy="7" r="8" fill="#FFFEFB" />
            </g>
          </g>
        );
      })}
    </svg>
  );
}
