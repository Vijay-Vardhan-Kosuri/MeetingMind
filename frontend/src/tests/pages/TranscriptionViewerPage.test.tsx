import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { TranscriptionViewerPage } from "@/pages/TranscriptionViewerPage";

describe("TranscriptionViewerPage", () => {
  it("renders transcript heading", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/transcript"]}>
          <Routes>
            <Route path="/meetings/:meetingId/transcript" element={<TranscriptionViewerPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByRole("heading", { name: /Transcript/i })).toBeInTheDocument();
  });
});
