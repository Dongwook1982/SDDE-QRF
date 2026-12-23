"""
SHACL Compliance Validation Pipeline
SDDE-QRF — Layer 3: Compliance Checking and Quality Validation

Executes 134 SHACL shapes against an RDF-serialized IFC model using PySHACL 0.23.
The PySHACL engine is fully deterministic for a fixed input RDF graph (σ = 0 violations
across repeated runs).

Usage:
    from src.compliance.shacl_validator import SHACLValidator
    validator = SHACLValidator("shacl_library/")
    report = validator.validate("model.ttl")
    report.to_json("results/validation_report.jsonld")
"""

from __future__ import annotations
import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyshacl
from rdflib import Graph, Namespace
from rdflib.namespace import RDF

logger = logging.getLogger(__name__)
SH = Namespace("http://www.w3.org/ns/shacl#")


@dataclass
class ViolationRecord:
    """Single SHACL constraint violation."""
    shape_name: str
    focus_node: str
    result_path: str
    message: str
    severity: str
    source_constraint: str
    value: Any = None


@dataclass
class ValidationReport:
    """Complete SHACL validation report."""
    conforms: bool
    shape_count: int
    entity_count: int
    violation_count: int
    false_positive_risk: int
    execution_time_s: float
    violations: list[ViolationRecord] = field(default_factory=list)

    def to_json(self, output_path: str | Path) -> None:
        """Serialize report to JSON-LD format."""
        report_dict = {
            "@context": {
                "sh": "http://www.w3.org/ns/shacl#",
                "ex": "https://dlenc.co.kr/bridge/ontology#",
            },
            "@type": "sh:ValidationReport",
            "sh:conforms": self.conforms,
            "sdde:shapeCount": self.shape_count,
            "sdde:entityCount": self.entity_count,
            "sdde:violationCount": self.violation_count,
            "sdde:executionTimeSeconds": round(self.execution_time_s, 3),
            "sh:result": [
                {
                    "@type": "sh:ValidationResult",
                    "sh:sourceShape": v.shape_name,
                    "sh:focusNode": v.focus_node,
                    "sh:resultPath": v.result_path,
                    "sh:resultMessage": v.message,
                    "sh:resultSeverity": v.severity,
                }
                for v in self.violations
            ],
        }
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
        logger.info(f"Validation report saved to {out}")

    def summary(self) -> str:
        cat = {}
        for v in self.violations:
            prefix = v.shape_name.split("_")[0] if "_" in v.shape_name else "OTHER"
            cat[prefix] = cat.get(prefix, 0) + 1
        lines = [
            f"─── SDDE-QRF Validation Report ───────────────────────────",
            f"  Conforms:          {'YES ✅' if self.conforms else 'NO ❌'}",
            f"  Shapes executed:   {self.shape_count}",
            f"  Triples checked:   {self.entity_count:,}",
            f"  Violations found:  {self.violation_count}",
            f"  Execution time:    {self.execution_time_s:.1f} s",
            f"  By category:       {cat}",
            f"──────────────────────────────────────────────────────────",
        ]
        return "\n".join(lines)


class SHACLValidator:
    """
    Execute SHACL validation using PySHACL 0.23.

    Args:
        shapes_dir: Directory containing .ttl shape files (searched recursively).
        ontology_path: Optional bridge domain ontology for inference support.
    """

    def __init__(
        self,
        shapes_dir: str | Path,
        ontology_path: str | Path | None = None,
    ) -> None:
        self.shapes_dir = Path(shapes_dir)
        self.ontology_path = Path(ontology_path) if ontology_path else None
        self._shapes_graph: Graph | None = None

    def _load_shapes(self) -> Graph:
        """Load and merge all .ttl shape files from shapes_dir."""
        if self._shapes_graph is not None:
            return self._shapes_graph

        sg = Graph()
        self._rule_ids: dict[str, str] = {}   # shape IRI -> rule id (LOAD_01, ...)
        shape_files = list(self.shapes_dir.rglob("*.ttl"))
        if not shape_files:
            raise FileNotFoundError(
                f"No .ttl shape files found in {self.shapes_dir}"
            )
        for ttl in sorted(shape_files):
            g = Graph().parse(str(ttl), format="turtle")  # a broken shape must fail loudly
            rule_id = "_".join(ttl.stem.split("_")[:2])
            for node in g.subjects(RDF.type, SH.NodeShape):
                self._rule_ids[str(node)] = rule_id
            sg += g
        logger.info(f"Loaded {len(shape_files)} shape files → {len(sg)} triples")
        self._shapes_graph = sg
        return sg

    def validate(
        self,
        data_graph_path: str | Path,
        inference: str = "none",
    ) -> ValidationReport:
        """
        Validate a data graph against the SHACL shape library.

        Args:
            data_graph_path: Path to the RDF data graph (.ttl).
            inference: Inference profile for PySHACL ('rdfs', 'owlrl', or 'none').

        Returns:
            ValidationReport instance.
        """
        shapes_graph = self._load_shapes()
        data_graph = Graph()
        data_graph.parse(str(data_graph_path), format="turtle")
        entity_count = len(data_graph)

        # Load ontology for inference if provided
        ont_graph = None
        if self.ontology_path and self.ontology_path.exists():
            ont_graph = Graph()
            ont_graph.parse(str(self.ontology_path), format="turtle")

        logger.info(
            f"Running PySHACL: {entity_count:,} data triples, "
            f"{len(shapes_graph)} shape triples, inference={inference}"
        )

        start = time.perf_counter()
        conforms, results_graph, results_text = pyshacl.validate(
            data_graph,
            shacl_graph=shapes_graph,
            ont_graph=ont_graph,
            inference=inference,
            abort_on_first=False,
            meta_shacl=False,
            debug=False,
        )
        elapsed = time.perf_counter() - start

        violations = self._parse_results(results_graph, shapes_graph)

        report = ValidationReport(
            conforms=conforms,
            shape_count=len(list(self.shapes_dir.rglob("*.ttl"))),
            entity_count=entity_count,
            violation_count=len(violations),
            false_positive_risk=0,
            execution_time_s=elapsed,
            violations=violations,
        )
        logger.info(report.summary())
        return report

    def _parse_results(self, results: Graph, shapes: Graph) -> list[ViolationRecord]:
        """Turn the PySHACL results graph into ViolationRecord objects.

        (v1.0.0 shipped a stub here that always returned an empty list.)
        sh:sourceShape is the property shape, usually a blank node, so the rule
        id is resolved from the unique (focus class, path, message) of its owner.
        """
        owner = {}
        for node in shapes.subjects(RDF.type, SH.NodeShape):
            for prop in shapes.objects(node, SH.property):
                key = (str(shapes.value(prop, SH.path)), str(shapes.value(prop, SH.message)))
                owner[key] = self._rule_ids[str(node)]
        records = []
        for r in results.subjects(RDF.type, SH.ValidationResult):
            path = str(results.value(r, SH.resultPath))
            message = str(results.value(r, SH.resultMessage))
            value = results.value(r, SH.value)
            records.append(ViolationRecord(
                shape_name=owner.get((path, message), "UNKNOWN"),
                focus_node=str(results.value(r, SH.focusNode)),
                result_path=path,
                message=message,
                severity=str(results.value(r, SH.resultSeverity)),
                source_constraint=str(results.value(r, SH.sourceConstraintComponent)),
                value=None if value is None else str(value),
            ))
        records.sort(key=lambda v: (v.shape_name, v.focus_node, v.source_constraint))
        return records
