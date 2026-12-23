import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusBadge } from "@/components/ui/StatusBadge";

describe("StatusBadge", () => {
  it("renders formatted status text", () => {
    render(<StatusBadge status="analysis_completed" />);
    expect(screen.getByText("analysis completed")).toBeInTheDocument();
  });

  it("renders priority badge", () => {
    render(<StatusBadge status="urgent" />);
    expect(screen.getByText("urgent")).toBeInTheDocument();
  });
});
