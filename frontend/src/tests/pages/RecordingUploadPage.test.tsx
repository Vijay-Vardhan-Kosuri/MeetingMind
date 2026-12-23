import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { RecordingUploadPage } from "@/pages/RecordingUploadPage";

describe("RecordingUploadPage", () => {
  it("renders supported formats and upload button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/upload"]}>
          <Routes>
            <Route path="/meetings/:meetingId/upload" element={<RecordingUploadPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Recording Upload & Processing")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /upload recording/i })).toBeDisabled();
  });
});
