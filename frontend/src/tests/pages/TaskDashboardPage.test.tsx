import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { TaskDashboardPage } from "@/pages/TaskDashboardPage";

describe("TaskDashboardPage", () => {
  it("renders task scope tabs and new task button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <TaskDashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Tasks & Deadlines")).toBeInTheDocument();
    expect(screen.getByText("Assigned to Me")).toBeInTheDocument();
    expect(screen.getByText("Overdue")).toBeInTheDocument();
  });
});
