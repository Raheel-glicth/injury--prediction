import { describe, expect, it } from "vitest";
import { formatPercent, riskClasses, riskLabel } from "@/lib/format";

describe("format helpers", () => {
  it("formats probability as a percent", () => {
    expect(formatPercent(0.78)).toBe("78%");
  });

  it("maps risk levels used by the model threshold", () => {
    expect(riskLabel("high")).toBe("High risk");
    expect(riskLabel("medium")).toBe("Medium risk");
    expect(riskLabel("low")).toBe("Low risk");
  });

  it("uses distinct risk classes", () => {
    expect(riskClasses("high")).toContain("risk-high");
    expect(riskClasses("low")).toContain("risk-low");
  });
});
