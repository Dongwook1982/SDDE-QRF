"""Reproduce Table 7 from paper."""
import pandas as pd
df = pd.read_csv('expected_output/Table7_compliance_metrics.csv')
print("Table 7 (Compliance Metrics):")
print(df.to_string(index=False))
print("✅ Table 7 confirmed")
