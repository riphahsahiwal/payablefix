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
    expect.any(AbortSignal),
  );
  expect(screen.getByText("S2")).toBeTruthy();
});

it("explains customer aging and filters review signals", async () => {
  const reports = {
    ...packet.reports,
    aging: [
      { Customer: "C9", Currency: "PKR", "On hold": "50.00", Status: "Hold" },
    ],
    signals: [
      { Reference: "B", Currency: "PKR", Status: "Review" },
      { Reference: "X", Currency: "PKR", Status: "Hold" },
    ],
  };
  render(<Accounting load={async () => ({ ...packet, reports })} />);
  fireEvent.click(
    await screen.findByRole("button", { name: "Customer aging" }),
  );
  expect(screen.getByText("C9")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Review signals" }));
  fireEvent.click(screen.getByLabelText("Holds only"));
  expect(screen.queryByText("B")).toBeNull();
  expect(screen.getByText("X")).toBeTruthy();
});

it("keeps exposure totals separate by currency", async () => {
  const reports = {
    ...packet.reports,
    exposure: [
      { Currency: "PKR", Open: "2100.00", Status: "Hold" },
      { Currency: "USD", Open: "12.00", Status: "Review" },
    ],
  };
  render(<Accounting load={async () => ({ ...packet, reports })} />);
  fireEvent.click(
    await screen.findByRole("button", { name: "Credit exposure" }),
  );
  fireEvent.change(screen.getByLabelText("Currency"), {
    target: { value: "PKR" },
  });
  expect(screen.queryByText("12.00")).toBeNull();
  expect(screen.getByText("2100.00")).toBeTruthy();
});

it("clears report filters without dropping the current report", async () => {
  render(<Accounting load={async () => packet} />);
  fireEvent.click(await screen.findByRole("button", { name: "Billing" }));
  fireEvent.click(screen.getByLabelText("Holds only"));
  fireEvent.change(screen.getByLabelText("Find a row"), {
    target: { value: "nothing" },
  });
  expect(screen.getByText("No rows match these filters.")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));
  expect(screen.getByText("S2")).toBeTruthy();
  expect(screen.getByText("S1")).toBeTruthy();
});

it("finds Urdu and Latin amounts and restores focus when clearing", async () => {
  const reports = {
    ...packet.reports,
    language: [{ Currency: "PKR", Original: "۱۲٬۳۴۵٫۶۷", Label: "کل رقم" }],
  };
  render(<Accounting load={async () => ({ ...packet, reports })} />);
  fireEvent.click(
    await screen.findByRole("button", { name: "Language and FX" }),
  );
  const find = screen.getByLabelText("Find a row");
  for (const query of [
    "12345.67",
    "١٢٣٤٥٫٦٧",
    "12,345.67",
    "\u200f۱۲\u202f۳۴۵٫۶۷\u200e",
    "１２\u00a0３４５.６７",
  ]) {
    fireEvent.change(find, { target: { value: query } });
    expect(screen.getByText("کل رقم").getAttribute("lang")).toBe("ur");
  }
  fireEvent.change(screen.getByLabelText("Currency"), {
    target: { value: "PKR" },
  });
  fireEvent.keyDown(find, { key: "Escape" });
  expect((find as HTMLInputElement).value).toBe("");
  expect((screen.getByLabelText("Currency") as HTMLSelectElement).value).toBe(
    "PKR",
  );
  fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));
  expect(document.activeElement).toBe(find);
});

