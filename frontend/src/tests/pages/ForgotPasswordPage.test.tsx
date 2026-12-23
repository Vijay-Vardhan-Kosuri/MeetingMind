import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ForgotPasswordPage } from "@/pages/ForgotPasswordPage";

describe("ForgotPasswordPage", () => {
  it("renders email input and submit button", () => {
    render(
      <MemoryRouter>
        <ForgotPasswordPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/reset your password/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /send reset instructions/i })).toBeInTheDocument();
  });
});
