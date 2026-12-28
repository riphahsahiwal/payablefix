import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { DEMO_USER, installFetchMock, renderPage } from "./helpers";
import Research from "../app/(app)/research/page";

const admin = {
  ...DEMO_USER,
  memberships: [{ ...DEMO_USER.memberships[0], role: "admin" }],
};
const sample = {
  id: "case-id",
  case_ref: "C009",
  currency: "PKR",
  version: 1,
  rule: "pk-goods/1",
  snapshot: "snap1",
  state: "hold",
  flags: ["DUPLICATE", "QUANTITY"],
  quantity_gap: "20000.00",
  price_delta: "0.00",
  lines: [
    {
      line: "Q-1",
      prior: "0",
      received: "80",
      covered: "80",
      short: "20",
      quantity_gap: "20000.00",
      price_delta: "0.00",
      flags: ["QUANTITY"],
    },
  ],
  source: {
    as_of: "2026-12-01T05:00:00+00:00",
    complete: true,
    orders: [{ line: "Q-1", qty: "100", rate: "1000", unit: "EA", used: "0" }],
    invoices: [
      {
        case: "C009",
        document: "B9",
        vendor: "S",
        number: "09",
        line: "Q-1",
        qty: "100",
        rate: "1000",
        unit: "EA",
        credit: "",
      },
    ],
    receipts: [{ event: "G1", line: "Q-1", qty: "80", unit: "EA" }],
    history: [{ document: "OTHER9", number: "09" }],
    allocations: [],
  },
  action: "import",
  added: ["DUPLICATE", "QUANTITY"],
  removed: [] as string[],
  note: null as null | { message: string; kind: string },
  at: "2026-12-01T01:00:00Z",
  role: "admin",
};
const preview = {
  digest: "a".repeat(64),
  currency: "PKR",
  cases: 1,
  rows: { invoices: 1 },
  mapping: { invoices: "case,line" },
  company: "example",
  history_rows: 1,
  complete: true,
};
const revision = {
  ...sample,
  version: 2,
  flags: ["DUPLICATE"],
  quantity_gap: "0.00",
  added: [],
  removed: ["QUANTITY"],
  action: "receipt",
  snapshot: "snap2",
};
const changed = {
  ...revision,
  version: 1,
  changed: true,
  digest: "b".repeat(64),
  reference_only: true,
};
const click = (name: string) =>
  fireEvent.click(screen.getByRole("button", { name }));
const button = (name: string) => screen.findByRole("button", { name });
const original = global.fetch;
beforeEach(() => vi.stubEnv("NEXT_PUBLIC_RESEARCH_ENABLED", "true"));
afterEach(() => {
  global.fetch = original;
  vi.unstubAllEnvs();
});

