# SDDE-QRF: Standardized Digital Data Exchange and Quality Review Framework

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![IFC 4.3](https://img.shields.io/badge/IFC-4.3-orange.svg)](https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/)
[![SHACL](https://img.shields.io/badge/SHACL-134%20shapes-green.svg)](shacl_library/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](docker-compose.yml)

> **Paper:** Dongwook Kim (2026). "Standardized Digital Data Exchange and Quality Review Framework for Infrastructure Management." *Journal of Computing in Civil Engineering*, ASCE. Manuscript CPENG-8522.
>
> **Dataset DOI:** https://doi.org/10.5281/zenodo.XXXXXXX  
> **Code DOI:**    https://doi.org/10.5281/zenodo.XXXXXXX  
> **GitHub:**      https://github.com/dlenc-bridge/SDDE-QRF  
> **Release:**     [v1.0.0](https://github.com/dlenc-bridge/SDDE-QRF/releases/tag/v1.0.0) — corresponds to Kim (2026), JCCE, version archived on Zenodo

---

## Overview

SDDE-QRF is a four-layer open-source framework for standardized digital data exchange and automated quality review in civil infrastructure management:

| Layer | Function | Key tools |
|---|---|---|
| **1 — Data Standardization** | IFC 4.3, ifcOWL, GeoSPARQL alignment | IfcOpenShell 0.7, RDFLib 6.3, geopandas |
| **2 — Semantic Rule Base** | 134 SHACL shapes + 22 SWRL rules | Protégé 5.6, Apache Jena 4.9 |
| **3 — Compliance Checking** | PySHACL validation pipeline | PySHACL 0.23, GraphDB 10 |
| **4 — Digital Twin** | Real-time MQTT–Kafka–Flink streaming | Kafka 3.6, Flink 1.18, FastAPI |

**Validated performance** (245,321-entity bridge IFC dataset, 2.1 GB):

| Metric | Conventional | SDDE-QRF | Statistical test |
|---|---|---|---|
| Data inconsistencies | 405 | 217 (**−46.2%**) | *t*(9)=61.4, *p*<0.001 |
| Compliance time (min) | 46.1 | 18.4 (**−60.1%**) | *t*(9)=18.3, *p*<0.001 |
| False-negative rate | 37.9% | 18.1% (**−19.8 pp**) | *t*(2)=7.8, *p*=0.016 |
| DT latency (ms) | — | **225** (σ=31) | 26.7M events, 72 hr |

---

## Quick Start (5 minutes)

```bash
git clone https://github.com/dlenc-bridge/SDDE-QRF.git
cd SDDE-QRF
pip install -r requirements.txt

# Validate a reference IFC model (no Zenodo download needed)
python scripts/run_validation.py \
    --ifc data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes shacl_library/ \
    --output results/report.jsonld --verbose
```

See [docs/quick_start.md](docs/quick_start.md) for the full guide.

---

## Reproduce Paper Results

```bash
# Reproduce Fig. 7 & Table 5 (data inconsistency results)
cd examples/example01 && bash run.sh

# Reproduce all Figures 7–11 and Tables 5–7
cd examples/reproduce_paper && bash run_all.sh
```

See [docs/paper_mapping.md](docs/paper_mapping.md) for a complete Figure/Table → file mapping.

---

## Repository Structure

```
SDDE-QRF/
├── README.md               ← This file
├── CHANGELOG.md            ← Version history
├── CITATION.cff            ← Machine-readable citation (paper + dataset)
├── LICENSE                 ← MIT
├── requirements.txt        ← Python 3.11 dependencies
├── environment.yml         ← Conda environment
├── software_version.txt    ← Exact versions used in paper
├── metadata.json           ← Zenodo-compatible dataset metadata
├── Dockerfile              ← Container build
├── docker-compose.yml      ← Full-stack deployment
│
├── shacl_library/          ← 134 SHACL shapes (.ttl), 6 categories
│   ├── geometric/          ← 27 shapes (KDS 24 14 21 §4)
│   ├── material/           ← 31 shapes (KDS 24 14 21 §5.4; AASHTO §5.4)
│   ├── fire_resistance/    ← 18 shapes (KDS 24 10 11 §7)
│   ├── load_capacity/      ← 28 shapes (KDS §5.3; AASHTO §5.6)
│   ├── ifc_completeness/   ← 19 shapes (buildingSMART IDM)
│   └── cobie_handover/     ← 11 shapes (COBie 2.4)
│
├── swrl_rules/             ← 22 SWRL rules (Apache Jena)
│   └── bridge_structural_rules.swrl
│
├── src/                    ← Python 3.11 source code
│   ├── ifc_parser/         ← IFC → RDF (IfcOpenShell)
│   ├── standardization/    ← Multi-domain harmonization
│   ├── compliance/         ← SHACL validation (PySHACL)
│   ├── digital_twin/       ← MQTT–Kafka–Flink pipeline
│   └── utils/              ← RDF utilities
│
├── scripts/                ← Ready-to-run scripts
│   ├── run_validation.py   ← Validate any IFC file
│   └── run_full_pipeline.py← Full four-layer pipeline
│
├── examples/               ← Paper reproduction
│   ├── example01/          ← Reproduce Table 5 & Fig. 7
│   └── reproduce_paper/    ← Reproduce all Figs. 7–11 & Tables 5–7
│
├── data/
│   ├── reference_models/   ← 5 IFC models (47 known violations)
│   └── sample_sensor_data/ ← 1,000-row SHM CSV
│
├── ontology/               ← Bridge domain ontology (ifcOWL 4.3 + KDS)
├── docs/                   ← Documentation
│   ├── installation.md
│   ├── quick_start.md
│   ├── architecture.md
│   └── paper_mapping.md    ← Fig/Table → file mapping
├── tests/                  ← pytest unit tests
└── config/                 ← Pipeline configuration
```

---

## SHACL Rule Library

Expert verification: **Cohen's κ = 0.84** (5 domain experts: 3 PE-certified bridge engineers + 2 buildingSMART specialists, 3-stage review).  
Reference model testing: **0 false negatives** on 47 known violations (FP rate = 8.2%).

| Category | Shapes | Standards |
|---|---|---|
| Geometric properties | 27 | KDS 24 14 21 §4 |
| Material specifications | 31 | KDS 24 14 21 §5.4; AASHTO LRFD §5.4 |
| Fire resistance | 18 | KDS 24 10 11 §7 |
| Structural load capacity | 28 | KDS 24 14 21 §5.3; AASHTO LRFD §5.6 |
| IFC attribute completeness | 19 | buildingSMART IDM |
| COBie handover | 11 | COBie 2.4 |

---

## Dataset (Zenodo)

The primary 2.1 GB IFC validation dataset is archived on Zenodo:

```bash
pip install zenodo-get
zenodo_get 10.5281/zenodo.XXXXXXX
```

Contents: `bridge_model_anonymized.ifc` (2.1 GB) · `bridge_model_anonymized.ttl` (1.3 GB) · `ground_truth_violations.json` (116 violations, 4-reviewer consensus) · `sensor_guid_lookup.json` · `validation_results_10runs.zip`

---

## Citation

If you use SDDE-QRF, please cite:

```bibtex
@article{kim2026sdde,
  title   = {Standardized Digital Data Exchange and Quality Review Framework
             for Infrastructure Management},
  author  = {Kim, Dongwook},
  journal = {Journal of Computing in Civil Engineering},
  year    = {2026},
  publisher = {American Society of Civil Engineers},
  doi     = {10.1061/JCCEE5.CPENG-XXXX},
  note    = {Dataset/code: https://doi.org/10.5281/zenodo.XXXXXXX}
}
```

---

## License

MIT License — see [LICENSE](LICENSE).

## Contact

Dongwook Kim · ORCID [0000-0002-0721-5114](https://orcid.org/0000-0002-0721-5114)  
Civil Smart Engineering Team, DL E&C Co., Ltd., Seoul, Korea  
clearup7@nate.com
