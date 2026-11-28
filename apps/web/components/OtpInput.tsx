"use client";

import { useRef } from "react";

/** One-time-code input (design system §auth, .otp): six single-digit
 *  boxes with type-ahead focus, backspace navigation and paste
 *  support. The parent owns the joined code string. */
export function OtpInput({
  value,
  onChange,
  length = 6,
}: {
  value: string;
  onChange: (code: string) => void;
  length?: number;
}) {
  const refs = useRef<Array<HTMLInputElement | null>>([]);

  function setDigit(index: number, digit: string) {
    const chars = Array.from({ length }, (_, i) => value[i] ?? "");
    chars[index] = digit;
    const joined = chars.join("").replace(/\s/g, "");
    onChange(joined);
    if (digit && index < length - 1) {
      refs.current[index + 1]?.focus();
    }
  }

  return (
    <div className="otp">
      {Array.from({ length }, (_, i) => (
        <input
          key={i}
          ref={(el) => {
            refs.current[i] = el;
          }}
          inputMode="numeric"
          maxLength={1}
          aria-label={`Digit ${i + 1}`}
          autoComplete={i === 0 ? "one-time-code" : undefined}
          value={value[i] ?? ""}
          onChange={(e) => setDigit(i, e.target.value.replace(/\D/g, "").slice(-1))}
          onKeyDown={(e) => {
            if (e.key === "Backspace" && !value[i] && i > 0) {
              refs.current[i - 1]?.focus();
            }
            if (e.key === "ArrowLeft" && i > 0) refs.current[i - 1]?.focus();
            if (e.key === "ArrowRight" && i < length - 1) refs.current[i + 1]?.focus();
          }}
          onPaste={(e) => {
            e.preventDefault();
            const pasted = (e.clipboardData.getData("text") || "")
              .replace(/\D/g, "")
              .slice(0, length);
            onChange(pasted);
            refs.current[Math.min(pasted.length, length - 1)]?.focus();
          }}
        />
      ))}
    </div>
  );
}
