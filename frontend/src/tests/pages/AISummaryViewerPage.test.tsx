import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { AISummaryViewerPage } from "@/pages/AISummaryViewerPage";

describe("AISummaryViewerPage", () => {
  it("renders AI summary heading and generate button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/summary"]}>
          <Routes>
            <Route path="/meetings/:meetingId/summary" element={<AISummaryViewerPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText(/AI Meeting Summary/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /generate/i })).toBeInTheDocument();
  });
});
