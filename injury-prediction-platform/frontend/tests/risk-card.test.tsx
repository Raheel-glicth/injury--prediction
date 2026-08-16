import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { RiskCard } from "@/components/RiskCard";

describe("RiskCard", () => {
  it("renders probability and risk category", () => {
    render(<RiskCard probability={0.78} riskLevel="high" />);
    expect(screen.getByText("78%")).toBeInTheDocument();
    expect(screen.getByText("High risk")).toBeInTheDocument();
    expect(screen.getByText(/not a diagnosis/i)).toBeInTheDocument();
  });
});
