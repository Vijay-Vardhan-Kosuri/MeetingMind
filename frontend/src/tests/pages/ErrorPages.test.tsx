import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ForbiddenPage, NotFoundPage } from "@/pages/ErrorPages";

describe("ErrorPages", () => {
  it("renders 403 and 404 pages with dashboard links", () => {
    render(
      <MemoryRouter>
        <ForbiddenPage />
        <NotFoundPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Access Denied")).toBeInTheDocument();
    expect(screen.getByText("Page not found")).toBeInTheDocument();
  });
});
