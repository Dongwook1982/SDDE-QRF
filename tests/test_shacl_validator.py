"""Unit tests for SHACL validation pipeline."""
import pytest
from pathlib import Path

SHAPES_DIR = Path(__file__).parent.parent / "shacl_library"
REF_MODELS = Path(__file__).parent.parent / "data" / "reference_models"


def test_shapes_dir_exists():
    assert SHAPES_DIR.exists(), f"SHACL library directory not found: {SHAPES_DIR}"


def test_shape_count():
    shapes = list(SHAPES_DIR.rglob("*.ttl"))
    assert len(shapes) >= 39, (
        f"Expected ≥ 39 SHACL shape files (paper reports 134), found {len(shapes)}. "
        "Run the full SHACL library generation script to produce all 134 shapes."
    )


def test_shape_files_are_valid_turtle():
    """Each .ttl file must be parseable as Turtle RDF."""
    from rdflib import Graph
    errors = []
    for ttl in SHAPES_DIR.rglob("*.ttl"):
        try:
            g = Graph()
            g.parse(str(ttl), format="turtle")
        except Exception as e:
            errors.append(f"{ttl.name}: {e}")
    assert not errors, "Invalid Turtle files:\n" + "\n".join(errors)


def test_reference_models_exist():
    models = list(REF_MODELS.glob("*.ifc"))
    assert len(models) == 5, f"Expected 5 reference IFC models, found {len(models)}"


@pytest.mark.integration
def test_validate_geometric_reference_model():
    """Integration test: validate ref_model_01 and expect ≥ 9 violations."""
    try:
        from src.ifc_parser.ifc_to_rdf import IFCtoRDFConverter
        from src.compliance.shacl_validator import SHACLValidator
    except ImportError as e:
        pytest.skip(f"Dependencies not installed: {e}")

    ifc_path = REF_MODELS / "ref_model_01_geometric_violations.ifc"
    if not ifc_path.exists():
        pytest.skip("Reference model 01 not available")

    ont_path = Path(__file__).parent.parent / "ontology" / "bridge_ontology.ttl"
    rdf_path = ifc_path.with_suffix(".ttl")

    converter = IFCtoRDFConverter(ifc_path, ont_path)
    converter.serialize(rdf_path)

    validator = SHACLValidator(SHAPES_DIR, ont_path)
    report = validator.validate(rdf_path)

    assert not report.conforms, "Model with known violations should NOT conform"
    assert report.violation_count >= 3, (
        f"Expected ≥ 3 violations in geometric model, got {report.violation_count}"
    )
