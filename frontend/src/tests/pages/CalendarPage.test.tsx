import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { CalendarPage } from "@/pages/CalendarPage";

describe("CalendarPage", () => {
  it("renders calendar heading and toggles view mode", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <CalendarPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Calendar & Schedule")).toBeInTheDocument();
    const toggle = screen.getByRole("button", { name: /list view/i });
    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: /month view/i })).toBeInTheDocument();
  });
});
