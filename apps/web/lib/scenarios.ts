export type ResourceCounts = { personnel: number; uavs: number; cameras: number };
export type Scenario = { month: number; budget: number; resources: ResourceCounts };
export type Preset = "paperBaseline" | "wetSeason" | "resourceConstrained";

const paperBaseline: Scenario = {
  month: 7,
  budget: 26000,
  resources: { personnel: 200, uavs: 50, cameras: 400 },
};

export function scenarioFromPreset(name: Preset): Scenario {
  if (name === "wetSeason") {
    return { ...structuredClone(paperBaseline), month: 1 };
  }
  if (name === "resourceConstrained") {
    return { month: 7, budget: 13000, resources: { personnel: 100, uavs: 25, cameras: 200 } };
  }
  return structuredClone(paperBaseline);
}

export function requestFromScenario(scenario: Scenario) {
  return {
    month: Math.max(1, Math.min(12, Math.round(scenario.month))),
    budget: Math.max(0, Math.round(scenario.budget)),
    resources: {
      personnel: Math.max(0, Math.round(scenario.resources.personnel)),
      uavs: Math.max(0, Math.round(scenario.resources.uavs)),
      cameras: Math.max(0, Math.round(scenario.resources.cameras)),
    },
  };
}
