#!/bin/bash
# Reproduce all paper Figures and Tables
# Usage: bash run_all.sh
# Runtime: ~15 min (reference models) / ~45 min (full 2.1 GB dataset)

set -e
cd "$(dirname "$0")"
echo "======================================================"
echo " SDDE-QRF: Full Paper Result Reproduction"
echo " Kim (2026), ASCE JCCE, CPENG-8522"
echo "======================================================"
mkdir -p expected_output

# Check deps
python -c "import matplotlib, pandas, numpy, scipy" || \
    { echo "ERROR: pip install -r ../../requirements.txt"; exit 1; }

echo ""
echo "[1/8] Table 5 — Data inconsistencies..."
python reproduce_table5.py

echo "[2/8] Table 6 — Inconsistencies by source..."
python reproduce_table6.py

echo "[3/8] Table 7 — Compliance metrics..."
python reproduce_table7.py

echo "[4/8] Fig. 7 — Bar chart..."
python plot_fig7.py

echo "[5/8] Fig. 8 — Compliance comparison..."
python plot_fig8.py

echo "[6/8] Fig. 9 — Deterioration curves..."
python plot_fig9.py

echo "[7/8] Fig. 10 — RUL model..."
python plot_fig10.py

echo "[8/8] Fig. 11 — Radar chart..."
python plot_fig11.py

echo ""
echo "======================================================"
echo " ✅ Reproduction complete."
echo " Outputs: examples/reproduce_paper/expected_output/"
echo "======================================================"
ls -lh expected_output/
