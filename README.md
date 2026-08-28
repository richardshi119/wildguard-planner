# WildGuard Planner

WildGuard Planner is a paper-faithful, executable reconstruction of a student research model for allocating limited personnel, UAVs, and cameras across a large wildlife reserve. It turns the paper's equations, assumptions, AHP matrix, sparse-hotspot search, Gaussian influence fields, and fixed-round differential evolution into inspectable source code and an interactive web interface.

The project is framed as an interest study of a real conservation-planning problem: large reserves contain heterogeneous terrain, water access, roads, camps, seasonal fire pressure, and species of unequal conservation priority, while protection resources are finite. The central question is how those factors can be quantified across space and time and then used to explore deployment strategies.

## Research brief

Etosha is used as the motivating case because a roughly `22,935 km²` protected area must be monitored across savanna, a large salt pan, waterholes, roads, entrances, and an approximately `850 km` boundary. The reference material describes about `295` ministry personnel, more than `400` bird species, seasonal water stress, wildfire exposure, and continuing poaching pressure. These figures motivate a strategic-allocation question rather than a claim that every cell can be continuously covered.

The underlying research asks six substantive questions: how protection should be measured; how scarce human and technological resources should be placed; how season and patrol timing change protection; how sensitive results are to weights and resource limits; where the model is strong or weak; and what must change when transferring the framework to Yellowstone or Kakadu. This repository turns the executable mathematical core of that work into an inspectable product. Transfer claims and reported risk values are documented, but are not presented as independently reproduced because the source paper does not publish the required park-specific rasters or calibration data.

## What the product reproduces

The Python model follows the paper section by section:

1. A `160 × 350` spatial grid and park mask represent the reserve (Equation 1).
2. Camps and roads generate human-pressure Gaussian fields (Equation 2).
3. Eighty-six waterholes generate a Gaussian attraction field with a yearly cosine coefficient (Equations 3–4).
4. North–south linear and east–west SoftPlus components generate forage quality, with opposite seasonal phase (Equations 5–7).
5. Seeded normal variation generates the paper's season-dependent fire field (Equations 8–9).
6. Ten species-density layers combine baseline density, water, forage, and human pressure (Equation 10).
7. Poaching, conflict, fire, and resource-scarcity layers form total ecological risk (Equations 11–17).
8. The paper's pairwise matrix produces AHP weights and a consistency report (Equations 18–22).
9. Personnel, UAVs, and cameras generate separate Gaussian influence fields with the paper's required ordering of magnitude and range (Equations 23–26).
10. Resource limits, sparse high-risk candidates, 3σ kernel truncation, integer rounding, and fixed-round differential evolution implement the stated solution procedure (Equation 27 and Section 4.4.1).

The interface exposes month, resource ceilings, and budget; it renders the computed risk field, candidate deployments, AHP consistency, solver settings, and the model-identifiability finding. The AHP weights are intentionally fixed in faithful mode. Resource costs are editable only through the versioned model configuration because the source gives their ordering, not their numerical values.

The detailed mapping is in [`docs/paper-to-code-mapping.md`](docs/paper-to-code-mapping.md).

## A material finding preserved by faithful reproduction

Equation (27) does not connect Equation (25)'s resource influence field to the risk terms in Equations (11)–(17). Consequently, the published objective is independent of the deployment variables: the differential-evolution solver can generate feasible placements, but it cannot identify one placement as lower-risk than another.

The software does not silently repair this omission. The API returns `resource_objective_coupling: false` and `identifiable_optimum: false`, and the interface displays the diagnostic. A future, explicitly labelled extension could define a coupling function, but that would no longer be a fully paper-faithful reproduction.

## Data and reproducibility boundary

The paper does not publish its raw GIS mask, road/waterhole coordinates, ten baseline-density rasters, Gaussian coefficients, resource costs, hotspot percentage, or differential-evolution hyperparameters. This repository therefore uses deterministic synthetic inputs and a fixed random seed. Every reconstructed value is documented as an assumption; none is represented as an original measured value.

The project contains no real endangered-animal locations and is **not operational guidance**. It cannot substantiate the paper's reported `0.173` risk or population projections without the original data and missing model link.

See [`docs/reproduction-assumptions.md`](docs/reproduction-assumptions.md) for the full boundary.

## API contract

`POST /api/simulate` accepts a month, an integer budget, and integer upper limits for personnel, UAVs, and cameras. The response contains the raw Equation (27) objective, AHP calculation, budget-feasible integer resource use, compact deployments, a downsampled display heatmap, solver metadata, and explicit diagnostics. Inputs outside their allowed ranges receive a `422` response. No scenario is stored.

```json
{
  "month": 7,
  "budget": 26000,
  "resources": { "personnel": 200, "uavs": 50, "cameras": 400 }
}
```

## Run locally

Requirements: Node.js 20+, Python 3.9+, and `pnpm` (or `npx pnpm`).

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r services/optimizer/requirements-dev.txt
npx pnpm@11.19.0 install --ignore-scripts
```

Start the optimizer:

```bash
.venv/bin/python -m uvicorn app.main:app --app-dir services/optimizer --reload --port 8000
```

Start the web application in another terminal:

```bash
npx pnpm@11.19.0 --filter web dev
```

Open [http://localhost:3000](http://localhost:3000). API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Verification

```bash
.venv/bin/python -m pytest services/optimizer/tests -q
npx pnpm@11.19.0 --filter web test
npx pnpm@11.19.0 --filter web lint
npx pnpm@11.19.0 --filter web build
```

## Repository map

```text
apps/web/                         interactive Next.js interface
services/optimizer/app/          validated FastAPI boundary
services/optimizer/paper_model/  equations and solver
services/optimizer/tests/        reproduction and API tests
services/optimizer/config/       disclosed reconstruction parameters
docs/                             equation mapping and assumptions
```

## Research provenance

The prototype was inspired by the team's earlier mathematical modeling research on wildlife-protection resource allocation. The interface and executable implementation are a separate engineering artifact. The product narrative focuses on the conservation problem, while the source model and its limitations remain honestly acknowledged.

## License

MIT
