import { useEffect, useRef } from "react";

/**
 * Row of single-digit boxes (PIN or SMS code): typing moves to the next box,
 * Backspace goes back, pasting fills them all. `value` is the digit string.
 */
export default function DigitInput({ length, value, onChange, masked = false, autoFocus = false, label }) {
  const inputs = useRef([]);
  const digits = Array.from({ length }, (_, i) => value[i] ?? "");

  useEffect(() => {
    if (autoFocus) inputs.current[0]?.focus();
  }, [autoFocus]);

  function setAt(i, digit) {
    const next = [...digits];
    next[i] = digit;
    onChange(next.join("").slice(0, length));
  }

  return (
    <div className="flex justify-center gap-3" role="group" aria-label={label}>
      {digits.map((d, i) => (
        <input
          key={i}
          ref={(el) => (inputs.current[i] = el)}
          value={d}
          type={masked ? "password" : "text"}
          inputMode="numeric"
          autoComplete={i === 0 ? "one-time-code" : "off"}
          maxLength={1}
          aria-label={`${label} ${i + 1}`}
          onChange={(e) => {
            const v = e.target.value.replace(/\D/g, "").slice(-1);
            setAt(i, v);
            if (v && i < length - 1) inputs.current[i + 1]?.focus();
          }}
          onKeyDown={(e) => {
            if (e.key === "Backspace" && !d && i > 0) inputs.current[i - 1]?.focus();
          }}
          onPaste={(e) => {
            const pasted = e.clipboardData.getData("text").replace(/\D/g, "").slice(0, length);
            if (!pasted) return;
            e.preventDefault();
            onChange(pasted);
            inputs.current[Math.min(pasted.length, length) - 1]?.focus();
          }}
          className="h-16 w-14 rounded-xl2 border-2 border-shield-100 bg-cotton-50 text-center text-3xl font-bold text-shield-950 outline-none transition focus:border-shield-700 focus:shadow-soft"
        />
      ))}
    </div>
  );
}
