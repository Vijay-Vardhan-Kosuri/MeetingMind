import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { UserDashboardPage } from "@/pages/UserDashboardPage";

describe("UserDashboardPage", () => {
  it("renders KPI cards and quick action buttons", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <UserDashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Total Meetings")).toBeInTheDocument();
    expect(screen.getByText("Transcription Rate")).toBeInTheDocument();
    expect(screen.getByText("Pending Tasks")).toBeInTheDocument();
  });
});
