import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { OrganizationsPage } from "@/pages/OrganizationsPage";

describe("OrganizationsPage", () => {
  it("renders Organizations heading and New Organization button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <OrganizationsPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Organizations")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /new organization/i })).toBeInTheDocument();
  });
});
