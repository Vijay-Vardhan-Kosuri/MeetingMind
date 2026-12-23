import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { SpeakerManagementPage } from "@/pages/SpeakerManagementPage";

describe("SpeakerManagementPage", () => {
  it("renders speaker management heading", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/speakers"]}>
          <Routes>
            <Route path="/meetings/:meetingId/speakers" element={<SpeakerManagementPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Speaker Identification & Diarization")).toBeInTheDocument();
  });
});
