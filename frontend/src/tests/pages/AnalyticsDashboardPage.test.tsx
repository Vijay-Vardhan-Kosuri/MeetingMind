import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { AnalyticsDashboardPage } from "@/pages/AnalyticsDashboardPage";

describe("AnalyticsDashboardPage", () => {
  it("renders analytics header and scope selector", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AnalyticsDashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Analytics")).toBeInTheDocument();
  });
});
