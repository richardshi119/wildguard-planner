import { describe, expect, it } from "vitest";
import { requestFromScenario, scenarioFromPreset } from "../lib/scenarios";

describe("paper-faithful scenarios", () => {
  it("uses January and July as the paper's wet and dry examples", () => {
    expect(scenarioFromPreset("wetSeason").month).toBe(1);
    expect(scenarioFromPreset("paperBaseline").month).toBe(7);
  });

  it("sends month, budget and resource constraints to the fixed paper model", () => {
    const scenario = scenarioFromPreset("paperBaseline");
    expect(requestFromScenario(scenario)).toEqual({
      month: 7,
      budget: 26000,
      resources: { personnel: 200, uavs: 50, cameras: 400 },
    });
  });

  it("reduces every resource in the constrained scenario", () => {
    const baseline = scenarioFromPreset("paperBaseline");
    const constrained = scenarioFromPreset("resourceConstrained");
    expect(constrained.resources.personnel).toBeLessThan(baseline.resources.personnel);
    expect(constrained.resources.uavs).toBeLessThan(baseline.resources.uavs);
    expect(constrained.resources.cameras).toBeLessThan(baseline.resources.cameras);
    expect(constrained.budget).toBeLessThan(baseline.budget);
  });
});
