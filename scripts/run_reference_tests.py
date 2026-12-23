#!/usr/bin/env python3
"""Run the public pipeline on the reference models and score it against the seeds."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from rdflib import Graph                                          # noqa: E402
from src.compliance.shacl_validator import SHACLValidator         # noqa: E402
from src.compliance.swrl_engine import evaluate, parse_rules      # noqa: E402
from src.ifc_parser.ifc_to_rdf import IFCtoRDFConverter           # noqa: E402

MODELS = ROOT / "data" / "reference_models"


def run():
    seeds = json.loads((MODELS / "seeded_violations.json").read_text(encoding="utf-8"))
    validator = SHACLValidator(ROOT / "shacl_library")
    rules = parse_rules(ROOT / "swrl_rules" / "bridge_structural_rules.swrl")
    rows = []
    for ifc in sorted(MODELS.glob("*.ifc")):
        with tempfile.TemporaryDirectory() as tmp:
            ttl = IFCtoRDFConverter(ifc).serialize(Path(tmp) / "m.ttl")
            shacl = {(v.shape_name, v.focus_node.split("#")[-1]) for v in validator.validate(ttl).violations}
            swrl = {(s.rule_id, s.focus_node.split("#")[-1]) for s in evaluate(Graph().parse(str(ttl)), rules)}
        want = {(s["rule"], s["global_id"]) for s in seeds if s["model"] == ifc.stem}
        same = {(e, s["global_id"]) for s in seeds if s["model"] == ifc.stem for e in s["equivalent_rules"]}
        got = (shacl | swrl) - same   # one violation reported by two equivalent rules counts once
        rows.append({"model": ifc.stem, "seeded": len(want), "TP": len(want & got),
                     "TP_SHACL": len(want & shacl), "TP_SWRL": len(want & swrl),
                     "FN": len(want - got), "FP": len(got - want),
                     "missed": sorted(want - got), "spurious": sorted(got - want)})
    total = {k: sum(r[k] for r in rows) for k in ("seeded", "TP", "TP_SHACL", "TP_SWRL", "FN", "FP")}
    return {"models": rows, "total": total, "shapes": len(list((ROOT / "shacl_library").rglob("*.ttl"))),
            "swrl_rules": len(rules)}


if __name__ == "__main__":
    res = run()
    out = ROOT / "results" / "reference_test_report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    for r in res["models"]:
        print({k: v for k, v in r.items() if k not in ("missed", "spurious")})
        if r["missed"] or r["spurious"]:
            print("   missed", r["missed"], "\n   spurious", r["spurious"][:12])
    print("TOTAL", res["total"], "| shapes", res["shapes"], "| SWRL rules", res["swrl_rules"])
