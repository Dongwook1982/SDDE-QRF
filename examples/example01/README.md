# Example 01: Reproduce Table 5 & Fig. 7 (Data Inconsistency Results)

## What this reproduces

**Paper Table 5** — Data Inconsistencies Before/After Standardization  
**Paper Fig. 7** — Bar chart: inconsistencies by data source type

## Expected output (from paper)

| Data source | Before | After | Reduction |
|---|---|---|---|
| BIM models | 120 | 65 | 45.8% |
| GIS/geospatial | 80 | 42 | 47.5% |
| IoT/sensor | 95 | 50 | 47.4% |
| FM/COBie | 110 | 60 | 45.5% |
| **Total** | **405** | **217** | **46.2%** |

*t*(9) = 61.4, *p* < 0.001, Cohen's *d* = 22.1; 95% CI [44.8%, 47.6%]

## Quick Run

```bash
cd examples/example01
bash run.sh
```

## Files

| File | Description |
|---|---|
| `run.sh` | One-command reproduction script |
| `input.ifc` → `../../data/reference_models/ref_model_01_geometric_violations.ifc` | Input IFC model |
| `expected_output/Table5_inconsistencies.csv` | Expected Table 5 data |
| `expected_output/Fig7_barchart_data.csv` | Expected Fig. 7 source data |
| `expected_output/validation_report.jsonld` | Expected SHACL validation report |

## Step-by-step

```bash
# Step 1: Convert IFC to RDF
python ../../scripts/run_validation.py \
    --ifc ../../data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes ../../shacl_library/ \
    --output expected_output/validation_report.jsonld \
    --verbose

# Step 2: Generate Table 5 CSV
python generate_table5.py --report expected_output/validation_report.jsonld

# Step 3: Generate Fig. 7 bar chart
python plot_fig7.py --csv expected_output/Fig7_barchart_data.csv
```
