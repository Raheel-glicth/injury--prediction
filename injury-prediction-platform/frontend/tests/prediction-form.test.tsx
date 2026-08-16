import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { PredictionForm } from "@/components/PredictionForm";

describe("PredictionForm", () => {
  it("validates out-of-range values before submit", async () => {
    const onSubmit = vi.fn();
    render(<PredictionForm submitting={false} onSubmit={onSubmit} />);
    const distance = screen.getByLabelText(/weekly running distance/i);
    fireEvent.change(distance, { target: { value: "999" } });
    fireEvent.click(screen.getByRole("button", { name: /generate risk estimate/i }));
    expect(await screen.findByText(/allowed ranges/i)).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("shows a loading label while submitting", () => {
    render(<PredictionForm submitting onSubmit={vi.fn()} />);
    expect(screen.getByRole("button", { name: /estimating risk/i })).toBeDisabled();
  });
});
