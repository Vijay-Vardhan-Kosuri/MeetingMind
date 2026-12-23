import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { ReportsPage } from "@/pages/ReportsPage";

describe("ReportsPage", () => {
  it("renders export controls and generate button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <ReportsPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Reports & Document Exports")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /generate report/i })).toBeInTheDocument();
  });
});
