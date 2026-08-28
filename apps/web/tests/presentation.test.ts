import { describe, expect, it } from "vitest";
import { positionForCell, riskColor } from "../lib/presentation";

describe("paper result presentation", () => {
  it("maps paper grid coordinates into percentage positions", () => {
    expect(positionForCell(80, 175, 160, 350)).toEqual({ top: 50, left: 50 });
  });

  it("clamps heatmap color input to the normalized paper display range", () => {
    expect(riskColor(-1)).toBe(riskColor(0));
    expect(riskColor(2)).toBe(riskColor(1));
  });
});
