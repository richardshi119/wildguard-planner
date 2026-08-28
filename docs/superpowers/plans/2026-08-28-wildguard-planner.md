# WildGuard Planner Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local, interactive web demonstration that allocates simulated wildlife-protection resources over an Etosha-inspired synthetic reserve.

**Architecture:** A FastAPI service owns deterministic synthetic-map generation, risk calculation, and a marginal-benefit greedy allocator. A Next.js application owns ephemeral scenario controls, map presentation, charts, and explanation. The two applications communicate through a typed JSON API and never persist user or sensitive ecological data.

**Tech Stack:** Python 3.12, FastAPI, Pydantic, pytest; Node 22, Next.js, TypeScript, Tailwind CSS, Vitest, MapLibre GL, Recharts.

**Spec:** `docs/superpowers/specs/2026-08-28-wildguard-planner-design.md`

## Global Constraints

- Use deterministic, synthetic Etosha-inspired data only; never encode or imply real endangered-animal locations.
- Treat results as interactive planning scenarios, not validated prediction or operational guidance.
- Accept only non-negative integer resources and non-negative finite weights whose total is positive.
- Keep all scenario state in the browser and do not add a database, authentication, telemetry, or persistence.
- The optimizer must explicitly reduce modeled risk through bounded resource coverage with diminishing returns.
- Use test-first development for production behavior and capture a RED then GREEN test run for every task.
- The product must run locally with documented setup and pass backend tests, web tests/linting, and production build before release.

---

## File Structure

```text
apps/web/
  app/page.tsx                         # interactive planner screen
  app/methodology/page.tsx             # model/safety explanation
  components/planner/*.tsx             # controls, map, metrics, charts
  lib/api.ts                           # typed optimizer API client
  lib/scenarios.ts                     # defaults and scenario helpers
  tests/scenarios.test.ts              # frontend pure-function tests
services/optimizer/
  app/main.py                          # FastAPI routes and CORS
  app/models.py                        # Pydantic request/response models
  app/synthetic_data.py                # deterministic synthetic reserve cells
  app/risk.py                          # seasonal risk functions and weights
  app/allocator.py                     # greedy diminishing-return allocator
  tests/test_risk.py                   # risk and allocation unit tests
  tests/test_api.py                    # API contract tests
packages/shared/
  src/types.ts                         # TypeScript API shapes
README.md                              # research-led product guide
docs/research-foundations.md           # paper-derived ideas and deviations
```

### Task 1: Bootstrap the monorepo and executable test harness

**Files:**
- Create: `package.json`, `pnpm-workspace.yaml`, `apps/web/package.json`, `apps/web/tsconfig.json`, `apps/web/vitest.config.ts`, `apps/web/tests/scenarios.test.ts`
- Create: `services/optimizer/pyproject.toml`, `services/optimizer/app/__init__.py`, `services/optimizer/tests/__init__.py`
- Create: `.gitignore`, `LICENSE`

**Interfaces:**
- Produces `pnpm test`, `pnpm lint`, and `pnpm --filter web build` commands.
- Produces `pytest` as the backend test command from `services/optimizer`.

- [ ] **Step 1: Write the failing frontend test**

```ts
import { describe, expect, it } from "vitest";
import { normalizeWeights } from "../lib/scenarios";

describe("normalizeWeights", () => {
  it("scales positive weights to a total of one", () => {
    expect(normalizeWeights({ poaching: 6, fire: 2, conflict: 1, resourceStress: 1 }))
      .toEqual({ poaching: 0.6, fire: 0.2, conflict: 0.1, resourceStress: 0.1 });
  });
});
```

- [ ] **Step 2: Run the frontend test to verify it fails**

Run: `pnpm --filter web test tests/scenarios.test.ts`

Expected: FAIL because `../lib/scenarios` does not exist.

- [ ] **Step 3: Add the minimal workspace configuration and implementation**

```ts
export function normalizeWeights(weights: Record<string, number>) {
  const total = Object.values(weights).reduce((sum, value) => sum + value, 0);
  if (total <= 0) throw new Error("At least one weight must be positive");
  return Object.fromEntries(Object.entries(weights).map(([key, value]) => [key, value / total]));
}
```

Add strict TypeScript, Vitest, a root pnpm workspace, Python package metadata with FastAPI/pytest dependencies, an MIT license, and ignores for `.next`, `node_modules`, `.venv`, `__pycache__`, coverage, and `.env*` except `.env.example`.

- [ ] **Step 4: Run the frontend test to verify it passes**

Run: `pnpm --filter web test tests/scenarios.test.ts`

Expected: PASS with one passing test.

- [ ] **Step 5: Commit**

```bash
git add package.json pnpm-workspace.yaml apps services .gitignore LICENSE
git commit -m "chore: bootstrap WildGuard workspace"
```

### Task 2: Define the optimizer contract and deterministic synthetic reserve

**Files:**
- Create: `services/optimizer/app/models.py`, `services/optimizer/app/synthetic_data.py`, `services/optimizer/tests/test_synthetic_data.py`
- Create: `packages/shared/src/types.ts`

