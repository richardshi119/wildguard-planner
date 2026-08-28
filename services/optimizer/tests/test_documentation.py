from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def test_readme_discloses_faithful_scope_and_missing_coupling():
    readme = (ROOT / "README.md").read_text().lower()
    assert "paper-faithful" in readme
    assert "equation (27)" in readme
    assert "does not connect" in readme
    assert "synthetic" in readme
    assert "not operational guidance" in readme


def test_methodology_page_maps_equations_to_source_modules():
    methodology = (ROOT / "apps/web/app/methodology/page.tsx").read_text()
    assert "Equations 1–10" in methodology
    assert "Equations 11–22" in methodology
    assert "Equations 23–27" in methodology
    assert "paper_model/model.py" in methodology
