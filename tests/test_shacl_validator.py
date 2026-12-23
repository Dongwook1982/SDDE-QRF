"""Rule library, reference-model and replay tests."""
import importlib.util
import sys
from pathlib import Path

import pytest
from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_shape_count():
    assert len(list((ROOT / "shacl_library").rglob("*.ttl"))) == 134


@pytest.mark.parametrize("ttl", sorted((ROOT / "shacl_library").rglob("*.ttl")), ids=lambda p: p.stem)
def test_shape_parses(ttl):
    assert len(Graph().parse(str(ttl), format="turtle")) > 0


def test_ontology_parses():
    assert len(Graph().parse(str(ROOT / "ontology/bridge_ontology.ttl"), format="turtle")) > 0


def test_reference_models():
    res = load(ROOT / "scripts/run_reference_tests.py").run()
    assert res["total"] == {"seeded": 47, "TP": 47, "TP_SHACL": 43, "TP_SWRL": 4, "FN": 0, "FP": 0}


def test_replay():
    r = load(ROOT / "examples/replay/run_replay.py").run()
    steps = {x["step"].split(" (")[0]: x for x in r["steps"]}
    assert r["input"]["data_origin"] == ["synthetic"]
    assert [steps["per-event filter"][k] for k in ("samples", "flagged", "baseline_evaluated", "baseline_flagged")] == [6001, 22, 5970, 21]
    assert r["event"]["fixture_role"] == "Injected anomaly"
    assert (r["event"]["baseline_mean"], r["event"]["increase_pct"]) == (151.6337, 18.71)
    assert steps["RDF assertion"]["value"] == ["180.0"]
    assert [(v["shape"], v["value"]) for v in steps["SHACL validation"]["violations"]] == [("LOAD_01", "487.0")]
    assert [(c["after"], c["alert"]) for c in steps["alert rule"]["cases"]] == [(69.3, True), (71.9, False)]
