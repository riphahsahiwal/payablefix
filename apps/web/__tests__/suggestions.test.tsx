import { afterEach, it, expect, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import Suggestions from "../app/(app)/research/suggestions";
afterEach(cleanup);
it("keeps independent blockers and drafts a versioned label", () => {
  const draft = vi.fn();
  render(
    <Suggestions flags={["QUANTITY", "DUPLICATE"]} version={3} draft={draft} />,
  );
  fireEvent.click(
    screen.getByRole("button", { name: "Preview receipt reference" }),
  );
  expect(screen.getByRole("status").textContent).toContain("Duplicate review");
  expect(screen.getByRole("status").textContent).toContain("No amounts change");
  fireEvent.click(screen.getAllByText("Helpful")[0]);
  expect(draft).toHaveBeenCalledWith("v3 DUPLICATE · helpful");
});
it("abstains from unknown flags", () => {
  render(<Suggestions flags={["NEW"]} version={1} draft={vi.fn()} />);
  expect(screen.queryByRole("button")).toBeNull();
});
