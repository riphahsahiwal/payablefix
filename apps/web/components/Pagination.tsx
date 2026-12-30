"use client";

import { useState } from "react";

/** Keep opaque forward cursors, including the implicit first page, in order. */
export function usePages() {
  const [path, setPath] = useState<string[]>([]);
  return {
    cursor: path.at(-1),
    number: path.length + 1,
    reset: () => setPath([]),
    previous: () => setPath(path.slice(0, -1)),
    next: (cursor: string) => setPath([...path, cursor]),
  };
}

export function Pagination({
  pages,
  next,
}: {
  pages: ReturnType<typeof usePages>;
  next?: string | null;
}) {
  if (!next && pages.number === 1) return null;
  return (
    <nav className="pagination" aria-label="Result pages">
      <button
        type="button"
        className="button button-secondary"
        disabled={pages.number === 1}
        onClick={pages.previous}
      >
        Previous
      </button>
      <span role="status">Page {pages.number}</span>
      <button
        type="button"
        className="button button-secondary"
        disabled={!next}
        onClick={() => next && pages.next(next)}
      >
        Next
      </button>
    </nav>
  );
}
