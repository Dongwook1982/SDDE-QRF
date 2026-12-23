# Paper-to-repository mapping

| Paper item | Repository | Type |
|---|---|---|
| Figs. 1-11 | `examples/reproduce_paper/make_figures.py` | drawn from published values |
| Table 1 | `software_version.txt` | listing |
| Table 3 | `shacl_library/` | countable from files |
| Table 5 (KPI), Table 6 (inconsistencies), Table 7 (detection), Table 8 (RUL) | `examples/reproduce_paper/published_values.py` | arithmetic check of published values |
| Table 9 | `docs/scoring_rubric.md` | procedure |
| Definition of data inconsistency | `scripts/audit_inconsistencies.py`, `examples/audit/` | reference implementation, synthetic example |
| Coordinate offset correction | `scripts/apply_crs_offset.py` | tool; project offset components not public |
| Reference-model test (47 seeded violations) | `scripts/run_reference_tests.py` | reproducible |
| Replay test with synthetic input | `examples/replay/` | reproducible; input and log included |
| 134 SHACL shapes, 22 SWRL rules | `shacl_library/`, `swrl_rules/` | countable from files |
