# Changelog

All notable changes to SDDE-QRF are documented here.  
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)  
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

---

## [1.1.0] - 2026-12-22

DOI: https://doi.org/10.5281/zenodo.25511378 (v1.0.0: https://doi.org/10.5281/zenodo.21667526)

Corrective release prepared with the second revision of manuscript CPENG-8522. The generative AI tool
Claude (Anthropic) was used to write and test code in this release.

### Fixed

- `ifc_to_rdf.py`: property names were lower-cased (`loadcapacity`), so no SHACL path matched.
  They now follow the ontology (`loadCapacity`). Added seven IFC classes that shapes target but
  the converter skipped, and the IFC attributes and relations used by the completeness shapes.
- `shacl_validator.py`: the results parser was a stub that returned an empty list. Violations are
  now reported with their rule id. Default inference is `none`.
- `streaming_pipeline.py`: the strain filter now uses the mean and standard deviation of a rolling
  10-minute baseline. Units are checked.
- Strain unit in the sample sensor file: `MPa` changed to `microstrain`. The file is synthetic and
  the unit label was wrong.
- DOI placeholders, repository URL and affiliation postcode.

### Added

- `scripts/audit_inconsistencies.py`, `scripts/apply_crs_offset.py`, `data/sensor_guid_lookup.json`
  and `docs/scoring_rubric.md`. These were referred to earlier but were not in v1.0.0.
- Five regenerated reference models with 47 seeded violations, an answer key and a scoring script.
  In v1.0.0, models 01-02 held only some of the listed violations and models 03-05 held none.
- `swrl_engine.py`, and executable text for SWRL rules S07-S22 (titles only in v1.0.0). These 16
  rules are pending expert verification.
- `scripts/count_ifc_entities.py`: streaming count of IFC instances by class, with physical members
  listed separately, and its tests.
- `examples/replay` (synthetic signal, script, execution log) and `examples/reproduce_paper/make_figures.py`.

### Removed

- All t-statistics, p-values, effect sizes, standard deviations and confidence intervals attached to
  deterministic results. Results are descriptive.
- Scripts that printed published values under the label "reproduce".
- IFC entity counts, and the scalability comparison based on them. Model size is described by file size
  and number of RDF triples.

### Corrected values

- Inconsistency reduction 46.2% to 46.4% (188/405). Reference-model FP rate 8.2% to 9.0% (12/134).

---

## [1.0.0] — 2026-06-01

### Initial Release

Associated with:
> Kim, D. (2026). "Standardized Digital Data Exchange and Quality Review
> Framework for Infrastructure Management." *J. Comput. Civ. Eng.*, ASCE.
> Manuscript CPENG-8522. DOI: https://doi.org/10.5281/zenodo.21667526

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
Reference model testing reported for this release: see the corrections in 1.1.0.

### Added — SWRL Rules (22 rules)

- `swrl_rules/bridge_structural_rules.swrl`  
- Rules S01–S22 covering compressive strength, reinforcement limits,
  prestress, slenderness, shear, fatigue, and seismic provisions.

### Added — Python Pipeline Source Code

- `src/ifc_parser/ifc_to_rdf.py` — IfcOpenShell 0.7.0 IFC→RDF serializer
- `src/compliance/shacl_validator.py` — PySHACL 0.23 validation wrapper
- `src/digital_twin/streaming_pipeline.py` — MQTT–Kafka–Flink consumer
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

### Performance table

The table published with this release contained inferential statistics that are no longer used. See
1.1.0.

---

## [Unreleased]

- Extend SHACL library to tunnel and railway infrastructure types
- Expert verification of SWRL rules S07-S22
- LLM-based automatic SHACL generation from regulatory text
- Physics-informed neural network deterioration model
