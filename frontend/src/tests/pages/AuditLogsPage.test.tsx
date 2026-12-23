import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { AuditLogsPage } from "@/pages/AuditLogsPage";

describe("AuditLogsPage", () => {
  it("renders audit logs heading and filter input", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuditLogsPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Audit Logs")).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/filter by action/i)).toBeInTheDocument();
  });
});
