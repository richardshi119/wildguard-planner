# WildGuard Planner Design

## Purpose

WildGuard Planner is a local-first interactive reconstruction of a student wildlife-protection allocation model. It presents the work as an interest study of a real conservation-planning problem, while preserving the paper's mathematical structure and exposing its reproducibility limits. It is not a live monitoring, dispatch, or ecological prediction system.

## Product scope

The first release provides a responsive planner and a methodology page. Users select a month, resource upper limits, and an abstract budget. The browser sends those inputs to a FastAPI service, then renders the returned `160 × 350` synthetic risk field, compact deployment markers, AHP consistency statistics, solver parameters, resource use, and model diagnostic.

There is no authentication, database, telemetry, real animal data, patrol routing, hardware control, or operational recommendation. All state is ephemeral.

## Faithful modeling contract

The backend implements Equations (1)–(27): grid masking; camp/road human pressure; 86-waterhole seasonal attraction; linear and SoftPlus forage; normal fire variation; ten species densities; poaching, conflict, fire and scarcity risks; the published AHP matrix and weights; three Gaussian resource fields; resource/budget/integer constraints; sparse hotspot selection; 3σ truncation; and fixed-round differential evolution.

Parameters absent from the publication are versioned in `services/optimizer/config/paper-reproduction.json` and returned in API assumptions. Costs are abstract reproduction assumptions that preserve only the published ordering `camera < UAV < personnel`.

Equation (27) never uses Equation (25)'s resource influence. The implementation preserves that defect: the objective is constant across feasible deployments. The UI and API state that the solver cannot identify a unique optimum. No hidden coupling or risk-reduction claim is added.

## Architecture

- `apps/web`: Next.js App Router, TypeScript, responsive research interface, typed API client, pure display helpers and Vitest tests.
- `services/optimizer`: FastAPI boundary, deterministic NumPy paper model, differential-evolution solver, versioned assumptions and pytest suite.
- `docs`: complete equation-to-code map and reproducibility boundary.

The API exposes `GET /health` and `POST /api/simulate`. The request contains `month`, `budget`, and integer `resources`. Pydantic rejects out-of-range or extra fields. The response contains raw Equation (27) risk, budget-feasible integer usage, deployments, heatmap, AHP calculation, solver metadata and diagnostics.

## Release standard

The release requires backend tests, frontend tests, TypeScript validation, ESLint, a production Next.js build, and a browser/API smoke test. Documentation must not imply that the paper's reported numerical outputs were independently reproduced without its missing datasets and coupling definition.