it("shows the reconciliation and never offers an empty report download", async () => {
  const load = vi.fn().mockResolvedValue({
    ...packet,
    reports: {
      ...packet.reports,
      reconciliation: [
        { Currency: "PKR", Status: "Hold", "Cash difference": "12.50" },
      ],
      scans: [],
    },
  });
  render(<Accounting load={load} download={vi.fn()} />);
  await screen.findByText("15000.00");
  fireEvent.click(screen.getByRole("button", { name: "Reconciliation" }));
  expect(screen.getByText("12.50")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Scan review" }));
  expect(screen.getByText(/no source rows/i)).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Download Excel" })).toBeNull();
});
it("cancels a pending export when its input or selected report changes", async () => {
  const download = vi
    .fn()
    .mockImplementation(() => new Promise<void>(() => {}));
  render(<Accounting load={async () => packet} download={download} />);
  await screen.findByText("15000.00");
  fireEvent.click(screen.getByRole("button", { name: "Download PDF" }));
  fireEvent.click(screen.getByRole("button", { name: "Billing" }));
  expect(download.mock.calls[0][3]?.aborted).toBe(true);
  fireEvent.click(screen.getByRole("button", { name: "Download Excel" }));
  fireEvent.change(screen.getByLabelText("Sales CSV"), {
    target: { value: "x" },
  });
  expect(download.mock.calls[1][3]?.aborted).toBe(true);
});

it("pages long reports, searches the full report and resets page on each filter", async () => {
  const lines = Array.from({ length: 125 }, (_, index) => ({
    Line: "REF-" + (index + 1),
    Currency: index === 124 ? "USD" : "PKR",
    Status: index === 124 ? "Hold" : "Review",
  }));
  const reports = { ...packet.reports, billing: lines };
  render(<Accounting load={async () => ({ ...packet, reports })} />);
  const press = (name: string) =>
    fireEvent.click(screen.getByRole("button", { name }));
  await screen.findByRole("table");
  press("Billing");
  const grid = screen.getByRole("table");
  expect(within(grid).getAllByRole("row")).toHaveLength(51);
  expect(screen.queryByText("REF-125")).toBeNull();
  expect(screen.getByRole("status").textContent).toContain(
    "1 hold on other pages",
  );
  press("Go to first hold");
  expect(screen.getByText("REF-125")).toBeTruthy();
  expect(document.activeElement?.getAttribute("aria-label")).toBe(
    "Billing results",
  );
  expect(screen.queryByRole("button", { name: "Go to first hold" })).toBeNull();
  press("Previous rows");
  press("Previous rows");
  press("Next rows");
  expect(screen.getByRole("status").textContent).toContain("51–100");
  expect(document.activeElement?.getAttribute("aria-label")).toBe(
    "Billing results",
  );
  press("Next rows");
  expect(within(grid).getAllByRole("row")).toHaveLength(26);
  expect(screen.getByText("REF-125")).toBeTruthy();
  press("Previous rows");
  expect(screen.getByText("REF-51")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Find a row"), {
    target: { value: "ref-125" },
  });
  expect(screen.getByText("REF-125")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Next rows" })).toBeNull();
  press("Clear filters");
  expect(screen.getByText("REF-1")).toBeTruthy();
  press("Next rows");
  fireEvent.click(screen.getByLabelText("Holds only"));
  expect(screen.getByText("REF-125")).toBeTruthy();
  press("Clear filters");
  press("Next rows");
  fireEvent.change(screen.getByLabelText("Currency"), {
    target: { value: "USD" },
  });
  expect(screen.getByText("REF-125")).toBeTruthy();
  press("Overview");
  expect(screen.getByText("15000.00")).toBeTruthy();
});

it("announces hidden holds and makes them reachable without editing the report", async () => {
  render(<Accounting load={vi.fn().mockResolvedValue(packet)} />);
  await screen.findByText("15000.00");
  fireEvent.click(screen.getByRole("button", { name: "Billing" }));
  fireEvent.change(screen.getByLabelText("Find a row"), {
    target: { value: "S2" },
  });
  expect(screen.getByRole("status").textContent).toContain(
    "1 hold hidden by filters",
  );
  fireEvent.click(screen.getByRole("button", { name: "Show all holds" }));
  expect(screen.getByText("Missing contract")).toBeTruthy();
  expect(screen.queryByText("S2")).toBeNull();
  expect(screen.getByLabelText("Holds only")).toBe(document.activeElement);
  expect(screen.queryByRole("button", { name: "Show all holds" })).toBeNull();
});