**Interfaces:**
- Produces Python `ScenarioRequest`, `Season`, `ResourceCounts`, `ThreatWeights`, `GridCell`, and TypeScript counterparts.
- Produces `build_synthetic_reserve() -> list[GridCell]` with stable cell IDs and no real-world coordinates.

- [ ] **Step 1: Write the failing synthetic-data test**

```python
from app.synthetic_data import build_synthetic_reserve

def test_synthetic_reserve_is_deterministic_and_nonempty():
    first = build_synthetic_reserve()
    second = build_synthetic_reserve()
    assert len(first) >= 100
    assert [(cell.id, cell.longitude, cell.latitude) for cell in first] == [
        (cell.id, cell.longitude, cell.latitude) for cell in second
    ]
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd services/optimizer && pytest tests/test_synthetic_data.py -v`

Expected: FAIL because `app.synthetic_data` does not exist.

- [ ] **Step 3: Implement typed synthetic data**

Define a `ScenarioRequest` where resource fields are Pydantic non-negative integers, weights are finite non-negative floats, and a model validator rejects an all-zero weight vector. Generate a masked 14-by-11 grid with a fixed pseudo-random seed; each cell includes synthetic terrain, boundary, road, camp, waterhole, forage, and conservation-value attributes. Define matching API shapes in `packages/shared/src/types.ts`.

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd services/optimizer && pytest tests/test_synthetic_data.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/optimizer/app services/optimizer/tests/test_synthetic_data.py packages/shared/src/types.ts
git commit -m "feat: add deterministic synthetic reserve data"
```

### Task 3: Implement risk modeling and resource-aware greedy allocation

**Files:**
- Create: `services/optimizer/app/risk.py`, `services/optimizer/app/allocator.py`, `services/optimizer/tests/test_risk.py`, `services/optimizer/tests/test_allocator.py`

**Interfaces:**
- Consumes: `ScenarioRequest` and `list[GridCell]`.
- Produces: `calculate_base_risks(cells, scenario) -> list[ScoredCell]` and `allocate_resources(cells, scenario) -> SimulationResult`.
- `SimulationResult` contains base/final aggregate risk, `deployments`, resource usage, marginal-benefit series, and highest-priority-cell explanation.

- [ ] **Step 1: Write failing risk and allocation tests**

```python
from app.allocator import allocate_resources
from app.models import ScenarioRequest
from app.synthetic_data import build_synthetic_reserve

def test_dry_season_increases_resource_stress_over_wet_season():
    cells = build_synthetic_reserve()
    wet = ScenarioRequest(season="wet", resources={}, weights={"poaching": 1, "fire": 0, "conflict": 0, "resourceStress": 0})
    dry = wet.model_copy(update={"season": "dry"})
    assert sum(cell.resource_stress for cell in calculate_base_risks(cells, dry)) > sum(cell.resource_stress for cell in calculate_base_risks(cells, wet))

def test_allocation_never_uses_more_resources_than_requested():
    scenario = ScenarioRequest(season="dry", resources={"personnel": 2, "uavs": 1, "cameras": 3}, weights={"poaching": 1, "fire": 0, "conflict": 0, "resourceStress": 0})
    result = allocate_resources(build_synthetic_reserve(), scenario)
    assert result.resource_usage == {"personnel": 2, "uavs": 1, "cameras": 3}
    assert result.final_risk < result.base_risk
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd services/optimizer && pytest tests/test_risk.py tests/test_allocator.py -v`

Expected: FAIL because risk and allocator modules do not exist.

- [ ] **Step 3: Implement the model**

Compute season-adjusted animal presence, forage, dryness, and the four normalized risk layers. Normalize request weights. Select the top-risk candidate cells. At each allocation iteration, evaluate each available resource type at each candidate cell; choose the action with greatest positive reduction under a distance-decayed, saturating coverage function. Use fixed configurations for radius, effectiveness, unit cost, and coverage cap. Return zero deployments and identical risk values when every requested resource count is zero.

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd services/optimizer && pytest tests/test_risk.py tests/test_allocator.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/optimizer/app/risk.py services/optimizer/app/allocator.py services/optimizer/tests
git commit -m "feat: add risk-aware resource allocator"
```

### Task 4: Expose and test the FastAPI simulation service

**Files:**
- Create: `services/optimizer/app/main.py`, `services/optimizer/tests/test_api.py`
- Modify: `services/optimizer/app/models.py`

**Interfaces:**
- Produces `GET /health -> {"status":"ok"}`.
- Produces `POST /api/simulate -> SimulationResult` and Pydantic `422` validation errors.

- [ ] **Step 1: Write failing endpoint tests**

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_simulate_returns_a_reproducible_result():
    payload = {"season": "dry", "resources": {"personnel": 2, "uavs": 1, "cameras": 3}, "weights": {"poaching": 0.6, "fire": 0.2, "conflict": 0.1, "resourceStress": 0.1}}
    assert client.post("/api/simulate", json=payload).json() == client.post("/api/simulate", json=payload).json()

