# Quick Start (5 minutes)

## 1. Install

```bash
git clone https://github.com/dlenc-bridge/SDDE-QRF.git
cd SDDE-QRF
pip install -r requirements.txt
```

## 2. Validate a reference IFC model (no Zenodo dataset needed)

```bash
python scripts/run_validation.py \
    --ifc data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes shacl_library/ \
    --output results/quick_report.jsonld \
    --verbose
```

Expected: **9+ violations** detected (geometric constraints below KDS 24 14 21 §4).

## 3. Reproduce Fig. 7 & Table 5 from the paper

```bash
cd examples/example01
bash run.sh
# → expected_output/Fig7_barchart.png
# → expected_output/Table5_inconsistencies.csv
```

## 4. Run all paper figures

```bash
cd examples/reproduce_paper
bash run_all.sh
# → expected_output/Fig7 through Fig11 + Tables 5–7
```

## 5. Docker (full stack: Kafka + GraphDB + Flink)

```bash
docker-compose up -d
# Access: GraphDB http://localhost:7200
#         Fuseki  http://localhost:3030
#         API     http://localhost:8000/docs
```

## Full dataset (2.1 GB IFC + 116-violation ground truth)

```bash
# Install zenodo-get
pip install zenodo-get
# Download from Zenodo
zenodo_get 10.5281/zenodo.XXXXXXX
```
