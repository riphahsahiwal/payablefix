/** Loading skeleton matching the final layout (DESIGN.md §11).
 *  role="status" is required: axe flags aria-prohibited-attr when
 *  aria-label sits on a role-less div, and the status role also lets
 *  screen readers announce the loading state once. */
export function LoadingSkeleton({ lines = 4 }: { lines?: number }) {
  return (
    <div role="status" aria-busy="true" aria-label="Loading">
      {Array.from({ length: lines }, (_, i) => (
        <div
          key={i}
          className="skeleton"
          style={{ width: `${100 - i * 12}%` }}
        />
      ))}
    </div>
  );
}
