import { requestFromScenario, type ResourceCounts, type Scenario } from "./scenarios";

export type Deployment = {
  resource: keyof ResourceCounts;
  row: number;
  column: number;
  quantity: number;
};

export type SimulationResult = {
  mode: "paper_faithful";
  month: number;
  grid: { rows: number; columns: number; active_cells: number };
  ahp: {
    weights: number[];
    lambda_max: number;
    consistency_index: number;
    consistency_ratio: number;
  };
  risk: { equation_27_total: number; solver_score: number; display_max_normalized: number };
  budget: {
    limit: number;
    used: number;
    costs: ResourceCounts;
    cost_values_are_reproduction_assumptions: boolean;
  };
  resource_usage: ResourceCounts;
  deployments: Deployment[];
  heatmap: Array<{ row: number; column: number; risk: number }>;
  resource_influence_summary: { maximum: number; mean_active: number };
  solver: {
    algorithm: string;
    rounds: number;
    population: number;
    mutation: number;
    crossover: number;
    seed: number;
    candidate_hotspots: number;
    kernel_truncation_sigma: number;
    identifiable_optimum: boolean;
  };
  diagnostics: { resource_objective_coupling: boolean; reason: string };
};

export async function simulateScenario(scenario: Scenario): Promise<SimulationResult> {
  const baseUrl = process.env.NEXT_PUBLIC_OPTIMIZER_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(`${baseUrl}/api/simulate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(requestFromScenario(scenario)),
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Optimizer request failed (${response.status}): ${detail}`);
  }
  return response.json();
}
