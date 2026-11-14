import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import Home from "../app/page";

describe("Home page (scaffold)", () => {
  it("renders the product name and principle", () => {
    render(<Home />);
    expect(
      screen.getByRole("heading", { name: /AP Invoice Exception Agent/i }),
    ).toBeDefined();
    expect(screen.getByText(/Deterministic code decides/i)).toBeDefined();
  });
});
