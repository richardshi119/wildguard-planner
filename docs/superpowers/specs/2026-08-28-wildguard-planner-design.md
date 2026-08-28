# WildGuard Planner Design

## Purpose

WildGuard Planner is an interactive, local-first web demonstration for exploring how a wildlife reserve can allocate limited patrol personnel, UAVs, and camera traps across space and time. It is an interest-research prototype, not a live anti-poaching or ecological prediction system.

The prototype makes a transparent, reproducible planning question interactive: given a season, a limited resource inventory, and user-selected threat priorities, which simulated map cells should receive protection resources to reduce a modeled composite risk most effectively?

## Scope

The first release supports one fictionalized, Etosha-inspired reserve. It provides a single interactive planning page and a methods page. It deliberately excludes authentication, persistent user data, live telemetry, real animal locations, route-by-route dispatch, hardware control, and claims of operational protection effectiveness.

## User experience

The planner page uses a three-column desktop layout:

1. A left control panel provides wet/dry season selection, resource counts, four threat-weight sliders, preset scenarios, reset, and simulation submission.
2. A central MapLibre map renders a synthetic reserve boundary, grid risk choropleth, waterholes, roads, camps, selected resource deployments, and optional coverage layers.
3. A right results panel shows total modeled risk, modeled reduction from the same no-deployment scenario, resource usage, an explanation of the highest-priority cell, and compact risk and marginal-benefit charts.

The methods page explains the modeling pipeline, engineering decisions, the synthetic-data boundary, limitations, and future data/calibration requirements.

## Modeling approach

Each synthetic grid cell has fixed attributes: terrain accessibility, boundary exposure, proximity to roads/camps, waterhole proximity, and base species-conservation value. Season changes waterhole attraction, forage availability, and fire pressure. The system calculates four normalized base risk layers:

- Poaching risk: conservation value, animal-presence proxy, terrain and boundary exposure.
- Human-wildlife conflict: animal-presence proxy times human-pressure proxy.
- Fire risk: season-adjusted dryness and terrain proxy.
- Resource stress: inverse water/forage availability.

User-selected non-negative threat weights are normalized to sum to one and produce a composite base risk per grid cell.

The candidate set is the highest-risk eligible cells. A deterministic greedy allocator repeatedly places the available resource with the largest marginal composite-risk reduction. Personnel, UAVs, and cameras have separately configured coverage radii, effectiveness, costs, and diminishing-return multipliers. A deployment reduces nearby simulated risk by a bounded saturating coverage effect. This explicitly supplies the resource-to-risk causal link that the underlying research paper did not fully state in its displayed objective.

The optimizer is an engineering approximation designed for interactive response times. It is not represented as the paper's differential-evolution solver, as a validated population forecast, or as an operational recommendation.

## Data and safety

All reserve features, species-risk values, and ecological conditions are generated deterministic synthetic demo data. No feature represents the location, abundance, movement, or vulnerability of real endangered animals. The API persists neither input nor output.

Real deployment would require authorized historical incident data, patrol tracks, observation effort, detection probabilities, weather and access constraints, local governance approval, access control, and independent model validation.

## Architecture

- `apps/web`: Next.js App Router application, TypeScript, Tailwind CSS, MapLibre GL, and Recharts. It calls the optimizer API only when a user submits a scenario.
- `services/optimizer`: Python FastAPI service that validates scenarios and returns deterministic simulation results.
- `packages/shared`: shared TypeScript scenario/result schemas and default scenarios used by the web app.
- `docs`: this specification and research foundation documentation.

The browser owns temporary UI state. The API owns synthetic dataset generation, risk calculation, and allocation. The API exposes `GET /health` and `POST /api/simulate`.

## API contract

`POST /api/simulate` accepts:

```json
{
  "season": "dry",
  "resources": { "personnel": 40, "uavs": 12, "cameras": 80 },
  "weights": { "poaching": 0.6, "fire": 0.2, "conflict": 0.12, "resourceStress": 0.08 }
}
```

It returns normalized weights, GeoJSON-ready grid cells, deployments, aggregate metrics, and highest-priority-cell explanation. All resource values are non-negative integers. All weight values are non-negative finite numbers and at least one must be positive. Invalid inputs produce a structured `422` response.

## Reliability and testing

Python unit tests cover weight normalization, seasonality, risk bounds, deterministic allocation, resource-count constraints, diminishing returns, and invalid inputs. API tests cover health and schema validation. Web tests cover parameter validation and scenario mapping. The release gate requires backend tests, frontend tests/linting, and a production web build.

## Documentation and provenance

The README leads with the real conservation-planning problem and the interactive product. It documents setup, screenshots or a product walkthrough, features, architecture, model assumptions, safety limitations, and testing.

It does not present the work as a contest submission or reproduce contest requirements. A short acknowledgement states that the prototype was inspired by the team's earlier mathematical modeling research on wildlife-protection resource allocation. It distinguishes that research from this engineering implementation. `docs/research-foundations.md` maps the retained ideas (grids, composite risk, seasonal variation, resource constraints, sensitivity analysis) to their product form and records the deliberate deviations.

## GitHub delivery

The repository is initialized as `wildguard-planner`, includes an MIT license, `.gitignore`, and a clear commit history. After fresh verification, it is created and pushed as a public GitHub repository through the authenticated GitHub CLI. If the requested name is unavailable, a close available variant is used and reported.