def test_simulate_rejects_negative_personnel():
    response = client.post("/api/simulate", json={"season": "dry", "resources": {"personnel": -1, "uavs": 0, "cameras": 0}, "weights": {"poaching": 1, "fire": 0, "conflict": 0, "resourceStress": 0}})
    assert response.status_code == 422
```

- [ ] **Step 2: Run endpoint tests to verify they fail**

Run: `cd services/optimizer && pytest tests/test_api.py -v`

Expected: FAIL because `app.main` does not exist.

- [ ] **Step 3: Implement routes**

Create the FastAPI app with local-development CORS for the Next.js origin, a health route, and a simulation route that calls `build_synthetic_reserve` then `allocate_resources`. Serialize GeoJSON-ready fields and return the highest-priority explanation. Do not log raw scenarios or persist anything.

- [ ] **Step 4: Run endpoint tests to verify they pass**

Run: `cd services/optimizer && pytest tests/test_api.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/optimizer/app/main.py services/optimizer/app/models.py services/optimizer/tests/test_api.py
git commit -m "feat: expose simulation API"
```

### Task 5: Build the interactive Next.js planner and methods page

**Files:**
- Create: `apps/web/app/layout.tsx`, `apps/web/app/page.tsx`, `apps/web/app/methodology/page.tsx`, `apps/web/app/globals.css`
- Create: `apps/web/components/planner/Controls.tsx`, `Map.tsx`, `Metrics.tsx`, `Charts.tsx`, `Explanation.tsx`
- Create: `apps/web/lib/api.ts`, `apps/web/lib/scenarios.ts`, `apps/web/tests/scenarios.test.ts`

**Interfaces:**
- Consumes `ScenarioInput`, `SimulationResult`, and `normalizeWeights`.
- Produces a planner that posts a validated scenario and renders loading, error, and result states without persistence.

- [ ] **Step 1: Write failing UI helper tests**

```ts
import { describe, expect, it } from "vitest";
import { scenarioFromPreset } from "../lib/scenarios";

describe("scenarioFromPreset", () => {
  it("creates the budget-constrained scenario with fewer personnel", () => {
    expect(scenarioFromPreset("budgetConstrained").resources.personnel).toBeLessThan(
      scenarioFromPreset("baseline").resources.personnel,
    );
  });
});
```

- [ ] **Step 2: Run the UI helper test to verify it fails**

Run: `pnpm --filter web test tests/scenarios.test.ts`

Expected: FAIL because `scenarioFromPreset` is not exported.

- [ ] **Step 3: Implement UI and API client**

Implement preset mapping, a `simulateScenario` fetch client with structured error handling, control validation, and a responsive three-column layout. Use MapLibre client-side only to render synthetic geometry; use accessible labels for each slider and resource field. Render the four requested map layer switches, risk legend, deployments, coverage circles, total risk comparison, resource usage, marginal-benefit chart, and highest-priority explanation. Add methodology content describing the model, safe-data boundary, and non-operational limitation.

- [ ] **Step 4: Run UI test, lint, and production build**

Run: `pnpm --filter web test && pnpm --filter web lint && pnpm --filter web build`

Expected: all commands exit 0.

- [ ] **Step 5: Commit**

```bash
git add apps/web packages/shared/src/types.ts
git commit -m "feat: add interactive WildGuard planner"
```

### Task 6: Document the research-led product and release it

**Files:**
- Create: `README.md`, `docs/research-foundations.md`, `.env.example`
- Modify: `apps/web/app/methodology/page.tsx`

**Interfaces:**
- Consumes the implemented API endpoint and local setup commands.
- Produces clear local-running instructions, paper-to-product mapping, provenance acknowledgement, limitations, and release instructions.

- [ ] **Step 1: Write a failing documentation verification test**

```python
from pathlib import Path

def test_readme_discloses_synthetic_data_and_non_operational_scope():
    readme = Path("../../README.md").read_text().lower()
    assert "synthetic" in readme
    assert "not operational guidance" in readme
```

- [ ] **Step 2: Run the documentation test to verify it fails**

Run: `cd services/optimizer && pytest tests/test_documentation.py -v`

Expected: FAIL because the test and README do not exist.

- [ ] **Step 3: Write the product documentation**

Document the conservation-planning motivation, feature walkthrough, architecture, setup, API, test commands, synthetic-data restriction, model assumptions, non-operational scope, and future validation needs. In `docs/research-foundations.md`, describe retained ideas from the team's prior wildlife-protection modeling research and deliberate engineering changes, including the added resource-to-risk link and replacement of differential evolution with a greedy interactive approximation. Include a brief provenance acknowledgement rather than contest framing.

- [ ] **Step 4: Run the documentation test and all release checks**

Run: `cd services/optimizer && pytest -v && cd ../.. && pnpm --filter web test && pnpm --filter web lint && pnpm --filter web build`

Expected: all commands exit 0.

- [ ] **Step 5: Commit and publish**

```bash
git add README.md docs .env.example services/optimizer/tests/test_documentation.py
git commit -m "docs: document WildGuard research foundation"
gh repo create wildguard-planner --public --source=. --remote=origin --push
```

If `wildguard-planner` is unavailable, run `gh repo create wildguard-planner-demo --public --source=. --remote=origin --push` instead.
