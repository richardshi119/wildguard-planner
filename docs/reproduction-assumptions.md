# Reproduction assumptions

## Published structure retained exactly

The executable model retains the `160 × 350` grid, 86 waterholes, four risk categories, ten species layers, AHP pairwise matrix and published weights, personnel/UAV/camera ordering, sparse high-risk candidates, 3σ resource-kernel truncation, integer quantities, budget feasibility, fixed-round differential evolution, and monthly seasonal phase. It also retains the missing resource-to-risk link in Equation (27), because inventing that link would change the paper's optimization problem.

## Values reconstructed because they are absent

The source paper does not publish the exact park mask; camp, road, waterhole, or species raster coordinates; species baseline-density rasters; Gaussian magnitudes or ranges; water-noise magnitude; forage coefficients; resource prices; budget units; hotspot fraction; differential-evolution population, mutation, crossover, rounds, or seed. The repository supplies deterministic synthetic values for each in `services/optimizer/config/paper-reproduction.json` and `paper_model/model.py`.

The assumed costs are `100` per personnel unit, `40` per UAV unit, and `10` per camera unit. Only their ordering comes from the paper. The default budget `26,000` exactly permits the paper's baseline upper limits of 200 personnel, 50 UAVs, and 400 cameras under those assumed prices. These units are abstract and must not be interpreted as dollars or another real currency.

## Feasibility tie-break

Because the published objective is constant with respect to deployment, every feasible allocation ties. When the requested upper limits exceed the budget, the implementation proportionally scales integer quantities and spends any remaining budget on the cheapest still-available resource. This is a deterministic feasibility tie-break, not an optimum claimed by the paper.

## Synthetic geography

The reserve silhouette, salt-pan exclusion, four camps, road curve, and 86 waterhole coordinates are generated rather than georeferenced. The UI displays grid row/column positions only. It contains no real endangered-animal locations, patrol routes, incident data, or operational access information.

## Claims not independently reproduced

The reported Etosha, Yellowstone, and Kakadu minimum risks, budget inflection, long-term population projections, sensitivity chart ranges, and staffing conclusions cannot be regenerated from the publication alone. This repository neither hard-codes those outputs nor claims validation. A numerical reproduction would require the authors' raw rasters, preprocessing, calibrated parameters, cost table, exact objective coupling, and experimental scripts.
