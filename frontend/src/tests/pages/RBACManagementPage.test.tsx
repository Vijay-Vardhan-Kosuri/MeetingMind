import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { RBACManagementPage } from "@/pages/RBACManagementPage";

describe("RBACManagementPage", () => {
  it("renders RBAC heading and assignment history section", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <RBACManagementPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Roles & Permissions (RBAC)")).toBeInTheDocument();
    expect(screen.getByText("Role Assignment History")).toBeInTheDocument();
  });
});
