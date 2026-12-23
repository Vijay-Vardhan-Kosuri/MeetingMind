import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { ActionItemReviewPage } from "@/pages/ActionItemReviewPage";

describe("ActionItemReviewPage", () => {
  it("renders action item review heading and extract button", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/meetings/m1/action-items"]}>
          <Routes>
            <Route path="/meetings/:meetingId/action-items" element={<ActionItemReviewPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Action Item Review")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /extract from transcript/i })).toBeInTheDocument();
  });
});