function setup() {
  const mock = installFetchMock();
  const add = (end: string, response: unknown, status = 200) =>
    mock.routes.push({ match: (url) => url.endsWith(end), response, status });
  const list = { items: [sample], next_cursor: null };
  add("/cases", list);
  const history: { items: unknown[] } = { items: [sample] };
  add("/case-id/history", history);
  return { mock, add, list, history };
}
describe("evidence inbox", () => {
  it("retains all four decimal places in unit rates and displays the original cutoff", async () => {
    const { history } = setup();
    const invoice = { ...sample.source.invoices[0], rate: "1000.0125" };
    const order = { ...sample.source.orders[0], rate: "1000.004" };
    history.items[0] = {
      ...sample,
      source: { ...sample.source, invoices: [invoice], orders: [order] },
    };
    renderPage(<Research />);
    fireEvent.click(await button("Review C009"));
    await screen.findByText("Case C009");
    const details = screen.getByRole("region", { name: "Evidence details" });
    expect(details.textContent).toContain("PKR 1,000.0125");
    expect(details.textContent).toContain("PKR 1,000.004");
    expect(details.textContent).toContain("2026-12-01 05:00:00 UTC");
  });
  it("keeps an incomplete receipt set on hold and hides calculated amounts", async () => {
    const { history } = setup();
    history.items[0] = {
      ...sample,
      quantity_gap: null,
      price_delta: null,
      flags: ["INCOMPLETE", "DUPLICATE"],
      source: { ...sample.source, complete: false },
      lines: [
        {
          ...sample.lines[0],
          covered: null,
          short: null,
          price_delta: null,
          quantity_gap: null,
        },
      ],
    };
    renderPage(<Research />);
    fireEvent.click(await button("Review C009"));
    await screen.findByText(/Calculation paused/);
    expect(screen.getAllByText("Unknown").length).toBeGreaterThanOrEqual(2);
    expect(screen.getByText("Duplicate invoice")).toBeTruthy();
  });
  it("keeps disabled, trial and viewer screens out of the API", () => {
    const { mock } = setup();
    for (const membership of [
      { ...DEMO_USER.memberships[0], role: "viewer" },
      { ...DEMO_USER.memberships[0], is_trial: true },
    ]) {
      const view = renderPage(<Research />, {
        user: { ...DEMO_USER, memberships: [membership] },
      });
      expect(screen.getByText(/unavailable/i)).toBeTruthy();
      view.unmount();
    }
    vi.stubEnv("NEXT_PUBLIC_RESEARCH_ENABLED", "false");
    renderPage(<Research />);
    expect(mock.calls).toHaveLength(0);
  });
  it("uses company headers and supports reviewing evidence without financial actions", async () => {
    const { mock, add, history } = setup();
    add("/case-id/notes", revision, 201);
    renderPage(<Research />);
    fireEvent.click(await button("Review C009"));
    await screen.findByRole("heading", { name: "Case C009" });
    expect(screen.getAllByText(/20,000/).length).toBeGreaterThan(0);
    expect(screen.queryByText("Publish batch")).toBeNull();
    expect(
      screen.queryByRole("button", { name: /approve|pay invoice|post draft/i }),
    ).toBeNull();
    expect(new Headers(mock.calls[0].init?.headers).get("X-Company-ID")).toBe(
      DEMO_USER.memberships[0].tenant_id,
    );
    fireEvent.change(screen.getByLabelText("Review note"), {
      target: { value: "Inspect original" },
    });
    fireEvent.change(screen.getByLabelText("Note type"), {
      target: { value: "disputed" },
    });
    history.items.push({
      ...revision,
      action: "note",
      note: { message: "Inspect original", kind: "disputed" },
    });
    click("Save note");
    await waitFor(() =>
      expect(mock.calls.some((c) => c.url.endsWith("/notes"))).toBe(true),
    );
    await screen.findByText("Inspect original");
    click("Back to queue");
    await button("Review C009");
  });
  it("requires a checked batch before publishing and allows a receipt preview", async () => {
    const { mock, add, history } = setup();
    add("/batches/check", preview);
    add("/batches", { cases: ["case-id"] }, 201);
    add("/receipts/check", changed);
    add("/refresh", revision);
    renderPage(<Research />, { user: admin });
    click("Import CSV");
    click("Load synthetic example");
    click("Check export");
    fireEvent.click(await button("Publish batch"));
    await screen.findByRole("heading", { name: "Case C009" });
    click("Load receipt example");
    click("Check receipt");
    const panel = await screen.findByRole("region", {
      name: "Receipt comparison",
    });
    expect(within(panel).getByText("Duplicate invoice")).toBeTruthy();
    history.items.push(revision);
    click("Apply receipt");
    await screen.findByText(/Removed.*quantity/i);
    const writes = mock.calls.filter(
      (c) => c.url.endsWith("/refresh") || c.url.endsWith("/batches"),
    );
    expect(writes).toHaveLength(2);
    for (const w of writes)
      expect(new Headers(w.init?.headers).get("Idempotency-Key")).toBeTruthy();
  });
  it("requires bounded files and invalidates a preview after editing the cutoff", async () => {
    const { add, mock } = setup();
    add("/batches/check", {
      ...preview,
      mapping: { orders: "line,qty", history: "document,vendor,number" },
    });
    renderPage(<Research />);
    click("Import CSV");
    fireEvent.change(screen.getByLabelText("Export cutoff (UTC)"), {
      target: { value: "2026-12-01T05:00" },
    });
    click("Check export");
    expect((await screen.findByRole("alert")).textContent).toMatch(
      /purchase orders/i,
    );
    function choose(name: string, size = 11) {
      fireEvent.change(screen.getByLabelText(name), {
        target: { files: [{ size, text: async () => name }] },
      });
    }
    choose("Purchase orders", 200001);
    click("Check export");
    await screen.findByRole("alert");
    expect(mock.calls.every((c) => !c.url.includes("batches"))).toBe(true);
    for (const key of [
      "Purchase orders",
      "Supplier invoices",
      "Delivery receipts",
      "Prior bills",
    ])
      choose(key);
    click("Check export");
    await screen.findByText(/administrator publishes/);
    expect(screen.queryByText("Publish batch")).toBeNull();
    fireEvent.click(screen.getByRole("checkbox"));
    expect(screen.queryByText("Review import")).toBeNull();
    click("Check export");
    await screen.findByText("Review import");
    choose("Prior allocations (optional)");
    expect(screen.queryByText("Review import")).toBeNull();
    const last = mock.calls.at(-1);
    expect(JSON.parse(String(last?.init?.body)).complete).toBe(true);
    expect(JSON.parse(String(last?.init?.body)).as_of).toBe(
      "2026-12-01T05:00:00Z",
    );
  });
  it("shows a failed publish and reuses its request key after a lost reply", async () => {
    const { add, mock } = setup();
    add("/batches/check", preview);
    add("/batches", {}, 503);
    renderPage(<Research />, { user: admin });
    click("Import CSV");
    click("Load synthetic example");
    click("Check export");
    fireEvent.click(await button("Publish batch"));
    await screen.findByRole("alert");
    mock.routes.pop();
    add("/batches", { cases: [sample.id] }, 201);
    click("Publish batch");
    await screen.findByText("Case C009");
    const keys = mock.calls
      .filter((c) => c.url.endsWith("/batches"))
      .map((c) => new Headers(c.init?.headers).get("Idempotency-Key"));
    expect(keys).toHaveLength(2);
    expect(keys[0]).toBeTruthy();
    expect(keys[1]).toBe(keys[0]);
  });
  it("paginates, filters and clears the previous cursor", async () => {
    const { list, add, mock } = setup();
    Object.assign(list, { next_cursor: "next" });
    add("/cases?cursor=next", {
      items: [{ ...sample, case_ref: "B8", flags: [], price_delta: null }],
      next_cursor: null,
    });
    add("/cases?state=hold", { items: [], next_cursor: null });
    renderPage(<Research />);
    fireEvent.click(await button("Next page"));
    await button("Review B8");
    click("First page");
    fireEvent.click(await button("Next page"));
    await button("Review B8");
    fireEvent.change(screen.getByLabelText("Show"), {
      target: { value: "hold" },
    });
    await screen.findByText(/No matching cases/);
    expect(mock.calls.at(-1)?.url.endsWith("/cases?state=hold")).toBe(true);
  });
  it("shows the original source read-only and never applies a replay", async () => {
    const { add, history } = setup();
    history.items.push(revision);
    add("/receipts/check", { ...changed, changed: false, version: 2 });
    renderPage(<Research />, { user: admin });
    fireEvent.click(await button("Review C009"));
    fireEvent.click(await button("View version 1"));
    expect(screen.queryByLabelText("Review note")).toBeNull();
    expect(screen.getByText(/Historical version/)).toBeTruthy();
    click("View version 2");
    fireEvent.change(screen.getByLabelText("Receipt cutoff (UTC)"), {
      target: { value: "2026-12-02T05:00" },
    });
    fireEvent.change(screen.getByLabelText("Receipt CSV"), {
      target: { value: "headers" },
    });
    click("Check receipt");
    await screen.findByText(/Already counted/);
    expect(screen.queryByText("Apply receipt")).toBeNull();
    fireEvent.change(screen.getByLabelText("Receipt CSV"), {
      target: { value: "updated" },
    });
    expect(
      screen.queryByRole("region", { name: "Receipt comparison" }),
    ).toBeNull();
  });
  it("blocks a receipt comparison for a different version", async () => {
    const { add } = setup();
    add("/receipts/check", { ...changed, version: 2 });
    renderPage(<Research />, { user: admin });
    fireEvent.click(await button("Review C009"));
    fireEvent.click(await button("Load receipt example"));
    click("Check receipt");
    expect((await screen.findByRole("alert")).textContent).toMatch(/reload/i);
    expect(screen.queryByText("Apply receipt")).toBeNull();
  });
  it("keeps the draft locked until a reload actually returns a newer version", async () => {
    const { add, history, mock } = setup();
    add(
      "/notes",
      {
        error: {
          code: "CONFLICT",
          message: "Evidence changed. Reload the case.",
        },
      },
      409,
    );
    renderPage(<Research />);
    fireEvent.click(await button("Review C009"));
    fireEvent.change(await screen.findByLabelText("Review note"), {
      target: { value: "Review this" },
    });
    click("Save note");
    await screen.findByRole("alert");
    expect(
      (screen.getByLabelText("Review note") as HTMLTextAreaElement).value,
    ).toBe("Review this");
    click("Reload case");
    await screen.findByText(/still waiting for newer evidence/i);
    expect((await button("Save note")).matches(":disabled")).toBe(true);
    expect(mock.calls.filter((c) => c.url.endsWith("/notes"))).toHaveLength(1);
    history.items.push(revision);
    click("Reload case");
    await screen.findByText("View version 2");
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
    expect((await button("Save note")).matches(":disabled")).toBe(false);
    expect(
      (screen.getByLabelText("Review note") as HTMLTextAreaElement).value,
    ).toBe("Review this");
    click("Save note");
    await waitFor(() => {
      const posts = mock.calls.filter((c) => c.url.endsWith("/notes"));
      expect(posts).toHaveLength(2);
      expect(JSON.parse(String(posts[1].init?.body))).toMatchObject({
        version: 2,
        message: "Review this",
      });
    });
  });
});
