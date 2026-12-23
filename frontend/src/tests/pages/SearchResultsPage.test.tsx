import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { SearchResultsPage } from "@/pages/SearchResultsPage";

describe("SearchResultsPage", () => {
  it("renders search input and button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <SearchResultsPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Knowledge Search")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Search" })).toBeInTheDocument();
  });
});
