"use client";

import Link from "next/link";
import { useState } from "react";

import { simulateScenario, type SimulationResult } from "../lib/api";
import { positionForCell, riskColor } from "../lib/presentation";
import { scenarioFromPreset, type Preset, type ResourceCounts, type Scenario } from "../lib/scenarios";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const AHP = [
  ["Poaching", 0.60942705],
  ["Wildfire", 0.19079379],
  ["Conflict", 0.1264998],
  ["Resource pressure", 0.07327936],
] as const;
const RESOURCE_LABELS: Record<keyof ResourceCounts, string> = {
  personnel: "Personnel",
  uavs: "UAVs",
  cameras: "Cameras",
};
const PRESETS: Array<[Preset, string]> = [
  ["paperBaseline", "Paper baseline"],
  ["wetSeason", "January / wet"],
  ["resourceConstrained", "50% resources"],
];

function number(value: number) {
  return value >= 10000 ? value.toExponential(3) : value.toLocaleString(undefined, { maximumFractionDigits: 4 });
}

export default function Home() {
  const [scenario, setScenario] = useState<Scenario>(scenarioFromPreset("paperBaseline"));
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const updateResource = (resource: keyof ResourceCounts, value: number) => {
    setScenario((current) => ({
      ...current,
      resources: { ...current.resources, [resource]: Math.max(0, Math.round(value || 0)) },
    }));
  };

  const run = async () => {
    setLoading(true);
    setError(null);
    try {
      setResult(await simulateScenario(scenario));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The optimizer could not be reached.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main>
      <header className="hero">
        <div>
          <p className="eyebrow">EXECUTABLE RESEARCH REPRODUCTION</p>
          <h1>WildGuard <em>Planner</em></h1>
        </div>
        <div className="hero-copy">
          <p>An interactive reconstruction of a spatiotemporal wildlife-protection allocation model.</p>
          <Link href="/methodology">Read the equation-to-code methodology →</Link>
        </div>
      </header>

      <section className="layout">
        <aside className="panel controls">
          <p className="eyebrow">MODEL INPUTS</p>
          <h2>Scenario</h2>
          <div className="preset-row">
            {PRESETS.map(([preset, label]) => (
              <button key={preset} onClick={() => { setScenario(scenarioFromPreset(preset)); setResult(null); }}>{label}</button>
            ))}
          </div>

          <label className="range-label">
            <span>Month <b>{MONTHS[scenario.month - 1]} · {scenario.month}</b></span>
            <input type="range" min="1" max="12" step="1" value={scenario.month} onChange={(event) => setScenario({ ...scenario, month: Number(event.target.value) })} />
          </label>

          <h3>Resource upper limits</h3>
          {(Object.keys(RESOURCE_LABELS) as Array<keyof ResourceCounts>).map((resource) => (
            <label key={resource}>
              {RESOURCE_LABELS[resource]}
              <input type="number" min="0" value={scenario.resources[resource]} onChange={(event) => updateResource(resource, Number(event.target.value))} />
            </label>
          ))}

          <label>
            Budget <span className="assumption-tag">reproduction assumption</span>
            <input type="number" min="0" max="100000" step="100" value={scenario.budget} onChange={(event) => setScenario({ ...scenario, budget: Math.max(0, Math.round(Number(event.target.value) || 0)) })} />
          </label>

          <h3>Fixed AHP weights · Eq. 22</h3>
          <div className="weights">
            {AHP.map(([label, weight]) => (
              <div key={label}><span>{label}</span><i><u style={{ width: `${weight * 100}%` }} /></i><b>{(weight * 100).toFixed(1)}%</b></div>
            ))}
          </div>
          <p className="field-note">Weights are fixed to the paper. They are not user-editable in faithful mode.</p>
          <button className="run" onClick={run} disabled={loading}>{loading ? "Running fixed-round DE…" : "Run paper reproduction"}</button>
          {error && <p className="error" role="alert">{error}</p>}
        </aside>

        <section className="panel map-panel">
          <div className="map-head">
            <div><p className="eyebrow">160 × 350 PAPER GRID</p><h2>Composite risk field</h2></div>
            <span className={`status ${result ? "ready" : ""}`}>{result ? "computed" : "awaiting run"}</span>
          </div>
          <div className="map-canvas" aria-label="Downsampled composite risk field">
            {result ? result.heatmap.map((cell) => {
              const position = positionForCell(cell.row, cell.column, result.grid.rows, result.grid.columns);
              return <i className="risk-cell" key={`${cell.row}-${cell.column}`} style={{ top: `${position.top}%`, left: `${position.left}%`, background: riskColor(cell.risk) }} title={`Cell (${cell.row}, ${cell.column}) · normalized display risk ${cell.risk.toFixed(3)}`} />;
            }) : <div className="empty-map"><span>Ω</span><p>Run the model to calculate equations (1)–(27).</p></div>}
            {result?.deployments.map((deployment, index) => {
              const position = positionForCell(deployment.row, deployment.column, result.grid.rows, result.grid.columns);
              return <b className={`marker ${deployment.resource}`} key={`${deployment.resource}-${index}`} style={{ top: `${position.top}%`, left: `${position.left}%` }} title={`${RESOURCE_LABELS[deployment.resource]} × ${deployment.quantity}`}>{deployment.quantity}</b>;
            })}
          </div>
          <div className="legend"><span>lower</span><i /><span>higher normalized display risk</span></div>
          <p className="field-note">The display field is normalized only for colour. Equation (27) raw totals remain unchanged.</p>
        </section>

        <aside className="panel results">
          <p className="eyebrow">REPRODUCTION OUTPUT</p>
          {!result ? <div className="empty-results"><h2>No run yet</h2><p>Results shown here come only from the Python paper model.</p></div> : <>
            <h2 className="risk-number">{number(result.risk.equation_27_total)}<small>Equation (27) total risk</small></h2>
            <dl>
              <dt>Active grid cells</dt><dd>{result.grid.active_cells.toLocaleString()}</dd>
              <dt>AHP consistency ratio</dt><dd>{result.ahp.consistency_ratio.toFixed(4)}</dd>
              <dt>Hotspot candidates</dt><dd>{result.solver.candidate_hotspots}</dd>
              <dt>DE population × rounds</dt><dd>{result.solver.population} × {result.solver.rounds}</dd>
              <dt>Random seed</dt><dd>{result.solver.seed}</dd>
              <dt>Kernel truncation</dt><dd>{result.solver.kernel_truncation_sigma}σ</dd>
              <dt>Budget used</dt><dd>{result.budget.used.toLocaleString()} / {result.budget.limit.toLocaleString()}</dd>
            </dl>
            <h3>Allocated resources</h3>
            <div className="resource-cards">{(Object.keys(result.resource_usage) as Array<keyof ResourceCounts>).map((resource) => <div key={resource}><b>{result.resource_usage[resource]}</b><span>{RESOURCE_LABELS[resource]}</span></div>)}</div>
            <div className="diagnostic"><b>Faithful-model diagnostic</b><p>{result.diagnostics.reason}</p><span>Identifiable optimum: no</span></div>
          </>}
        </aside>
      </section>
      <footer>Synthetic reconstruction · no real endangered-animal locations · not operational guidance</footer>
    </main>
  );
}
