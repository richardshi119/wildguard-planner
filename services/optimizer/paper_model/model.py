"""End-to-end executable reconstruction of equations (1)-(27).

The paper does not publish its GIS rasters, raw species densities, Gaussian
coefficients, hotspot percentage, or solver hyperparameters.  Those values are
therefore explicit reproduction assumptions in :class:`PaperModelConfig`.
The algebra and the missing resource-to-risk coupling in equation (27) are
preserved exactly rather than silently repaired.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from math import ceil
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

from .differential_evolution import solve


SPECIES_VALUES = np.asarray([0.65, 0.35, 0.50, 0.98, 0.45, 0.85, 0.92, 0.55, 0.30, 0.75])
BASE_DENSITIES = np.asarray([5.0, 18.0, 9.0, 0.35, 12.0, 2.1, 0.7, 7.5, 3.0, 1.8])
AHP_MATRIX = np.asarray(
    [[1, 5, 4, 6], [1 / 5, 1, 2, 3], [1 / 4, 1 / 2, 1, 2], [1 / 6, 1 / 3, 1 / 2, 1]],
    dtype=float,
)


@dataclass(frozen=True)
class PaperModelConfig:
    rows: int = 160
    columns: int = 350
    waterhole_count: int = 86
    hotspot_fraction: float = 0.005
    camp_alpha: float = 1.0
    road_alpha: float = 0.35
    camp_sigma: float = 13.0
    road_sigma: float = 3.5
    water_sigma: float = 7.5
    water_noise_amplitude: float = 0.03
    forage_north_slope: float = 0.35
    forage_east_scale: float = 0.70
    salt_pan_west_boundary: float = 0.56
    water_weight: float = 0.5
    forage_weight: float = 0.5
    personnel_alpha: float = 1.0
    uav_alpha: float = 0.7
    camera_alpha: float = 0.4
    personnel_sigma: float = 5.0
    uav_sigma: float = 9.0
    camera_sigma: float = 2.5
    personnel_cost: int = 100
    uav_cost: int = 40
    camera_cost: int = 10
    default_budget: int = 26000
    de_rounds: int = 30
    de_population: int = 20
    de_mutation: float = 0.8
    de_crossover: float = 0.7
    seed: int = 20260315

    @classmethod
    def from_json(cls, path: Path):
        return cls(**json.loads(path.read_text()))


@dataclass
class AHPReport:
    weights: np.ndarray
    lambda_max: float
    consistency_index: float
    consistency_ratio: float


@dataclass
class PaperFields:
    mask: np.ndarray
    terrain: np.ndarray
    boundary: np.ndarray
    human_pressure: np.ndarray
    water_attraction: np.ndarray
    forage_quality: np.ndarray
    fire_probability: np.ndarray
    species_density: np.ndarray
    poaching_risk: np.ndarray
    conflict_risk: np.ndarray
    resource_stress: np.ndarray
    composite_risk: np.ndarray


class PaperModel:
    def __init__(self, config: PaperModelConfig = PaperModelConfig()):
        self.config = config
        self._rng = np.random.default_rng(config.seed)
        self._y, self._x = np.mgrid[0 : config.rows, 0 : config.columns]
        self._mask = self._build_mask()
        self._camps = self._build_camps()
        self._roads = self._build_roads()
        self._waterholes = self._build_waterholes()

    def _build_mask(self) -> np.ndarray:
        x = self._x / max(1, self.config.columns - 1)
        y = self._y / max(1, self.config.rows - 1)
        corridor = ((x - 0.50) / 0.55) ** 2 + ((y - (0.48 + 0.10 * np.sin(x * 7))) / 0.34) ** 2 <= 1
        western = ((x - 0.13) / 0.18) ** 2 + ((y - 0.47) / 0.30) ** 2 <= 1
        eastern = ((x - 0.84) / 0.21) ** 2 + ((y - 0.57) / 0.42) ** 2 <= 1
        salt_pan = ((x - 0.53) / 0.17) ** 2 + ((y - 0.62) / 0.22) ** 2 <= 1
        return (corridor | western | eastern) & ~salt_pan

    def _build_camps(self) -> List[Tuple[float, float]]:
        return [(18, 67), (58, 79), (196, 48), (294, 114)]

    def _build_roads(self) -> List[Tuple[float, float]]:
        xs = np.linspace(8, self.config.columns - 9, 120)
        ys = self.config.rows * (0.46 + 0.10 * np.sin(xs / max(1, self.config.columns) * 7))
        return list(zip(xs.tolist(), ys.tolist()))

    def _build_waterholes(self) -> List[Tuple[float, float]]:
        rng = np.random.default_rng(self.config.seed + 1)
        indices = np.linspace(0, len(self._roads) - 1, self.config.waterhole_count).astype(int)
        return [
            (self._roads[i][0] + rng.uniform(-2.5, 2.5), self._roads[i][1] + rng.uniform(-3.0, 3.0))
            for i in indices
        ]

    def _gaussian_sum(
        self,
        sources: Sequence[Tuple[float, float]],
        alpha: float,
        sigma: float,
        truncate_sigma: float | None = None,
    ) -> np.ndarray:
        field = np.zeros_like(self._x, dtype=float)
        denominator = 2 * sigma**2
        for sx, sy in sources:
            distance_squared = (self._x - sx) ** 2 + (self._y - sy) ** 2
            contribution = alpha * np.exp(-distance_squared / denominator)
            if truncate_sigma is not None:
                contribution = np.where(distance_squared <= (truncate_sigma * sigma) ** 2, contribution, 0)
            field += contribution
        return field

    def ahp_report(self) -> AHPReport:
        eigenvalues, eigenvectors = np.linalg.eig(AHP_MATRIX)
        index = int(np.argmax(eigenvalues.real))
        lambda_max = float(eigenvalues[index].real)
        vector = np.abs(eigenvectors[:, index].real)
        weights = vector / vector.sum()
        consistency_index = (lambda_max - 4) / 3
        consistency_ratio = consistency_index / 1.12
        return AHPReport(weights, lambda_max, consistency_index, consistency_ratio)

    def _season_coefficients(self, month: int) -> Tuple[float, float]:
        dry_peak = np.cos(2 * np.pi * (month - 7) / 12)
        water = 0.55 + 0.45 * dry_peak
        forage = 0.775 - 0.225 * dry_peak
        return float(water), float(forage)

    def build_fields(self, month: int) -> PaperFields:
        if month < 1 or month > 12:
            raise ValueError("month must be between 1 and 12")
        cfg = self.config
        x_normalized = self._x / max(1, cfg.columns - 1)
        y_normalized = self._y / max(1, cfg.rows - 1)
        terrain = np.clip(0.25 + 0.35 * (1 - y_normalized) + 0.25 * np.abs(np.sin(x_normalized * 9)), 0.05, 1)
        boundary = self._mask & ~(
            np.roll(self._mask, 1, 0)
            & np.roll(self._mask, -1, 0)
            & np.roll(self._mask, 1, 1)
            & np.roll(self._mask, -1, 1)
        )
        human_pressure = self._gaussian_sum(self._camps, cfg.camp_alpha, cfg.camp_sigma)
        human_pressure += self._gaussian_sum(self._roads, cfg.road_alpha, cfg.road_sigma)
        human_pressure = np.maximum(human_pressure, 1e-6)

        water_coefficient, forage_coefficient = self._season_coefficients(month)
        water_rng = np.random.default_rng(cfg.seed + 1000 + month)
        water = water_coefficient * self._gaussian_sum(self._waterholes, 1.0, cfg.water_sigma)
        water = np.maximum(water + water_rng.uniform(-cfg.water_noise_amplitude, cfg.water_noise_amplitude, water.shape), 1e-6)
        north = cfg.forage_north_slope * y_normalized
        east = cfg.forage_east_scale * np.log1p(np.exp((x_normalized - cfg.salt_pan_west_boundary) * 8)) / 8
        forage_base = 0.15 + north + east
        forage = np.maximum(forage_base * forage_coefficient, 1e-6)

        rng = np.random.default_rng(cfg.seed + month)
        fire_mean = np.clip(0.55 * (1 - forage_coefficient) + 0.18 * terrain, 0.01, 0.95)
        fire = np.clip(rng.normal(fire_mean, 0.035), 0, 1)

        species_density = BASE_DENSITIES[:, None, None] * (water + forage)[None, :, :] / human_pressure[None, :, :]
        species_density[:, ~self._mask] = 0

        total_density = species_density.sum(axis=0)
        conservation_value = (species_density * SPECIES_VALUES[:, None, None]).sum(axis=0)
        poaching = conservation_value / np.maximum(terrain, 1e-6)
        conflict = human_pressure * total_density
        resource_stress = 1 / np.maximum(cfg.water_weight * water + cfg.forage_weight * forage, 1e-6)
        weights = self.ahp_report().weights
        composite = weights[0] * poaching + weights[1] * fire + weights[2] * conflict + weights[3] * resource_stress
        for array in (terrain, human_pressure, water, forage, fire, poaching, conflict, resource_stress, composite):
            array[~self._mask] = 0
        return PaperFields(
            self._mask.copy(), terrain, boundary.astype(float), human_pressure, water, forage, fire,
            species_density, poaching, conflict, resource_stress, composite,
        )

    def resource_influence(self, deployments: Dict[str, Sequence[Tuple[int, int]]]) -> np.ndarray:
        cfg = self.config
        settings = {
            "personnel": (cfg.personnel_alpha, cfg.personnel_sigma),
            "uavs": (cfg.uav_alpha, cfg.uav_sigma),
            "cameras": (cfg.camera_alpha, cfg.camera_sigma),
        }
        influence = np.zeros_like(self._x, dtype=float)
        for resource, positions in deployments.items():
            alpha, sigma = settings[resource]
            influence += self._gaussian_sum(
                [(column, row) for row, column in positions],
                alpha,
                sigma,
                truncate_sigma=3.0,
            )
        influence[~self._mask] = 0
        return influence

    def equation_27_objective(self, fields: PaperFields, deployments: Dict[str, Sequence[Tuple[int, int]]]) -> float:
        # Equation (27) sums R_mn from equations (11)-(17).  It does not contain
        # I(m,n) from equation (25), so deployments intentionally do not enter.
        del deployments
        return float(fields.composite_risk[fields.mask].sum())

    def _decode_deployments(self, vector: Sequence[float], candidates: Sequence[Tuple[int, int]], resources: Dict[str, int]):
        deployments: Dict[str, List[Tuple[int, int]]] = {name: [] for name in resources}
        candidate_count = len(candidates)
        for resource_index, (name, count) in enumerate(resources.items()):
            scores = np.asarray(vector[resource_index * candidate_count : (resource_index + 1) * candidate_count])
            order = np.argsort(scores)[::-1]
            for unit in range(count):
                deployments[name].append(candidates[int(order[unit % candidate_count])])
        return deployments

    def _budget_feasible_resources(self, resources: Dict[str, int], budget: int) -> Tuple[Dict[str, int], int]:
        costs = {
            "personnel": self.config.personnel_cost,
            "uavs": self.config.uav_cost,
            "cameras": self.config.camera_cost,
        }
        requested_cost = sum(resources[name] * costs[name] for name in costs)
        if requested_cost <= budget:
            return resources.copy(), requested_cost

        scale = budget / max(requested_cost, 1)
        feasible = {name: int(np.floor(resources[name] * scale)) for name in costs}
        used = sum(feasible[name] * costs[name] for name in costs)
        for name in sorted(costs, key=costs.get):
            while feasible[name] < resources[name] and used + costs[name] <= budget:
                feasible[name] += 1
                used += costs[name]
        return feasible, used

    def _heatmap(self, fields: PaperFields) -> List[Dict[str, float]]:
        risk = fields.composite_risk
        positive = risk[fields.mask]
        maximum = float(positive.max()) if positive.size else 1.0
        row_step = max(1, ceil(self.config.rows / 20))
        column_step = max(1, ceil(self.config.columns / 35))
        output = []
        for row in range(0, self.config.rows, row_step):
            for column in range(0, self.config.columns, column_step):
                if fields.mask[row, column]:
                    output.append({"row": row, "column": column, "risk": float(risk[row, column] / maximum)})
        return output

    def simulate(self, month: int, resources: Dict[str, int], budget: int | None = None) -> Dict[str, object]:
        fields = self.build_fields(month)
        budget_limit = self.config.default_budget if budget is None else budget
        feasible_resources, budget_used = self._budget_feasible_resources(resources, budget_limit)
        flat_indices = np.flatnonzero(fields.mask)
        candidate_count = max(1, int(len(flat_indices) * self.config.hotspot_fraction))
        ranked = flat_indices[np.argsort(fields.composite_risk.flat[flat_indices])[-candidate_count:]]
        candidates = [tuple(map(int, np.unravel_index(index, fields.mask.shape))) for index in ranked]
        bounds = [(0.0, 1.0)] * (len(candidates) * 3)
        constant_risk = self.equation_27_objective(fields, {})
        vector, score = solve(
            lambda _: constant_risk,
            bounds,
            rounds=self.config.de_rounds,
            population_size=self.config.de_population,
            mutation=self.config.de_mutation,
            crossover=self.config.de_crossover,
            seed=self.config.seed,
        )
        deployments = self._decode_deployments(vector, candidates, feasible_resources)
        influence = self.resource_influence(deployments)
        report = self.ahp_report()
        compact_deployments = []
        for name, positions in deployments.items():
            counts: Dict[Tuple[int, int], int] = {}
            for position in positions:
                counts[position] = counts.get(position, 0) + 1
            compact_deployments.extend(
                {"resource": name, "row": row, "column": column, "quantity": quantity}
                for (row, column), quantity in counts.items()
            )
        return {
            "mode": "paper_faithful",
            "month": month,
            "grid": {"rows": self.config.rows, "columns": self.config.columns, "active_cells": int(fields.mask.sum())},
            "ahp": {
                "weights": report.weights.tolist(),
                "lambda_max": report.lambda_max,
                "consistency_index": report.consistency_index,
                "consistency_ratio": report.consistency_ratio,
            },
            "risk": {"equation_27_total": constant_risk, "solver_score": score, "display_max_normalized": 1.0},
            "budget": {
                "limit": budget_limit,
                "used": budget_used,
                "costs": {
                    "personnel": self.config.personnel_cost,
                    "uavs": self.config.uav_cost,
                    "cameras": self.config.camera_cost,
                },
                "cost_values_are_reproduction_assumptions": True,
            },
            "resource_usage": {name: len(positions) for name, positions in deployments.items()},
            "deployments": compact_deployments,
            "heatmap": self._heatmap(fields),
            "resource_influence_summary": {"maximum": float(influence.max()), "mean_active": float(influence[fields.mask].mean())},
            "solver": {
                "algorithm": "fixed-round differential evolution",
                "rounds": self.config.de_rounds,
                "population": self.config.de_population,
                "mutation": self.config.de_mutation,
                "crossover": self.config.de_crossover,
                "seed": self.config.seed,
                "candidate_hotspots": len(candidates),
                "kernel_truncation_sigma": 3,
                "identifiable_optimum": False,
            },
            "diagnostics": {
                "resource_objective_coupling": False,
                "reason": "Paper equation (27) does not connect equation (25) resource influence to equations (11)-(17).",
            },
            "assumptions": asdict(self.config),
        }
