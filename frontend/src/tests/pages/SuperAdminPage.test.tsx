import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { SuperAdminPage } from "@/pages/SuperAdminPage";

describe("SuperAdminPage", () => {
  it("renders Super Admin & System Configuration heading", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <SuperAdminPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Super Admin & System Configuration")).toBeInTheDocument();
  });
});
