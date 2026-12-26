import { afterEach, it, expect, vi } from "vitest";
import {
  cleanup,
  render,
  screen,
  fireEvent,
  within,
} from "@testing-library/react";
import Accounting from "../app/(app)/research/accounting";
afterEach(cleanup);
const packet = {
  as_of: "2026-12-21",
  files: { sales: "line,qty\nA,15" },
  reports: {
    summary: [{ Currency: "PKR", Outstanding: "15000.00" }],
    billing: [
      { Line: "S1", Status: "Hold", Reason: "Missing contract" },
      { Line: "S2", Status: "Review", Reason: "Delivery backed" },
    ],
  },
};
it("filters holds, clears stale results and preserves the draft on rejection", async () => {
  const load = vi
    .fn()
    .mockResolvedValueOnce(packet)
    .mockRejectedValueOnce(new Error("PRIVATE"));
  render(<Accounting load={load} />);
  await screen.findByText("15000.00");
  fireEvent.click(screen.getByRole("button", { name: "Billing" }));
  expect(screen.getByText("S2")).toBeTruthy();
  fireEvent.click(screen.getByLabelText("Holds only"));
  expect(screen.queryByText("S2")).toBeNull();
  expect(screen.getByText("Missing contract")).toBeTruthy();
  const editor = screen.getByLabelText("Sales CSV");
  fireEvent.change(editor, { target: { value: "changed" } });
  expect(screen.queryByText("Missing contract")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Recalculate" }));
  expect((await screen.findByRole("alert")).textContent).not.toContain(
    "PRIVATE",
  );
  expect(load.mock.calls[1][0].files.sales).toBe("changed");
  expect(screen.getByDisplayValue("changed")).toBeTruthy();
});
it("retries a failed load and renders untrusted evidence as text", async () => {
  const load = vi
    .fn()
    .mockRejectedValueOnce(new Error("PRIVATE"))
    .mockResolvedValueOnce({
      ...packet,
      reports: { summary: [{ Currency: "<script>test</script>" }] },
    });
  render(<Accounting load={load} />);
  await screen.findByRole("alert");
  fireEvent.click(screen.getByRole("button", { name: "Retry sample" }));
  expect(
    within(await screen.findByRole("table")).getByText("<script>test</script>"),
  ).toBeTruthy();
  expect(
    screen.queryByRole("button", {
      name: /issue invoice|send reminder|post journal/i,
    }),
  ).toBeNull();
});

it("displays a recoverable export failure without exposing exception text", async () => {
  const load = vi.fn().mockResolvedValue(packet);
  const download = vi.fn().mockRejectedValue(new Error("PRIVATE"));
  render(<Accounting load={load} download={download} />);
  await screen.findByText("15000.00");
  fireEvent.click(screen.getByRole("button", { name: "Billing" }));
  fireEvent.click(screen.getByRole("button", { name: "Download Excel" }));
  expect((await screen.findByRole("alert")).textContent).not.toContain(
    "PRIVATE",
  );
  expect(download).toHaveBeenCalledWith(
    { as_of: packet.as_of, files: packet.files },
    "billing",
    "xlsx",
  );
  expect(screen.getByText("S2")).toBeTruthy();
});
