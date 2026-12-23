#!/usr/bin/env python3
"""
Generate the five reference IFC 4.3 models with 47 seeded violations.

Each model starts from a baseline in which every property targeted by a SHACL
shape holds a compliant value. The violations in SEEDS are then introduced one
by one, so each seed is known by rule id and element GlobalId. The seeds are
written to seeded_violations.json, the answer key for run_reference_tests.py.

The models are synthetic test fixtures, not bridge designs.
"""
import json
import uuid
from pathlib import Path

import ifcopenshell
import ifcopenshell.guid
from rdflib import Graph, Namespace
from rdflib.namespace import RDF

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "reference_models"
SH = Namespace("http://www.w3.org/ns/shacl#")
REMOVE = object()

ELEMENT_CLASSES = ["IfcColumn", "IfcBeam", "IfcSlab", "IfcWall", "IfcMember",
                   "IfcBuildingElementProxy", "IfcTendon", "IfcCovering",
                   "IfcPile", "IfcRailing", "IfcCurtainWall"]
OTHER_CLASSES = ["IfcSpace", "IfcBuildingStorey", "IfcOrganization", "IfcTypeObject"]
# Set from IFC attributes or relations, not from property sets
SCHEMA_PATHS = {"GlobalId", "Name", "description", "objectPlacement", "elevation",
                "productRepresentation", "typeObjectReference", "materialLayers",
                "materialConstituentSet", "classificationReference",
                "Pset_ColumnCommon", "Pset_BeamCommon", "Pset_SlabCommon"}

GEO, MAT, MIX3, MIX4, MIX5 = ("ref_model_01_geometric_violations", "ref_model_02_material_violations",
                              "ref_model_03_mixed_violations", "ref_model_04_mixed_violations",
                              "ref_model_05_mixed_violations")
# (rule id, IFC class, element index, property, seeded value)
SEEDS = {
    GEO: [("GEO_01", "IfcColumn", 0, "concreteCoverDepth", 40),
          ("GEO_02", "IfcColumn", 1, "crossSectionWidth", 300),
          ("GEO_03", "IfcBeam", 0, "effectiveDepth", 1100),
          ("GEO_04", "IfcSlab", 0, "slabThickness", 150),
          ("GEO_05", "IfcMember", 0, "stirrupSpacing", 350),
          ("GEO_06", "IfcBuildingElementProxy", 0, "jointGap", 60),
          ("GEO_07", "IfcBeam", 1, "pierCapWidth", 700),
          ("GEO_08", "IfcBuildingElementProxy", 1, "bearingPadArea", 40000),
          ("GEO_09", "IfcWall", 0, "abutmentWidth", 900)],
    MAT: [("MAT_01", "IfcColumn", 0, "concreteGrade", 24),
          ("MAT_02", "IfcMember", 0, "concreteGrade", 24),
          ("MAT_03", "IfcSlab", 0, "concreteGrade", 25),
          ("MAT_04", "IfcColumn", 1, "rebarYieldStrength", 300),
          ("MAT_05", "IfcBeam", 0, "prestressTensileStrength", 1700),
          ("MAT_06", "IfcBuildingElementProxy", 0, "elastomericModulus", 0.8),
          ("MAT_07", "IfcCovering", 0, "waterproofingThickness", 3),
          ("MAT_09", "IfcColumn", 2, "rebarElongation", 8),
          ("MAT_16", "IfcSlab", 1, "waterCementRatio", 0.5),
          ("MAT_20", "IfcBeam", 1, "initialPrestressLoss", 18)],
    MIX3: [("LOAD_01", "IfcColumn", 0, "loadCapacity", 487),
           ("LOAD_02", "IfcBeam", 0, "flexuralCapacity", 1800),
           ("LOAD_03", "IfcSlab", 0, "shearCapacity", 250),
           ("LOAD_05", "IfcWall", 0, "bearingCapacity", 120),
           ("LOAD_06", "IfcBuildingElementProxy", 0, "verticalLoadCapacity", 900),
           ("LOAD_07", "IfcBeam", 1, "deflectionRatio", 0.003),
           ("FIRE_01", "IfcColumn", 1, "fireRating", 90),
           ("FIRE_04", "IfcMember", 0, "fireRating", 90),
           ("FIRE_11", "IfcMember", 1, "fireProtectionThickness", 15),
           ("FIRE_12", "IfcWall", 1, "fireRating", 90)],
    MIX4: [("COMP_03", "IfcSlab", 0, "nominalThickness", REMOVE),
           ("COMP_05", "IfcBeam", 0, "Name", REMOVE),
           ("COMP_12", "IfcColumn", 0, "description", REMOVE),
           ("COMP_15", "IfcColumn", 1, "loadBearing", REMOVE),
           ("COMP_18", "IfcBeam", 1, "grossVolume", REMOVE),
           ("COBIE_01", "IfcColumn", 2, "cobieComponentType", REMOVE),
           ("COBIE_03", "IfcBuildingElementProxy", 0, "cobieManufacturer", REMOVE),
           ("COBIE_04", "IfcTypeObject", 0, "cobieWarrantyDuration", REMOVE),
           ("COBIE_11", "IfcSlab", 1, "cobieInstallationDate", REMOVE)],
    MIX5: [("GEO_12", "IfcWall", 0, "wallThickness", 250),
           ("MAT_11", "IfcBeam", 0, "groutCompressiveStrength", 25),
           ("LOAD_18", "IfcWall", 1, "overturningFoS", 1.8),
           ("COMP_10", "IfcMember", 0, "materialConstituentSet", REMOVE),
           ("COBIE_06", "IfcBuildingElementProxy", 0, "cobieSerialNumber", REMOVE),
           # Detectable only by SWRL: no SHACL shape targets these properties
           ("S02", "IfcColumn", 0, "reinforcementRatio", 0.0015),
           ("S04", "IfcTendon", 0, "jackingStress", 1560),
           ("S05", "IfcColumn", 1, "effectiveLength", 9000),
           ("S06", "IfcBeam", 1, "shearReinfRatio", 0.30)],
}
# Compliant values for properties used only by SWRL rules S01-S06
SWRL_BASELINE = {
    "IfcColumn": {"reinforcementRatio": 0.015, "effectiveLength": 6000, "radiusOfGyration": 300},
    "IfcTendon": {"jackingStress": 1395, "prestressUltimate": 1860},
    "IfcBeam": {"shearReinfRatio": 0.60},
    "IfcSlab": {"slabType": "BridgeDeck"},
}


