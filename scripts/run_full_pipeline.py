#!/usr/bin/env python3
"""
Run the complete four-layer SDDE-QRF pipeline.

Layers:
  1. Data Standardization (IFC → RDF)
  2. Semantic Rule Encoding (SHACL + SWRL)
  3. Compliance Checking (PySHACL)
  4. Digital Twin Integration (Kafka streaming)

Example:
    python scripts/run_full_pipeline.py --config config/pipeline_config.yaml
"""
import argparse
import logging
import sys
import yaml
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def main() -> int:
    parser = argparse.ArgumentParser(description="SDDE-QRF Full Pipeline")
    parser.add_argument("--config", default="config/pipeline_config.yaml")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate config without running pipeline")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logger = logging.getLogger("pipeline")

    # Load config
    config_path = Path(args.config)
    if not config_path.exists():
        logger.error(f"Config file not found: {config_path}")
        logger.info("Creating default config at config/pipeline_config.yaml ...")
        _write_default_config(config_path)

    with open(config_path) as f:
        config = yaml.safe_load(f)

    if args.dry_run:
        logger.info("Dry run: config loaded successfully.")
        import json
        print(json.dumps(config, indent=2))
        return 0

    logger.info("=" * 60)
    logger.info("SDDE-QRF Full Pipeline starting")
    logger.info("=" * 60)

    # Layer 1: Data Standardization
    logger.info("\n[Layer 1] Data Standardization (IFC → RDF)")
    from src.ifc_parser.ifc_to_rdf import IFCtoRDFConverter
    ifc_config = config.get("data_standardization", {})
    ifc_path = ifc_config.get("ifc_path", "data/bridge_model.ifc")
    ont_path  = ifc_config.get("ontology_path", "ontology/bridge_ontology.ttl")
    rdf_out   = ifc_config.get("rdf_output", "results/bridge_model.ttl")

    converter = IFCtoRDFConverter(ifc_path, ont_path)
    converter.serialize(rdf_out)

    # Layer 2 + 3: SHACL Validation
    logger.info("\n[Layer 2+3] Semantic Rule Encoding + Compliance Checking")
    from src.compliance.shacl_validator import SHACLValidator
    val_config = config.get("compliance_checking", {})
    shapes_dir = val_config.get("shapes_dir", "shacl_library/")
    report_out = val_config.get("report_output", "results/validation_report.jsonld")

    validator = SHACLValidator(shapes_dir, ont_path)
    report = validator.validate(rdf_out)
    report.to_json(report_out)
    print(report.summary())

    # Layer 4: Digital Twin streaming (non-blocking)
    logger.info("\n[Layer 4] Digital Twin Integration (Kafka streaming)")
    dt_config = config.get("digital_twin", {})
    if dt_config.get("enabled", False):
        from src.digital_twin.streaming_pipeline import SensorStreamConsumer
        consumer = SensorStreamConsumer(
            kafka_bootstrap=dt_config.get("kafka_bootstrap", "localhost:9092"),
            guid_lookup_path=dt_config.get("guid_lookup", None),
        )
        consumer.start()
        logger.info("Streaming pipeline started (background thread). "
                    "Press Ctrl+C to stop.")
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            consumer.stop()

    logger.info("\n✅ Pipeline complete.")
    return 0 if report.conforms else 1


def _write_default_config(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    default = {
        "data_standardization": {
            "ifc_path": "data/bridge_model.ifc",
            "ontology_path": "ontology/bridge_ontology.ttl",
            "rdf_output": "results/bridge_model.ttl",
            "include_geometry": False,
        },
        "compliance_checking": {
            "shapes_dir": "shacl_library/",
            "report_output": "results/validation_report.jsonld",
            "inference": "rdfs",
        },
        "digital_twin": {
            "enabled": False,
            "kafka_bootstrap": "localhost:9092",
            "graphdb_url": "http://localhost:7200",
            "guid_lookup": "data/sensor_guid_lookup.json",
            "window_ms": 500,
        },
    }
    import yaml
    with open(path, "w") as f:
        yaml.dump(default, f, default_flow_style=False, sort_keys=False)


if __name__ == "__main__":
    sys.exit(main())
