#!/usr/bin/env python3
"""
Replay test of the paper ("End-to-End Integration: Replay Test with Synthetic Input").

Input: replay_input.csv, a SYNTHETIC strain signal (6,000 simulated baseline
samples at 100 ms and one injected pulse). It is not field data. Every sample passes the
public per-event filter. A flagged event goes through sensor-to-IFC lookup, RDF
assertion, SHACL validation, and the alert rule for each condition-index case.
The injected pulse is traced; flags on baseline samples are counted as false.

Usage: python examples/replay/run_replay.py            # print the result
       python examples/replay/run_replay.py --write    # also write run_log.json

Durations in the log describe this single software run. They are not streaming
latencies and must not be compared with the 72-hour test of the paper.
"""
import csv
import hashlib
import json
import platform
import sys
import tempfile
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from rdflib import Graph                                                              # noqa: E402
from src.compliance.shacl_validator import SHACLValidator                             # noqa: E402
from src.digital_twin.streaming_pipeline import OutlierFilter, SemanticAlignmentLayer, SensorEvent  # noqa: E402
from src.ifc_parser.ifc_to_rdf import EX, IFCtoRDFConverter                           # noqa: E402


def run():
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    source = HERE / "replay_input.csv"
    with source.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    lookup = json.loads((ROOT / "data/sensor_guid_lookup.json").read_text(encoding="utf-8"))["sensors"]
    log = {"started_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "steps": []}
    clock = time.perf_counter()

    def step(name, **data):
        nonlocal clock
        now = time.perf_counter()
        log["steps"].append({"step": name, "duration_ms": round((now - clock) * 1000, 1), **data})
        clock = time.perf_counter()

    filt, flagged = OutlierFilter(), []
    for r in rows:
        e = SensorEvent(r["sensor_id"], "", "strain", float(r["strain_microstrain"]), r["unit"],
                        int(r["t_relative_ms"]), "replay")
        if filt.is_anomaly(e):
            mean, sd = filt.baseline(e.sensor_id)
            flagged.append((e, r["fixture_role"], mean, sd))
        filt.update_baseline(e)
    false_flags = [e.timestamp_ms for e, role, _, _ in flagged if role == "Baseline"]
    evaluated = len(rows) - 1 - filt.MIN_SAMPLES   # the first MIN_SAMPLES only initialize the filter
    step("per-event filter", samples=len(rows), flagged=len(flagged), baseline_evaluated=evaluated,
         baseline_flagged=len(false_flags), baseline_flag_rate_pct=round(100 * len(false_flags) / evaluated, 2),
         baseline_flag_times_ms=false_flags)
    event, role, mean, sd = next(f for f in flagged if f[1] != "Baseline")
    log["event"] = {"t_relative_ms": event.timestamp_ms, "fixture_role": role, "strain_microstrain": event.value,
                    "baseline_mean": round(mean, 4), "baseline_sample_sd": round(sd, 4),
                    "deviation": round(event.value - mean, 4), "limit_3sd": round(3 * sd, 4),
                    "z": round(abs(event.value - mean) / sd, 3), "increase_pct": round(100 * (event.value / mean - 1), 2)}

    aligner = SemanticAlignmentLayer(lookup)
    guid = aligner.align(event)
    step("sensor-to-IFC lookup", sensor_id=event.sensor_id, ifc_guid=guid)

    with tempfile.TemporaryDirectory() as tmp:
        ttl = IFCtoRDFConverter(ROOT / cfg["ifc_model"]).serialize(Path(tmp) / "model.ttl")
        graph = Graph().parse(str(ttl))
        step("IFC model to RDF", triples=len(graph))
        graph.parse(data=aligner.annotate_rdf(event, guid), format="turtle")
        graph.serialize(str(ttl), format="turtle")
        asserted = [str(o) for s, o in graph.subject_objects(EX.strainMicrostrain) if str(s).endswith(guid)]
        step("RDF assertion", property="ex:strainMicrostrain", value=asserted, triples=len(graph))
        found = [v for v in SHACLValidator(ROOT / "shacl_library").validate(ttl).violations if v.focus_node.endswith(guid)]
    step("SHACL validation (full reference model, results for the affected column)",
         violations=[{"shape": v.shape_name, "value": v.value, "message": v.message} for v in found])

    before, limit = cfg["condition_index_before"], cfg["alert_threshold"]
    cases = [{"before": before, "after": a, "threshold": limit, "alert": before >= limit > a}
             for a in cfg["condition_index_after_cases"]]
    step("alert rule", cases=cases)
    log["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    log["input"] = {"file": source.name, "data_origin": sorted({r["data_origin"] for r in rows}),
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
    log["environment"] = {"python": platform.python_version(), "system": platform.system(),
                          **{p: version(p) for p in ("rdflib", "pyshacl", "ifcopenshell")}}
    return log


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=1, ensure_ascii=False))
    if "--write" in sys.argv:
        (HERE / "run_log.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
