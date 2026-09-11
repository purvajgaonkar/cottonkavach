// ShieldMark — the KapasKavach signature element.
// A shield silhouette (protection) enclosing a cotton boll split into three
// lobes (the crop being protected). Reused as logo, loading motif, and
// section marker so the brand has one consistent, recognizable shape.
export default function ShieldMark({ className = "h-8 w-8", tone = "dark", animate = false }) {
  const fill = tone === "light" ? "#FBF8F1" : "#153A2B";
  const bollFill = tone === "light" ? "#153A2B" : "#FBF8F1";
  return (
    <svg
      viewBox="0 0 64 64"
      className={`${className} ${animate ? "animate-boll" : ""}`}
      aria-hidden="true"
    >
      <path
        d="M32 3 58 12v18c0 18-11 27-26 31C17 57 6 48 6 30V12L32 3z"
        fill={fill}
      />
      <circle cx="32" cy="27" r="9.5" fill={bollFill} />
      <circle cx="23.5" cy="34" r="6.8" fill={bollFill} />
      <circle cx="40.5" cy="34" r="6.8" fill={bollFill} />
    </svg>
  );
}
