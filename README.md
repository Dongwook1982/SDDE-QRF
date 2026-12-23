# SDDE-QRF: Standardized Digital Data Exchange and Quality Review Framework

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25511378.svg)](https://doi.org/10.5281/zenodo.25511378)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Companion repository of: Dongwook Kim, "Standardized Digital Data Exchange and Quality Review
Framework for Infrastructure Management," manuscript CPENG-8522 submitted to the *Journal of
Computing in Civil Engineering*, ASCE.

| Layer | Function | Public code |
|---|---|---|
| 1. Data standardization | IFC 4.3 to RDF, coordinate correction, inconsistency audit | `src/ifc_parser`, `scripts/apply_crs_offset.py`, `scripts/audit_inconsistencies.py` |
| 2. Semantic rule base | 134 SHACL shapes, 22 SWRL rules, bridge ontology | `shacl_library`, `swrl_rules`, `ontology` |
| 3. Compliance checking | PySHACL and SWRL evaluation | `src/compliance` |
| 4. Digital twin | Anomaly filter, sensor-to-IFC alignment, RDF assertion | `src/digital_twin` |

## Quick start

```bash
git clone https://github.com/Dongwook1982/SDDE-QRF.git
cd SDDE-QRF
pip install -r requirements.txt          # or only: ifcopenshell rdflib==6.3.2 pyshacl==0.23.0 pytest

python scripts/run_reference_tests.py    # 5 reference models, 47 seeded violations
python examples/replay/run_replay.py
python scripts/audit_inconsistencies.py examples/audit/before.csv --after examples/audit/after.csv
python scripts/count_ifc_entities.py data/reference_models/ref_model_01_geometric_violations.ifc
pytest tests -v
```

Validate one IFC file:

```bash
python scripts/run_validation.py --ifc data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes shacl_library/ --output results/report.jsonld
```

## Results reported in the paper

Single-case observations on one post-tensioned concrete girder bridge model (2.1 GB).
The results are descriptive. No inferential test is applied.

| Metric | Conventional | SDDE-QRF | Difference |
|---|---|---|---|
| Data inconsistencies | 405 | 217 | -46.4% |
| End-to-end checking time | 46.1 min | 23.4 min (4.7 ingestion + 0.3 rule loading + 18.4 SHACL) | -49.2% |
| Recall (116-violation consensus) | 62.1% (72/116) | 81.9% (95/116) | +19.8 pp |
| False-negative rate | 37.9% | 18.1% | -19.8 pp |
| Streaming latency | n/a | 225 ms mean (σ = 31 ms) | |

`examples/reproduce_paper/published_values.py` checks the arithmetic of these tables from the
published counts. It does not re-measure them.

## Reference-model test (reproducible from this repository)

| Model | Seeded | Detected | Missed | Spurious |
|---|---|---|---|---|
| 01 geometric | 9 | 9 | 0 | 0 |
| 02 material | 10 | 10 | 0 | 0 |
| 03 load capacity, fire | 10 | 10 | 0 | 0 |
| 04 completeness, COBie | 9 | 9 | 0 | 0 |
| 05 mixed, SWRL | 9 | 9 | 0 | 0 |
| **Total** | **47** | **47** (43 SHACL, 4 SWRL) | **0** | **0** |

The models are synthetic. Their compliant baseline is derived from the shape library, so this is a
regression test of the pipeline and the rules, not an estimate of accuracy on real models.

## What is not in this repository

- The project IFC model, the 116-violation ground truth, the individual engineer records and the
  field sensor data. The IFC model and the ground truth are available from the author on reasonable request.
- The Flink job and the secured broker configuration used for the 72-hour latency benchmark.
  `docker-compose.yml` is a development stack without encryption.
- Item-level ratings behind the expert-panel scores (`docs/scoring_rubric.md`).

SWRL rules S07-S22 were written out in executable form in v1.1.0 and are **pending expert
verification**.

## Structure

```
shacl_library/   134 shapes in six folders
swrl_rules/      22 rules, one text file
ontology/        bridge ontology
src/             converter, validators, streaming consumer
scripts/         validation, reference models and tests, audit, coordinate correction, entity count
examples/        audit (synthetic), replay (synthetic signal, execution log), reproduce_paper (figures, arithmetic)
data/            reference models with answer key, synthetic sensor sample, sensor lookup
docs/            architecture, installation, quick start, paper mapping, scoring procedure
tests/           pytest suite
```

## Citation

See [CITATION.cff](CITATION.cff). License: [MIT](LICENSE).

Contact: Dongwook Kim, ORCID [0000-0002-0721-5114](https://orcid.org/0000-0002-0721-5114),
Civil Smart Engineering Team, DL E&C Co., Ltd., Seoul 07800, Republic of Korea, clearup7@nate.com
