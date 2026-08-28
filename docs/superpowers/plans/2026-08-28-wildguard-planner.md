# WildGuard Planner Implementation Plan

**Goal:** Deliver a public, reproducible, interactive research product that executes the published wildlife-protection model as far as the publication permits and makes every missing input or mathematical gap explicit.

## Completed implementation sequence

- [x] Audit both source PDFs and separate the real conservation problem from submission-specific framing.
- [x] Extract Equations (1)–(27), AHP values, seasonal relationships, resource ordering, constraints and solver pseudocode.
- [x] Create a Next.js and FastAPI monorepo with deterministic local setup.
- [x] Implement the `160 × 350` grid, synthetic park mask, roads, camps and 86 waterholes.
- [x] Implement seasonal water/forage/fire fields and ten Equation (10) species-density layers.
- [x] Implement poaching, conflict, wildfire, scarcity, composite risk and total risk.
- [x] Reproduce the AHP matrix, eigenvector weights, CI and CR.
- [x] Implement personnel, UAV and camera Gaussian fields with magnitude/range ordering and 3σ cutoff.
- [x] Implement integer upper limits, abstract budget feasibility, sparse hotspot candidates and fixed-round differential evolution.
- [x] Preserve and surface Equation (27)'s missing resource-to-risk coupling instead of adding an undocumented correction.
- [x] Build the interactive planner, methodology page, API error states and responsive presentation.
- [x] Add equation-level, budget, determinism, API, frontend helper and documentation tests.
- [x] Document every paper-to-code mapping, every reconstruction assumption and all unreproducible reported claims.
- [x] Run the final release verification, commit, create the public GitHub repository and push.

## Release commands

```bash
.venv/bin/python -m pytest services/optimizer/tests -q
npx pnpm@11.19.0 --filter web test
npx pnpm@11.19.0 --filter web lint
npx pnpm@11.19.0 --filter web build
```

## Completion boundary

Completion means the published model structure is executable and inspectable, not that the paper's reported Etosha/Yellowstone/Kakadu risk values are numerically validated. Those values require unpublished rasters, calibration, costs, experiments and a defined resource-to-risk objective link.
