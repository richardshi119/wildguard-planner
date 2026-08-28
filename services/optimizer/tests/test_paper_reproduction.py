import math
from pathlib import Path

import numpy as np

from paper_model.model import BASE_DENSITIES, PaperModel, PaperModelConfig


def small_config() -> PaperModelConfig:
    return PaperModelConfig(rows=16, columns=35, waterhole_count=12, hotspot_fraction=0.08)


def test_versioned_configuration_builds_the_default_reproduction():
    path = Path(__file__).resolve().parents[1] / "config" / "paper-reproduction.json"
    configured = PaperModelConfig.from_json(path)
    assert configured.rows == 160
    assert configured.columns == 350
    assert configured.waterhole_count == 86
    assert configured.seed == 20260315
    assert configured.camera_cost < configured.uav_cost < configured.personnel_cost
    assert configured.default_budget == 26000


def test_model_builds_every_paper_field_with_expected_shape():
    model = PaperModel(small_config())
    fields = model.build_fields(month=7)

    assert fields.mask.shape == (16, 35)
    assert fields.human_pressure.shape == fields.mask.shape
    assert fields.water_attraction.shape == fields.mask.shape
    assert fields.forage_quality.shape == fields.mask.shape
    assert fields.fire_probability.shape == fields.mask.shape
    assert fields.species_density.shape == (10, 16, 35)
    assert fields.composite_risk.shape == fields.mask.shape
    assert np.isfinite(fields.composite_risk[fields.mask]).all()


def test_species_density_follows_equation_10_without_hidden_multiplier():
    model = PaperModel(small_config())
    fields = model.build_fields(month=7)
    row, column = np.argwhere(fields.mask)[0]

    expected = BASE_DENSITIES[0] * (
        fields.water_attraction[row, column] + fields.forage_quality[row, column]
    ) / fields.human_pressure[row, column]

    assert math.isclose(fields.species_density[0, row, column], expected)


def test_july_matches_paper_seasonal_direction_against_january():
    model = PaperModel(small_config())
    january = model.build_fields(month=1)
    july = model.build_fields(month=7)

    assert july.water_attraction[july.mask].mean() > january.water_attraction[january.mask].mean()
    assert july.forage_quality[july.mask].mean() < january.forage_quality[january.mask].mean()
    assert july.fire_probability[july.mask].mean() > january.fire_probability[january.mask].mean()


def test_ahp_report_reproduces_paper_weights_and_consistency_ratio():
    report = PaperModel(small_config()).ahp_report()

    assert np.allclose(report.weights, [0.60942705, 0.19079379, 0.1264998, 0.07327936], atol=2e-3)
    assert math.isclose(report.consistency_ratio, 0.035, abs_tol=0.005)


def test_faithful_equation_27_is_independent_of_resource_deployment():
    model = PaperModel(small_config())
    fields = model.build_fields(month=7)

    empty = {"personnel": [], "uavs": [], "cameras": []}
    placed = {"personnel": [(4, 4)], "uavs": [(8, 12)], "cameras": [(10, 20)]}

    assert model.equation_27_objective(fields, empty) == model.equation_27_objective(fields, placed)
    assert model.resource_influence(placed).sum() > model.resource_influence(empty).sum()


def test_resource_gaussian_is_truncated_at_three_sigma():
    model = PaperModel(small_config())

    field = model._gaussian_sum([(5, 8)], alpha=1.0, sigma=2.5, truncate_sigma=3.0)

    assert field[8, 12] > 0
    assert field[8, 13] == 0


def test_reproduction_is_deterministic_and_reports_missing_coupling():
    model = PaperModel(small_config())
    first = model.simulate(month=7, resources={"personnel": 8, "uavs": 3, "cameras": 12}, budget=1160)
    second = model.simulate(month=7, resources={"personnel": 8, "uavs": 3, "cameras": 12}, budget=1160)

    assert first == second
    assert first["mode"] == "paper_faithful"
    assert first["diagnostics"]["resource_objective_coupling"] is False
    assert first["solver"]["identifiable_optimum"] is False
    assert len(first["heatmap"]) > 0
    assert sum(first["resource_usage"].values()) <= 23
    assert first["budget"]["used"] <= first["budget"]["limit"]


def test_budget_constraint_produces_a_feasible_integer_allocation():
    model = PaperModel(small_config())
    result = model.simulate(
        month=7,
        resources={"personnel": 8, "uavs": 3, "cameras": 12},
        budget=540,
    )

    assert result["budget"]["used"] <= 540
    assert all(isinstance(quantity, int) for quantity in result["resource_usage"].values())
    assert result["resource_usage"] != {"personnel": 8, "uavs": 3, "cameras": 12}
