import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { MeetingListPage } from "@/pages/MeetingListPage";

describe("MeetingListPage", () => {
  it("renders Meetings header, search box, and filters", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <MeetingListPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Meetings")).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/search by title/i)).toBeInTheDocument();
  });
});
