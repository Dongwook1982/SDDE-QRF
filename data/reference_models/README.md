# Reference IFC Models

Five reference IFC 4.3 models used for SHACL rule library verification.
Each model contains **pre-defined known violations** for testing rule correctness.

## Summary

| Model | Category focus | Known violations | Description |
|---|---|---|---|
| `ref_model_01_geometric_violations.ifc` | Geometric (GEO-01 to GEO-09) | 9 | Insufficient cover, dimensions below minimum |
| `ref_model_02_material_violations.ifc` | Material (MAT-01 to MAT-07) | 10 | Sub-standard concrete grade, rebar strength |
| `ref_model_03_mixed_violations.ifc` | Load capacity + fire resistance | 10 | Load below minimum, fire rating insufficient |
| `ref_model_04_mixed_violations.ifc` | IFC completeness + COBie | 9 | Missing attributes, absent GUID, COBie gaps |
| `ref_model_05_mixed_violations.ifc` | Cross-category | 9 | Mixed violations spanning all six categories |
| **Total** | | **47** | |

## Validation Results

PySHACL 0.23 tested against these models:
- **False positives**: 12 of 134 shapes flagged spuriously (FP rate = 8.2%)
- **False negatives**: 0 (all 47 known violations were detected)
- **Behavior**: Conservative — over-detection preference is intentional for safety-critical infrastructure

## Usage

```bash
python scripts/run_validation.py \
    --ifc data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes shacl_library/ \
    --output results/ref_01_report.jsonld
```
