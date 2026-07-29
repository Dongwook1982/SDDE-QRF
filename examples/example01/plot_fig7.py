"""
Plot Fig. 7 from paper: Bar chart of data inconsistencies by source type.
Reproduces Kim (2026) ASCE JCCE Fig. 7.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Paper data
sources = ["BIM models\n(IFC 4.3)", "GIS/\nGeospatial", "IoT/Sensor\nMetadata", "FM/COBie\nHandover"]
before  = [120, 80, 95, 110]
after   = [65,  42, 50, 60]
reductions = [45.8, 47.5, 47.4, 45.5]

x = np.arange(len(sources))
w = 0.35

fig, ax = plt.subplots(figsize=(9, 5.5))
bars_before = ax.bar(x - w/2, before, w, label='Before Standardization',
                     color='#AED6F1', edgecolor='#2E86C1', linewidth=0.8)
bars_after  = ax.bar(x + w/2, after,  w, label='After Standardization',
                     color='#A9DFBF', edgecolor='#1A5E37', linewidth=0.8)

# Reduction labels
for i, (b, a, r) in enumerate(zip(before, after, reductions)):
    ax.annotate(f'−{r}%', xy=(x[i], max(b, a) + 3),
                ha='center', fontsize=9, color='#C0392B', fontweight='bold')

ax.set_xlabel('Data Source Type', fontsize=11)
ax.set_ylabel('Number of Inconsistencies', fontsize=11)
ax.set_title('Fig. 7. Data Inconsistencies Before/After Standardization\n'
             '(Kim 2026, ASCE JCCE CPENG-8522)', fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels(sources, fontsize=10)
ax.legend(fontsize=10)
ax.set_ylim(0, 145)
ax.yaxis.grid(True, color='#D5D8DC', linewidth=0.5, zorder=0)
ax.set_axisbelow(True)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('expected_output/Fig7_barchart.png', dpi=300, bbox_inches='tight')
print("Fig. 7 saved to expected_output/Fig7_barchart.png")

# Also save source data
df = pd.DataFrame({
    'source': sources, 'before': before,
    'after': after, 'reduction_pct': reductions
})
df.to_csv('expected_output/Fig7_barchart_data.csv', index=False)
plt.close()
