# SHACL Shape Library

## Overview

This library contains **134 SHACL shapes** encoding infrastructure compliance constraints
from Korean Design Standards (KDS), AASHTO LRFD, and Eurocode 2.

Expert verification: **Cohen's κ = 0.84** (5 domain experts, 3-stage review process)  
Development test reported in the paper: 47 of 47 known violations detected; 12 of 134 shapes (9.0%) flagged spuriously
Release v1.1.0 test (`scripts/run_reference_tests.py`): 47 of 47 seeded violations detected, 0 spurious

## Category Distribution

| Category | Shapes | Threshold / existence | Primary Standards |
|---|---|---|---|
| `geometric/` | 27 | 27 / 0 | KDS 24 14 21 §4 |
| `material/` | 31 | 28 / 3 | KDS 24 14 21 §5.4; AASHTO LRFD §5.4 |
| `fire_resistance/` | 18 | 16 / 2 | KDS 24 10 11 §7 |
| `load_capacity/` | 28 | 27 / 1 | KDS 24 14 21 §5.3; AASHTO LRFD §5.6 |
| `ifc_completeness/` | 19 | 0 / 19 | buildingSMART IDM; IFC 4.3 schema |
| `cobie_handover/` | 11 | 0 / 11 | COBie 2.4 |
| **Total** | **134** | **98 / 36** | |

The current library contains no cross-object or cross-document shapes. The COBie shapes test that an
attribute exists; they do not resolve COBie sheet keys against IFC GlobalIds.

## Usage

```bash
# Validate a single IFC file (after conversion to RDF)
pyshacl -s shacl_library/ -d model.ttl -f turtle -o report.json --json-ld

# Using the Python wrapper
from src.compliance.shacl_validator import SHACLValidator
validator = SHACLValidator("shacl_library/")
report = validator.validate("model.ttl")
print(f"Violations: {report.violation_count}")
```

## Prefixes Used

| Prefix | Namespace |
|---|---|
| `sh:` | `http://www.w3.org/ns/shacl#` |
| `ifc:` | `https://standards.buildingsmart.org/IFC/DEV/IFC4_3/OWL#` |
| `ex:` | `https://dlenc.co.kr/bridge/ontology#` |
| `xsd:` | `http://www.w3.org/2001/XMLSchema#` |
