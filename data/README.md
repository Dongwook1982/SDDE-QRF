# Data Directory

## Full Dataset (Zenodo)

The primary validation dataset (anonymized PC girder bridge, 245,321 IFC 4.3 entities,
2.1 GB) is too large for GitHub and is archived on Zenodo:

> Kim, D. (2026). *SDDE-QRF: Validation dataset and SHACL rule library for
> standardized digital data exchange in infrastructure management* [Data set].
> Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX

### Dataset Contents (Zenodo archive)

| File | Size | Description |
|---|---|---|
| `bridge_model_anonymized.ifc` | 2.1 GB | Primary validation IFC 4.3 model (245,321 entities) |
| `bridge_model_anonymized.ttl` | 1.3 GB | Pre-serialized RDF (1,847,432 triples) |
| `sensor_guid_lookup.json` | 48 KB | Sensor ID → IFC GUID mapping table (16 sensors) |
| `ground_truth_violations.json` | 12 KB | 116-violation consensus ground truth (4 reviewers) |
| `validation_results_10runs.zip` | 2.3 MB | Raw PySHACL results (10 repeated runs) |

## This Directory

### `reference_models/`

Five small IFC 4.3 models with **47 known violations** for SHACL rule library verification.
See `reference_models/README.md` for details.

### `sample_sensor_data/`

`sample_shm_data.csv` — 1,000 synthetic sensor readings from 5 SHM/SCADA sensors
(10 minutes at 100 ms intervals). Illustrates the Kafka topic message format.
Column schema: `timestamp_ms, sensor_id, ifc_guid, sensor_type, value, unit`

## Sensor-to-GUID Mapping Format

```json
{
  "STR-P1-A": "3SiAR0qv8HuO00025COL01",
  "STR-P1-B": "3SiAR0qv8HuO00025COL02",
  "VIB-G1":   "3SiAR0qv8HuO00025BM001",
  "CRK-D1":   "3SiAR0qv8HuO00025SLB01",
  "SCA-PLC1": "3SiAR0qv8HuO00025AUT01"
}
```

The full 16-sensor lookup table is in the Zenodo archive (`sensor_guid_lookup.json`).
