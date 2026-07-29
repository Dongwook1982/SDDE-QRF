#!/bin/bash
# SDDE-QRF Example 01: Reproduce Table 5 & Fig. 7
# Usage: bash run.sh
# Expected runtime: ~5 minutes

set -e
cd "$(dirname "$0")"
echo "=== SDDE-QRF Example 01: Table 5 & Fig. 7 Reproduction ==="
echo ""

# Check dependencies
python -c "import ifcopenshell, rdflib, pyshacl, pandas, matplotlib" 2>/dev/null \
    || { echo "ERROR: Install dependencies: pip install -r ../../requirements.txt"; exit 1; }

mkdir -p expected_output

# Step 1: IFC → RDF
echo "[1/3] Converting IFC to RDF (IfcOpenShell)..."
python ../../scripts/run_validation.py \
    --ifc ../../data/reference_models/ref_model_01_geometric_violations.ifc \
    --shapes ../../shacl_library/ \
    --output expected_output/validation_report.jsonld

# Step 2: Table 5 CSV
echo "[2/3] Generating Table 5 data..."
python generate_table5.py

# Step 3: Fig. 7 bar chart
echo "[3/3] Plotting Fig. 7..."
python plot_fig7.py

echo ""
echo "✅ Done. Outputs in examples/example01/expected_output/"
echo "   - Table5_inconsistencies.csv"
echo "   - Fig7_barchart.png"
echo "   - validation_report.jsonld"
