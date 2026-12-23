"""Each of the 22 SWRL rules must fire on a violating case and stay silent on a compliant one."""
import sys
from pathlib import Path

import pytest
from rdflib import Graph, Literal
from rdflib.namespace import RDF

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.compliance.swrl_engine import EX, IFC, evaluate, parse_rules  # noqa: E402

RULES = parse_rules(ROOT / "swrl_rules/bridge_structural_rules.swrl")
pair = lambda a, b, bad, ok: ({a: bad, b: 10}, {a: ok, b: 10})
CASES = {
    "S01": ("IfcSlab", {"slabType": "BridgeDeck", "concreteGrade": 25}, {"slabType": "BridgeDeck", "concreteGrade": 30}),
    "S02": ("IfcColumn", {"reinforcementRatio": 0.0015}, {"reinforcementRatio": 0.002}),
    "S03": ("IfcColumn", {"reinforcementRatio": 0.09}, {"reinforcementRatio": 0.08}),
    "S04": ("IfcTendon", {"jackingStress": 1500, "prestressUltimate": 1860}, {"jackingStress": 1480, "prestressUltimate": 1860}),
    "S05": ("IfcColumn", {"effectiveLength": 6700, "radiusOfGyration": 300}, {"effectiveLength": 6500, "radiusOfGyration": 300}),
    "S06": ("IfcBeam", {"shearReinfRatio": 0.5, "concreteGrade": 40}, {"shearReinfRatio": 0.53, "concreteGrade": 40}),
    "S07": ("IfcElement", *pair("developmentLengthProvided", "developmentLengthRequired", 9, 10)),
    "S08": ("IfcElement", *pair("spliceLengthProvided", "spliceLengthRequired", 9, 10)),
    "S09": ("IfcElement", *pair("calculatedCrackWidth", "crackWidthLimit", 11, 10)),
    "S10": ("IfcElement", *pair("fatigueStressRange", "fatigueResistance", 11, 10)),
    "S11": ("IfcColumn", *pair("confinementRatioProvided", "confinementRatioRequired", 9, 10)),
    "S12": ("IfcSlab", *pair("cantileverThickness", "cantileverThicknessRequired", 9, 10)),
    "S13": ("IfcBuildingElementProxy", *pair("bearingShapeFactor", "bearingShapeFactorRequired", 9, 10)),
    "S14": ("IfcWall", *pair("foundationEccentricity", "foundationEccentricityLimit", 11, 10)),
    "S15": ("IfcPile", {"pileSpacing": 2000, "pileDiameter": 1000, "pileSpacingRatioRequired": 2.5},
            {"pileSpacing": 2500, "pileDiameter": 1000, "pileSpacingRatioRequired": 2.5}),
    "S16": ("IfcPile", *pair("shaftDiameter", "shaftDiameterRequired", 9, 10)),
    "S17": ("IfcMember", *pair("postSpacing", "postSpacingLimit", 11, 10)),
    "S18": ("IfcBuildingElementProxy",
            {"jointMovementCapacity": 20, "thermalCoefficient": 1e-5, "temperatureRange": 50, "expansionLength": 60000},
            {"jointMovementCapacity": 40, "thermalCoefficient": 1e-5, "temperatureRange": 50, "expansionLength": 60000}),
    "S19": ("IfcElement", *pair("spliceRebarRatio", "spliceRebarRatioRequired", 9, 10)),
    "S20": ("IfcBeam", *pair("estimatedPrestressLoss", "designPrestressLoss", 11, 10)),
    "S21": ("IfcBeam", *pair("distributionFactorUsed", "distributionFactorRequired", 9, 10)),
    "S22": ("IfcBeam", *pair("predictedCamber", "camberLimit", 11, 10)),
}


def fired(cls, props):
    g = Graph()
    g.add((EX.item, RDF.type, IFC[cls]))
    for k, v in props.items():
        g.add((EX.item, EX[k], Literal(v)))
    return {f.rule_id for f in evaluate(g, RULES)}


def test_rule_count():
    assert [r.rule_id for r in RULES] == [f"S{i:02d}" for i in range(1, 23)]


@pytest.mark.parametrize("rid", CASES)
def test_rule(rid):
    cls, bad, ok = CASES[rid]
    assert fired(cls, bad) == {rid}
    assert fired(cls, ok) == set()
