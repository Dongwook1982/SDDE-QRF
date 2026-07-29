# Paper Reproduction Package

Reproduce all key results from:
> Kim, D. (2026). "Standardized Digital Data Exchange and Quality Review Framework
> for Infrastructure Management." *J. Comput. Civ. Eng.*, ASCE. CPENG-8522.

## One-command full reproduction

```bash
cd examples/reproduce_paper
bash run_all.sh
```

Generates all outputs in `expected_output/` in **~15 minutes** on the reference hardware.

## What is reproduced

| Output | Paper location | Script |
|---|---|---|
| `Table5_inconsistencies.csv` | Table 5 | `reproduce_table5.py` |
| `Table6_inconsistencies_by_source.csv` | Table 6 | `reproduce_table6.py` |
| `Table7_compliance_metrics.csv` | Table 7 | `reproduce_table7.py` |
| `Fig7_barchart.png` | Fig. 7 | `plot_fig7.py` |
| `Fig8_compliance_comparison.png` | Fig. 8 | `plot_fig8.py` |
| `Fig9_deterioration_curves.png` | Fig. 9 | `plot_fig9.py` |
| `Fig10_rul_model.png` | Fig. 10 | `plot_fig10.py` |
| `Fig11_radar_chart.png` | Fig. 11 | `plot_fig11.py` |
| `validation_report.jsonld` | §Results, Compliance | `run_validation.py` |
| `statistical_tests.txt` | §Results (all t-tests) | `run_stats.py` |

## Requirements

```bash
pip install -r ../../requirements.txt
# For full validation (IFC dataset): download from Zenodo
# DOI: https://doi.org/10.5281/zenodo.XXXXXXX
# Without the full dataset, reference models are used as proxies.
```

## Dataset note

The primary 2.1 GB IFC dataset is archived on Zenodo (DOI above).
The reference models in `data/reference_models/` are used here as substitutes
for structural reproducibility testing. Quantitative results will differ from
the paper values when using reference models instead of the full dataset.
