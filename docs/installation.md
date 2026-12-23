# Installation Guide

## Requirements

- Python 3.11+
- Docker 24.0+ (for full deployment with Kafka, GraphDB, Fuseki)
- Java 17+ (only needed if running Apache Jena standalone)
- 16 GB RAM recommended; 64 GB for full 2.1 GB IFC dataset

## Python-only Installation

```bash
git clone https://github.com/Dongwook1982/SDDE-QRF.git
cd SDDE-QRF
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Docker Deployment (recommended)

```bash
# Clone and start all services
git clone https://github.com/Dongwook1982/SDDE-QRF.git
cd SDDE-QRF
docker-compose up -d

# Check service health
docker-compose ps
curl 'http://localhost:3030/$/ping'   # Fuseki
curl http://localhost:7200/         # GraphDB
```

## Verification

```bash
# Run unit tests
pytest tests/ -v

# Quick SHACL validation smoke test
python scripts/run_validation.py \
    --ifc data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes shacl_library/ \
    --output results/smoke_test.jsonld \
    --verbose
```

## Project dataset

The 2.1 GB project IFC model is available from the corresponding author on reasonable request.
