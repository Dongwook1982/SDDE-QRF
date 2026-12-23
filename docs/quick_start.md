# Quick start

```bash
git clone https://github.com/Dongwook1982/SDDE-QRF.git
cd SDDE-QRF
pip install ifcopenshell rdflib==6.3.2 pyshacl==0.23.0 pytest matplotlib

python scripts/run_reference_tests.py                  # expected: TP 47, FN 0, FP 0
python examples/replay/run_replay.py                   # expected: pulse and 21 baseline samples flagged, LOAD_01, alert true / false
python scripts/audit_inconsistencies.py examples/audit/before.csv --after examples/audit/after.csv
                                                       # expected: 7 before, 3 after
```

`docker-compose up -d` starts a development stack (Fuseki, GraphDB, Kafka, Mosquitto) without
encryption or authentication.
