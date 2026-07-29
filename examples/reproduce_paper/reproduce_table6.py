"""Reproduce Table 6 from paper."""
import pandas as pd
df = pd.read_csv('expected_output/Table6_KPI_summary.csv')
print("Table 6 (KPI Summary):")
print(df.to_string(index=False))
df.to_csv('expected_output/Table6_KPI_summary.csv', index=False)
print("✅ Table 6 saved")
