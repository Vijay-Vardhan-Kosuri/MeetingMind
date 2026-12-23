import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { OrganizationSettingsPage } from "@/pages/OrganizationSettingsPage";

describe("OrganizationSettingsPage", () => {
  it("renders organization settings form", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={["/organizations/o1/settings"]}>
          <Routes>
            <Route path="/organizations/:orgId/settings" element={<OrganizationSettingsPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Organization Settings")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /save settings/i })).toBeInTheDocument();
  });
});
