# Paper-to-code mapping

The authoritative executable path is `services/optimizer/paper_model/model.py`. All values not supplied by the source paper live in `services/optimizer/config/paper-reproduction.json`; tests prevent those assumptions from being confused with published values.

| Equation / method | Mathematical role | Executable location | Verification |
|---|---|---|---|
| (1) | `160 × 350` grid and eligible-area mask Ω | `PaperModel.__init__`, `_build_mask` | `test_model_builds_every_paper_field_with_expected_shape` |
| (2) | camp and road Gaussian human pressure | `_build_camps`, `_build_roads`, `_gaussian_sum`, `build_fields` | shape and finite-field test |
| (3)–(4) | 86-waterhole Gaussian attraction, cosine season and uniform noise | `_build_waterholes`, `_season_coefficients`, `build_fields` | configuration and January/July tests |
| (5)–(7) | north–south linear forage, east–west SoftPlus and opposite seasonal phase | `build_fields` | January/July test |
| (8)–(9) | seeded normal fire probability with seasonal mean | `build_fields` | January/July and deterministic tests |
| (10) | ten species densities `D_base(W+F)/HP` | `BASE_DENSITIES`, `build_fields` | `test_species_density_follows_equation_10_without_hidden_multiplier` |
| (11)–(12) | composite and total park risk | `build_fields`, `equation_27_objective` | objective-independence and deterministic tests |
| (13)–(14) | species conservation value and poaching `V/G` | `SPECIES_VALUES`, `build_fields` | AHP/field tests |
| (15) | human–wildlife conflict `HP × D` | `build_fields` | field test |
| (16) | wildfire risk | `build_fields` | seasonal test |
| (17) | reciprocal water/forage scarcity | `build_fields` | field test |
| (18)–(21) | AHP eigenvector, CI and CR | `AHP_MATRIX`, `ahp_report` | `test_ahp_report_reproduces_paper_weights_and_consistency_ratio` |
| (22) | weights `[0.60942705, 0.19079379, 0.1264998, 0.07327936]` | `ahp_report`, fixed UI display | same AHP test |
| (23)–(25) | per-resource Gaussian influence and summed field | `resource_influence` | influence and 3σ tests |
| (26) | resource cost ordering `camera < UAV < personnel` | JSON config, `_budget_feasible_resources` | configuration and budget tests |
| (27) | integer resource/budget constraints and total-risk minimization | `simulate`, `_budget_feasible_resources`, `_decode_deployments`, `equation_27_objective` | budget, API and missing-coupling tests |
| §4.4.1 | top-risk sparse candidates | `simulate` candidate ranking | deterministic result test |
| §4.4.1 | 3σ kernel cutoff | `_gaussian_sum(..., truncate_sigma=3)` | `test_resource_gaussian_is_truncated_at_three_sigma` |
| §4.4.1 | fixed-round differential evolution | `paper_model/differential_evolution.py`, called by `simulate` | deterministic result and API tests |

## Deliberately preserved model defect

Equation (25) defines resource influence, but Equation (27) minimizes the unchanged risk from Equations (11)–(17). `equation_27_objective` therefore does not use deployments. The returned placements are deterministic feasible points in a tied objective, not evidence of a unique optimum. The API exposes this as `resource_objective_coupling: false` and `identifiable_optimum: false`.

## Research sections that cannot be numerically replayed

The paper reports risk `0.173` for Etosha, `0.148` for Yellowstone, `0.162` for Kakadu, a budget inflection near `2.68 million`, and sensitivity conclusions about poaching and personnel. It does not provide the raw arrays, park-specific transformations, cost scale, trial outputs, or code needed to regenerate those figures. They are treated as reported claims, not executable fixtures. Recreating them as hard-coded product outputs would be less faithful than marking them unreproduced.
