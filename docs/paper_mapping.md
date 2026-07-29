# Paper-to-Repository Mapping

Maps every Figure, Table, and key claim in the paper to the corresponding
repository file or script.

> Paper: Kim (2026). "Standardized Digital Data Exchange and Quality Review
> Framework for Infrastructure Management." ASCE JCCE. CPENG-8522.

---

## Figures

| Figure | Paper content | Repository file | Reproduce with |
|---|---|---|---|
| **Fig. 1** | Four-layer framework | `README.md` §Overview | — (conceptual) |
| **Fig. 2** | System architecture | `docs/architecture.md` | — |
| **Fig. 3** | IFC entity distribution + scalability | `data/README.md` | `examples/reproduce_paper/plot_fig3.py` |
| **Fig. 4** | Rule encoding pipeline | `shacl_library/README.md` | — |
| **Fig. 5** | DT streaming architecture | `src/digital_twin/streaming_pipeline.py` | `docker-compose.yml` |
| **Fig. 6** | Validation workflow | `scripts/run_validation.py` | — |
| **Fig. 7** | Data inconsistency bar chart | `examples/example01/plot_fig7.py` | `cd examples/example01 && bash run.sh` |
| **Fig. 8** | Compliance workflow comparison | `examples/reproduce_paper/plot_fig8.py` | `cd examples/reproduce_paper && python plot_fig8.py` |
| **Fig. 9** | Deterioration curves | `examples/reproduce_paper/plot_fig9.py` | `cd examples/reproduce_paper && python plot_fig9.py` |
| **Fig. 10** | RUL logistic model | `examples/reproduce_paper/plot_fig10.py` | `cd examples/reproduce_paper && python plot_fig10.py` |
| **Fig. 11** | Radar chart | `examples/reproduce_paper/plot_fig11.py` | `cd examples/reproduce_paper && python plot_fig11.py` |

---

## Tables

| Table | Paper content | Repository file | Data source |
|---|---|---|---|
| **Table 1** | Software stack | `software_version.txt` | `docker-compose.yml` |
| **Table 2** | Data source classification | `docs/architecture.md` | `src/standardization/` |
| **Table 3** | SHACL shape distribution | `shacl_library/README.md` | `shacl_library/` (6 dirs) |
| **Table 4** | DT streaming latency | `software_version.txt` | `src/digital_twin/streaming_pipeline.py` |
| **Table 5** | KPI summary | `examples/reproduce_paper/reproduce_table5.py` | `examples/reproduce_paper/expected_output/Table5_inconsistencies.csv` |
| **Table 6** | Data inconsistencies by source | `examples/example01/generate_table5.py` | `examples/example01/expected_output/Table5_inconsistencies.csv` |
| **Table 7** | Compliance metrics | `examples/reproduce_paper/reproduce_table7.py` | `examples/reproduce_paper/expected_output/Table7_compliance_metrics.csv` |
| **Table 8** | RUL predictions | `examples/reproduce_paper/plot_fig9.py` | Logistic model params in `plot_fig9.py` |
| **Table 9** | Evaluation scores | `examples/reproduce_paper/plot_fig11.py` | Scores hard-coded from paper |
| **Table 10** | Benchmark comparison | `docs/architecture.md` | — |

---

## Key Claims → Repository Evidence

| Claim (paper) | Evidence file |
|---|---|
| 134 SHACL shapes | `shacl_library/` (6 subdirs, `.ttl` files) |
| 22 SWRL rules | `swrl_rules/bridge_structural_rules.swrl` |
| Cohen's κ = 0.84 | `shacl_library/README.md` §Expert verification |
| 0 FN on 47 known violations | `data/reference_models/README.md` |
| 245,321 IFC entities | `metadata.json`; Zenodo DOI: 10.5281/zenodo.XXXXXXX |
| 1,847,432 RDF triples | `software_version.txt` |
| 225 ms latency (σ=31 ms) | `software_version.txt`; `src/digital_twin/streaming_pipeline.py` |
| t(9)=61.4, p<0.001 | `examples/reproduce_paper/reproduce_table5.py` |
| t(2)=7.8, p=0.016 | `examples/reproduce_paper/reproduce_table7.py` |
| R²>0.95 (all components) | `examples/reproduce_paper/plot_fig9.py` |
| Python 3.11 implementation | `src/` + `requirements.txt` |
| Docker deployment | `docker-compose.yml` + `Dockerfile` |
| Open-source (MIT) | `LICENSE` |

---

## Dataset (Zenodo)

| Content | Zenodo file | Size |
|---|---|---|
| Primary IFC model | `bridge_model_anonymized.ifc` | 2.1 GB |
| Pre-built RDF | `bridge_model_anonymized.ttl` | 1.3 GB |
| Ground truth (116 violations) | `ground_truth_violations.json` | 12 KB |
| Sensor GUID lookup | `sensor_guid_lookup.json` | 48 KB |
| 10-run validation results | `validation_results_10runs.zip` | 2.3 MB |

**Zenodo DOI**: https://doi.org/10.5281/zenodo.XXXXXXX
