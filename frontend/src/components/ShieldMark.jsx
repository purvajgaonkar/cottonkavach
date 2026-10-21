import { useId } from "react";

// ShieldMark — the CottonKavach signature element.
// A gold-rimmed shield (protection) holding an open cotton boll with its
// bracts (the crop being protected). Reused as logo, loading motif, and
// section marker so the brand has one consistent, recognizable shape.
// tone="light" adds a cream outline so the mark stands out on dark headers.
export default function ShieldMark({ className = "h-8 w-8", tone = "dark", animate = false }) {
  const id = useId().replace(/:/g, "");
  return (
    <svg
      viewBox="0 0 64 64"
      className={`${className} ${animate ? "animate-boll" : ""}`}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={`${id}s`} x1="0" y1="0" x2="0.35" y2="1">
          <stop offset="0" stopColor="#2F7859" />
          <stop offset="0.55" stopColor="#1C4A37" />
          <stop offset="1" stopColor="#0F2A20" />
        </linearGradient>
        <radialGradient id={`${id}b`} cx="0.38" cy="0.3" r="0.75">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.7" stopColor="#FBF8F1" />
          <stop offset="1" stopColor="#E9E0CB" />
        </radialGradient>
      </defs>
      <path
        d="M32 2.5 58.5 11v18.5c0 17.5-11 27.5-26.5 32C16.5 57 5.5 47 5.5 29.5V11L32 2.5z"
        fill={`url(#${id}s)`}
        stroke={tone === "light" ? "#FBF8F1" : "none"}
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <path
        d="M32 7.2 54 14.3v15.2c0 14.6-9.1 23-22 26.9C19.1 52.5 10 44.1 10 29.5V14.3L32 7.2z"
        fill="none"
        stroke="#D9A441"
        strokeWidth="1.6"
        strokeLinejoin="round"
      />
      {/* Bracts and stem */}
      <path d="M32 44v6.5" stroke="#E3B24F" strokeWidth="2.4" strokeLinecap="round" />
      <path d="M32 45.5c-4.5-.4-9.5-2.8-12-7.5 4.6-.3 9 1.8 12 7.5z" fill="#E3B24F" />
      <path d="M32 45.5c4.5-.4 9.5-2.8 12-7.5-4.6-.3-9 1.8-12 7.5z" fill="#E3B24F" />
      <path d="M32 46c-1.6-3.3-1.6-6.6 0-9.5 1.6 2.9 1.6 6.2 0 9.5z" fill="#B9832A" />
      {/* Cotton boll: five fluffy lobes */}
      <g fill={`url(#${id}b)`}>
        <circle cx="32" cy="20.5" r="7.6" />
        <circle cx="23.8" cy="26.8" r="7.2" />
        <circle cx="40.2" cy="26.8" r="7.2" />
        <circle cx="26.6" cy="34.6" r="6.6" />
        <circle cx="37.4" cy="34.6" r="6.6" />
        <circle cx="32" cy="29" r="7" />
      </g>
      <path
        d="M32 22.5v13M27.5 29.5 32 32l4.5-2.5"
        stroke="#D8CDB3"
        strokeWidth="1"
        strokeLinecap="round"
        fill="none"
      />
    </svg>
  );
}
