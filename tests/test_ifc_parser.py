"""Unit tests for IFC to RDF conversion."""
import pytest
from pathlib import Path

REF_MODELS = Path(__file__).parent.parent / "data" / "reference_models"


def test_reference_model_parseable():
    """Reference models must be valid IFC files."""
    try:
        import ifcopenshell
    except ImportError:
        pytest.skip("ifcopenshell not installed")

    ifc_path = REF_MODELS / "ref_model_01_geometric_violations.ifc"
    if not ifc_path.exists():
        pytest.skip("Reference model not available")

    model = ifcopenshell.open(str(ifc_path))
    assert model is not None


def test_sample_sensor_data_format():
    """Sample sensor CSV must have correct schema."""
    import csv
    csv_path = Path(__file__).parent.parent / "data" / "sample_sensor_data" / "sample_shm_data.csv"
    assert csv_path.exists()

    with open(csv_path) as f:
        reader = csv.DictReader(f)
        expected_cols = {"timestamp_ms", "sensor_id", "ifc_guid", "sensor_type", "value", "unit"}
        assert expected_cols.issubset(set(reader.fieldnames or []))
        rows = list(reader)
        assert len(rows) > 0
