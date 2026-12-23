# Data

## Not public

The project IFC model (2.1 GB) and the 116-violation consensus ground truth are
available from the corresponding author on reasonable request. The field sensor records and the full
sensor lookup table are not part of this archive.

## `reference_models/`

Five synthetic IFC 4.3 models with 47 seeded violations. See its README.

## `sample_sensor_data/sample_shm_data.csv`

1,000 **synthetic** readings from five sensors (200 time steps of 100 ms, 20 s). It illustrates the
message format only. Columns: `timestamp_ms, sensor_id, ifc_guid, sensor_type, value, unit`. Strain
is in microstrain.

## `sensor_guid_lookup.json`

Sensor ID to IFC GlobalId for the five sensors of the sample file.
