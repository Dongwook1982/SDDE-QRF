#!/usr/bin/env python3
"""
Run SHACL compliance validation for a single IFC file.

Example:
    python scripts/run_validation.py \
        --ifc data/reference_models/ref_model_01.ifc \
        --shapes shacl_library/ \
        --output results/validation_report.jsonld \
        --verbose
"""
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.ifc_parser.ifc_to_rdf import IFCtoRDFConverter
from src.compliance.shacl_validator import SHACLValidator


def main() -> int:
    parser = argparse.ArgumentParser(description="SDDE-QRF SHACL Validation Runner")
    parser.add_argument("--ifc",     required=True, help="Path to IFC 4.3 file")
    parser.add_argument("--shapes",  default="shacl_library/", help="SHACL shapes directory")
    parser.add_argument("--ontology",default="ontology/bridge_ontology.ttl")
    parser.add_argument("--output",  default="results/validation_report.jsonld")
    parser.add_argument("--inference", default="rdfs", choices=["none","rdfs","owlrl"])
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Step 1: IFC → RDF
    print("\n📦 Step 1: Converting IFC to RDF...")
    converter = IFCtoRDFConverter(args.ifc, args.ontology)
    rdf_path = Path(args.ifc).with_suffix(".ttl")
    converter.serialize(rdf_path)
    print(f"   RDF graph saved: {rdf_path}")

    # Step 2: SHACL validation
    print("\n✅ Step 2: Running SHACL validation...")
    validator = SHACLValidator(args.shapes, args.ontology)
    report = validator.validate(rdf_path, inference=args.inference)

    # Step 3: Save report
    report.to_json(args.output)
    print(report.summary())
    print(f"\n📄 Report: {args.output}")

    return 0 if report.conforms else 1


if __name__ == "__main__":
    sys.exit(main())
