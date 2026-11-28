/** Brand mark (design system §"Brand assets"): a pink rounded square
 *  with ledger lines and a check, used with the PayableFix wordmark
 *  ("Fix" in pink). Never recoloured, never given a glow. */
export function BrandMark({ size = 22 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      aria-hidden="true"
      focusable="false"
    >
      <rect width="32" height="32" rx="7" fill="var(--pink)" />
      <path
        d="M8 11h10M8 16h6"
        stroke="#0a0a0c"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <path
        d="m14.5 21.5 3.5 3.5 7-9"
        stroke="#0a0a0c"
        strokeWidth="2.4"
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
