# Replay test with synthetic input

`replay_input.csv` holds 6,000 simulated baseline strain samples (one every 100 ms) and one injected
pulse of 180.0 microstrain. **It is synthetic, not field data.**

| Baseline model | Value |
|---|---|
| Type | AR(1) noise + linear drift + sinusoid |
| Random seed | 8522 |
| AR coefficient, innovation SD | 0.82, 1.2 microstrain |
| Drift | 0.006 microstrain/s |
| Sinusoid | amplitude 2 microstrain, period 73 s |

The condition index values in `config.json` are assumed inputs. The 487 kN load capacity is a
violation seeded in reference model 03.

```bash
python examples/replay/run_replay.py            # print the result
python examples/replay/run_replay.py --write    # also overwrite run_log.json
```

## Result

The filter flags the pulse. It also flags 21 of the 5,970 evaluated baseline samples (0.35%), which
are false detections. A single-sample 3-sigma rule therefore needs a persistence or confirmation
criterion before field use.

`run_log.json` is the record of one execution, with the SHA-256 of the input, software versions and
step durations. The durations describe that software run only. They are not streaming latencies.
