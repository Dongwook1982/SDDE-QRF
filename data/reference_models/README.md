# Reference IFC models

Synthetic IFC 4.3 models for regression testing, written by `scripts/generate_reference_models.py`.
`seeded_violations.json` lists every seeded violation with its rule id and element GlobalId.

| Model | Seeded | Content |
|---|---|---|
| `ref_model_01_geometric_violations.ifc` | 9 | GEO_01 to GEO_09 |
| `ref_model_02_material_violations.ifc` | 10 | MAT_01-07, 09, 16, 20 |
| `ref_model_03_mixed_violations.ifc` | 10 | six load capacity, four fire resistance |
| `ref_model_04_mixed_violations.ifc` | 9 | five IFC completeness, four COBie |
| `ref_model_05_mixed_violations.ifc` | 9 | five SHACL (GEO, MAT, LOAD, COMP, COBIE), four SWRL-only (S02, S04, S05, S06) |
| **Total** | **47** | 43 SHACL, 4 SWRL-only |

Regenerate and score:

```bash
python scripts/generate_reference_models.py
python scripts/run_reference_tests.py
```

The compliant baseline is derived from the shape library, so zero spurious results are expected here.
The test shows that the pipeline and the rules work. It does not estimate accuracy on real models.
