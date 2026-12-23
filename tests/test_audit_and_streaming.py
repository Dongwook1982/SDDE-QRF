"""Audit tolerances, coordinate correction and the per-event anomaly filter."""
import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from apply_crs_offset import transform_wkt                                               # noqa: E402
from audit_inconsistencies import audit, classify                                        # noqa: E402
from src.digital_twin.streaming_pipeline import OutlierFilter, SemanticAlignmentLayer, SensorEvent  # noqa: E402


@pytest.mark.parametrize("kind,value,ref,expected", [
    ("required", "", "", "a"), ("required", "x", "", None),
    ("numeric", "105", "100", None), ("numeric", "105.1", "100", "b"), ("numeric", "94.9", "100", "b"),
    ("length_m", "6.30", "6.20", None), ("length_m", "6.31", "6.20", "b"),
    ("coordinate_m", "0;0.1", "0;0", None), ("coordinate_m", "0;0.8", "0;0", "c"),
    ("text", "Abc ", "abc", None), ("text", "MPa", "microstrain", "b"),
])
def test_tolerances(kind, value, ref, expected):
    assert classify({"kind": kind, "value": value, "reference": ref}) == expected


def test_audit_example():
    before, _ = audit(ROOT / "examples/audit/before.csv")
    after, _ = audit(ROOT / "examples/audit/after.csv")
    assert (sum(before.values()), sum(after.values())) == (7, 3)


def test_offset():
    assert transform_wkt("POINT(953000.25 1952000)", 1, 0, 0, 1, 0.5, 0.6) == "POINT(953000.75 1952000.6)"


def ev(v, t, kind="strain", unit="microstrain"):
    return SensorEvent("X", "", kind, v, unit, t, "")


def test_strain_filter_three_sigma():
    f = OutlierFilter()
    for i in range(200):
        f.update_baseline(ev(150 + (1 if i % 2 else -1), i * 100))
    assert not f.is_anomaly(ev(152.9, 20000))
    assert f.is_anomaly(ev(153.2, 20000))


def test_stress_unit_rejected():
    with pytest.raises(ValueError):
        SemanticAlignmentLayer({}).annotate_rdf(ev(185.3, 0, unit="MPa"), "G")


def test_sample_strain_unit():
    with open(ROOT / "data/sample_sensor_data/sample_shm_data.csv") as fh:
        assert {r["unit"] for r in csv.DictReader(fh) if r["sensor_type"] == "strain"} == {"microstrain"}