# Rules that express the same requirement as the seeded shape (counted once)
EQUIVALENT = {"MAT_03": ["S01"]}


def compliant_values():
    """{IFC class: {property: compliant value}} derived from the shape library."""
    lo, hi, text = {}, {}, {}
    for ttl in sorted((ROOT / "shacl_library").rglob("*.ttl")):
        g = Graph().parse(str(ttl), format="turtle")
        for node in g.subjects(RDF.type, SH.NodeShape):
            cls = str(g.value(node, SH.targetClass)).split("#")[-1]
            for p in g.objects(node, SH.property):
                key = (cls, str(g.value(p, SH.path)).split("#")[-1])
                mn, mx = g.value(p, SH.minInclusive), g.value(p, SH.maxInclusive)
                if mn is not None:
                    lo[key] = max(lo.get(key, 0), float(mn))
                elif mx is not None:
                    hi[key] = min(hi.get(key, 1e99), float(mx))
                else:
                    text[key] = 1 if g.value(p, SH.datatype) is not None else "Specified"
    out = {}
    for (cls, prop), v in {**text, **{k: x * 0.9 for k, x in hi.items()},
                           **{k: x * 1.1 for k, x in lo.items()}}.items():
        out.setdefault(cls, {})[prop] = round(v, 6) if isinstance(v, float) else v
    # MAT_01/02/03 give a grade per class; S01 and S06 also read it on slabs and beams
    out["IfcBeam"].setdefault("concreteGrade", 40)
    return out


def guid(*parts):
    return ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, "/".join(map(str, parts))).hex)


