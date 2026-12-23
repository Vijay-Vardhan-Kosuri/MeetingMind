import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { EmptyState } from "@/components/ui/EmptyState";

describe("EmptyState", () => {
  it("renders title, description, and optional action", () => {
    render(
      <EmptyState
        title="No records"
        description="Create one to begin."
        action={<button>Create</button>}
      />
    );
    expect(screen.getByText("No records")).toBeInTheDocument();
    expect(screen.getByText("Create one to begin.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create" })).toBeInTheDocument();
  });
});
