"""Entity counter: totals, type objects, quoted text and split statements."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from count_ifc_entities import count   # noqa: E402


def test_small_file(tmp_path):
    f = tmp_path / "m.ifc"
    f.write_text("DATA;\n#1=IFCBEAM('a','#9=IFCBEAM(',\n$);\n#2= IFCBEAMTYPE('it''s');#3=IFCBEAM('b');\n"
                 "#4=(IFCA()IFCB());\nENDSEC;\n")
    assert count(f) == {"IFCBEAM": 2, "IFCBEAMTYPE": 1, "COMPLEX_INSTANCE": 1}


@pytest.mark.parametrize("path", sorted((ROOT / "data/reference_models").glob("*.ifc")), ids=lambda p: p.stem)
def test_reference_models(path):
    ifcopenshell = pytest.importorskip("ifcopenshell")
    model, c = ifcopenshell.open(str(path)), count(path)
    assert sum(c.values()) == len(list(model))
    for name in ("IfcBeam", "IfcColumn", "IfcSlab"):
        assert c[name.upper()] == len(model.by_type(name, include_subtypes=False)) == 3