def build(name, seeds, values):
    f = ifcopenshell.file(schema="IFC4X3")
    f.header.file_name.name = f"{name}.ifc"
    f.header.file_name.time_stamp = "2026-12-22T00:00:00"   # fixed for reproducible files
    n = f.createIfcDirection
    origin = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.0, 0.0, 0.0)), n((0.0, 0.0, 1.0)), n((1.0, 0.0, 0.0)))
    ctx = f.createIfcGeometricRepresentationContext(None, "Model", 3, 1e-5, origin, None)
    units = f.createIfcUnitAssignment([f.createIfcSIUnit(None, "LENGTHUNIT", "MILLI", "METRE")])
    project = f.createIfcProject(guid(name, "project"), None, "SDDE-QRF reference model", "Synthetic test fixture",
                                 None, None, None, [ctx], units)
    seeded = {(c, i, p): v for _, c, i, p, v in seeds}
    key = []

    def value(cls, i, prop, default):
        return seeded.get((cls, i, prop), default)

    def pset(ent, title, props, gid):
        vals = []
        for k, v in props.items():
            if v is REMOVE:
                continue
            if isinstance(v, str):
                nominal = f.createIfcLabel(v)
            else:
                nominal = f.createIfcReal(float(v))
            vals.append(f.createIfcPropertySingleValue(k if "_" in k else k[:1].upper() + k[1:], None, nominal, None))
        ps = f.createIfcPropertySet(guid(gid, title), None, title, None, vals)
        if ent.is_a("IfcTypeObject"):
            ent.HasPropertySets = [ps]
        else:
            f.createIfcRelDefinesByProperties(guid(gid, title, "rel"), None, None, None, [ent], ps)

    def props_for(classes, cls, i):
        merged = {}
        for c in classes:
            merged.update({p: v for p, v in values.get(c, {}).items() if p not in SCHEMA_PATHS})
        merged.update(SWRL_BASELINE.get(cls, {}))
        return {p: value(cls, i, p, v) for p, v in merged.items()}

    types = []
    for i in range(2):
        t = f.createIfcTypeObject(guid(name, "type", i), None, f"Type-{i + 1}", "Reference type")
        pset(t, "Pset_COBieType", props_for(["IfcTypeObject"], "IfcTypeObject", i), f"{name}/type{i}")
        types.append(t)

    material = f.createIfcMaterial("Concrete", None, None)
    classification = f.createIfcClassificationReference(None, "REF", "Reference class", None, None, None)
    products, with_material = [], []
    for cls in ELEMENT_CLASSES:
        for i in range(3):
            # This GlobalId is the column used by examples/replay (sensor DEMO-STR-01)
            gid = ("3SiAR0qv8HuO00025COL01" if (name, cls, i) == (MIX3, "IfcColumn", 0) else guid(name, cls, i))
            e = f.create_entity(cls, GlobalId=gid)
            nm = value(cls, i, "Name", f"{cls[3:]}-{i + 1}")
            ds = value(cls, i, "description", f"Reference {cls[3:]} {i + 1}")
            e.Name = None if nm is REMOVE else nm
            e.Description = None if ds is REMOVE else ds
            e.ObjectPlacement = f.createIfcLocalPlacement(None, origin)
            line = f.createIfcPolyline([f.createIfcCartesianPoint((0.0, 0.0, 0.0)), f.createIfcCartesianPoint((0.0, 0.0, 1000.0))])
            e.Representation = f.createIfcProductDefinitionShape(
                None, None, [f.createIfcShapeRepresentation(ctx, "Axis", "Curve3D", [line])])
            common = {"IfcColumn": "Pset_ColumnCommon", "IfcBeam": "Pset_BeamCommon", "IfcSlab": "Pset_SlabCommon"}
            pset(e, common.get(cls, "Pset_SDDE_Properties"), props_for(["IfcElement", cls], cls, i), gid)
            products.append(e)
            if value(cls, i, "materialConstituentSet", True) is not REMOVE:
                with_material.append(e)
    f.createIfcRelDefinesByType(guid(name, "reltype"), None, None, None, products, types[0])
    f.createIfcRelAssociatesMaterial(guid(name, "relmat"), None, None, None, with_material, material)
    f.createIfcRelAssociatesClassification(guid(name, "relcls"), None, None, None, products, classification)

    storey = f.create_entity("IfcBuildingStorey", GlobalId=guid(name, "storey"), Name="Deck level", Elevation=0.0)
    space = f.create_entity("IfcSpace", GlobalId=guid(name, "space"), Name="Clearance envelope")
    pset(space, "Pset_SDDE_Properties", props_for(["IfcSpace"], "IfcSpace", 0), f"{name}/space")
    f.createIfcRelAggregates(guid(name, "agg"), None, None, None, project, [storey])
    f.createIfcRelAggregates(guid(name, "agg2"), None, None, None, storey, [space])

    ids = {(c, i): p.GlobalId for c in ELEMENT_CLASSES for i, p in
           enumerate(x for x in products if x.is_a() == c)}
    ids.update({("IfcTypeObject", i): t.GlobalId for i, t in enumerate(types)})
    for rule, cls, i, prop, v in seeds:
        key.append({"model": name, "rule": rule, "global_id": ids[cls, i], "ifc_class": cls,
                    "property": prop, "equivalent_rules": EQUIVALENT.get(rule, []), "seeded": "removed" if v is REMOVE else v})
    f.write(str(OUT / f"{name}.ifc"))
    return key


def main():
    values = compliant_values()
    answer = [k for name, seeds in SEEDS.items() for k in build(name, seeds, values)]
    (OUT / "seeded_violations.json").write_text(json.dumps(answer, indent=1), encoding="utf-8")
    print(f"{len(SEEDS)} models written, {len(answer)} seeded violations")


if __name__ == "__main__":
    main()
