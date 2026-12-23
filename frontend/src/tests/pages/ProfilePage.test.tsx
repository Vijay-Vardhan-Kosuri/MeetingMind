import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { ProfilePage } from "@/pages/ProfilePage";

describe("ProfilePage", () => {
  it("renders profile, password, and MFA sections", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <ProfilePage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Profile & Security")).toBeInTheDocument();
    expect(screen.getByText("Multi-Factor Authentication")).toBeInTheDocument();
  });
});
