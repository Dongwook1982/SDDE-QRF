# Changelog

All notable changes to SDDE-QRF are documented here.  
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)  
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

---

## [1.0.0] — 2026-06-01

### Initial Release

Associated with:
> Kim, D. (2026). "Standardized Digital Data Exchange and Quality Review
> Framework for Infrastructure Management." *J. Comput. Civ. Eng.*, ASCE.
> Manuscript CPENG-8522. DOI: https://doi.org/10.5281/zenodo.XXXXXXX

### Added — SHACL Rule Library (134 shapes)

| Category | Shapes | Standards |
|---|---|---|
| `shacl_library/geometric/` | 27 | KDS 24 14 21 §4 |
| `shacl_library/material/` | 31 | KDS 24 14 21 §5.4; AASHTO LRFD §5.4 |
| `shacl_library/fire_resistance/` | 18 | KDS 24 10 11 §7 |
| `shacl_library/load_capacity/` | 28 | KDS 24 14 21 §5.3; AASHTO LRFD §5.6 |
| `shacl_library/ifc_completeness/` | 19 | buildingSMART IDM |
| `shacl_library/cobie_handover/` | 11 | COBie 2.4 |

Expert verification: 5 domain experts, Cohen's κ = 0.84.  
Reference model testing: 0 false negatives on 47 known violations (FP rate = 8.2%).

### Added — SWRL Rules (22 rules)

- `swrl_rules/bridge_structural_rules.swrl`  
- Rules S01–S22 covering compressive strength, reinforcement limits,
  prestress, slenderness, shear, fatigue, and seismic provisions.

### Added — Python Pipeline Source Code

- `src/ifc_parser/ifc_to_rdf.py` — IfcOpenShell 0.7.0 IFC→RDF serializer
- `src/compliance/shacl_validator.py` — PySHACL 0.23 validation wrapper
- `src/digital_twin/streaming_pipeline.py` — MQTT–Kafka–Flink consumer
- `src/standardization/` — Multi-domain data harmonization
- `src/utils/rdf_utils.py` — RDF graph utilities

### Added — Bridge Domain Ontology

- `ontology/bridge_ontology.ttl` — ifcOWL 4.3 + KDS/AASHTO LRFD extensions

### Added — Reference IFC Models (5 models, 47 known violations)

- `data/reference_models/ref_model_01_geometric_violations.ifc` — 9 violations
- `data/reference_models/ref_model_02_material_violations.ifc` — 10 violations
- `data/reference_models/ref_model_03_mixed_violations.ifc` — 10 violations
- `data/reference_models/ref_model_04_mixed_violations.ifc` — 9 violations
- `data/reference_models/ref_model_05_mixed_violations.ifc` — 9 violations

### Added — Paper Reproduction Examples

- `examples/example01/` — Reproduce Table 5 & Fig. 7 (data inconsistency results)
- `examples/reproduce_paper/` — Full paper Figure 7, 8, 9, 10, 11 reproduction

### Added — Infrastructure

- `Dockerfile` + `docker-compose.yml` — Full-stack deployment
  (Fuseki 4.9, GraphDB 10, Kafka 3.6, Flink 1.18, Mosquitto 2.0)
- `requirements.txt` — Python 3.11 dependencies
- `environment.yml` — Conda environment definition
- `docs/installation.md` — Step-by-step installation guide
- `docs/quick_start.md` — 5-minute quick start
- `docs/architecture.md` — System architecture description
- `docs/paper_mapping.md` — Mapping from paper Figures/Tables to repository files
- `metadata.json` — Zenodo-compatible dataset metadata

### Validated Performance (Paper §Results)

| Metric | Conventional | Proposed | Test |
|---|---|---|---|
| Data inconsistencies | 405 | 217 (−46.2%) | *t*(9)=61.4, *p*<0.001 |
| Compliance time (min) | 46.1 | 18.4 (−60.1%) | *t*(9)=18.3, *p*<0.001 |
| False-negative rate | 37.9% | 18.1% (−19.8 pp) | *t*(2)=7.8, *p*=0.016 |
| DT latency (ms) | — | 225 (σ=31) | 26.7M events, 72 hr |

---

## [Unreleased]

- Extend SHACL library to tunnel and railway infrastructure types
- LLM-based automatic SHACL generation from regulatory text
- Physics-informed neural network deterioration model
