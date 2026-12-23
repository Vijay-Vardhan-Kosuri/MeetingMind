import { describe, it, expect } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { RegisterPage } from "@/pages/RegisterPage";

describe("RegisterPage", () => {
  it("validates password confirmation mismatch", async () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );
    const inputs = document.querySelectorAll("input");
    fireEvent.change(inputs[0], { target: { value: "Alice" } });
    fireEvent.change(inputs[1], { target: { value: "Smith" } });
    fireEvent.change(inputs[2], { target: { value: "alice@example.com" } });
    fireEvent.change(inputs[4], { target: { value: "StrongPass123!" } });
    fireEvent.change(inputs[5], { target: { value: "DifferentPass123!" } });

    fireEvent.click(screen.getByRole("button", { name: /create account/i }));
    await waitFor(() => {
      expect(screen.getByText(/passwords do not match/i)).toBeInTheDocument();
    });
  });
});
