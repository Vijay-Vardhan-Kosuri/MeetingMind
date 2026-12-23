import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { AudioPlayerPage } from "@/pages/AudioPlayerPage";

describe("AudioPlayerPage", () => {
  it("renders audio player heading", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/player"]}>
          <Routes>
            <Route path="/meetings/:meetingId/player" element={<AudioPlayerPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Audio Player")).toBeInTheDocument();
  });
});
