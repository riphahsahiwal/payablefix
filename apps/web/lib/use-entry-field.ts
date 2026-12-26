"use client";

import { useLayoutEffect, useRef, useState } from "react";

/**
 * React keeps edits made to server-rendered inputs while scripts load.
 * Adopt that value before the first update can overwrite it with "".
 * Nothing leaves the input's component or persists across navigation.
 */
export function useEntryField() {
  const [value, setValue] = useState("");
  const input = useRef<HTMLInputElement>(null);
  useLayoutEffect(() => {
    const initial = input.current?.value;
    if (initial) setValue(initial);
  }, []);
  return [value, setValue, input] as const;
}
