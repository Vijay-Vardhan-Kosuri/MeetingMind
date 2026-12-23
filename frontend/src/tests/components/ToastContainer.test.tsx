import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ToastContainer } from "@/components/ui/ToastContainer";
import { useToastStore } from "@/store/toastStore";

describe("ToastContainer", () => {
  it("displays and dismisses toast notifications", () => {
    useToastStore.getState().addToast({ type: "success", title: "Saved!" });
    render(<ToastContainer />);
    expect(screen.getByText("Saved!")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Dismiss notification"));
    expect(screen.queryByText("Saved!")).not.toBeInTheDocument();
  });
});
