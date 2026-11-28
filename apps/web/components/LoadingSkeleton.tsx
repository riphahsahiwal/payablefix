/** Loading skeleton matching the final layout (DESIGN.md §11).
 * role="status" makes the aria-label legal: axe aria-prohibited-attr
 * forbids aria-label on a role-less div. A status live region also
 * announces "Loading" while content loads, matching the pre-fix intent
 * (and the unit test asserting getByLabelText("Loading")). */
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
