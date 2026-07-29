"""Reproduce Fig. 8: Compliance workflow comparison."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, axes = plt.subplots(1, 2, figsize=(11, 6))
NAVY, GREEN, GRAY = '#1B3A6B', '#1A5E37', '#5D6D7E'

for ax, (title, time, fn, color) in zip(axes, [
    ('Conventional\n(3 BIM Engineers)', 46.1, 37.9, '#AED6F1'),
    ('Proposed\n(SDDE-QRF + PySHACL)', 18.4, 18.1, '#A9DFBF')
]):
    steps = ['IFC\nParsing', 'Rule\nEncoding', 'Compliance\nCheck', 'Report\nGeneration', 'DT\nSync']
    ys = range(len(steps))
    for y, step in enumerate(steps):
        ax.barh(y, 1, color=color, edgecolor=NAVY, linewidth=0.8, height=0.6)
        ax.text(0.5, y, step, ha='center', va='center', fontsize=9, color=NAVY, fontweight='bold')
    ax.set_xlim(0, 1); ax.set_ylim(-0.5, len(steps)-0.5)
    ax.set_yticks([]); ax.set_xticks([])
    ax.set_title(f'{title}\nTime: {time} min  |  FN rate: {fn}%', fontsize=10, color=NAVY, fontweight='bold')
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

fig.suptitle('Fig. 8. Compliance-Checking Workflow: Conventional vs. SDDE-QRF\n(Kim 2026, ASCE JCCE CPENG-8522)', fontsize=10)
plt.tight_layout()
plt.savefig('expected_output/Fig8_compliance_comparison.png', dpi=300, bbox_inches='tight')
print("✅ Fig. 8 saved: expected_output/Fig8_compliance_comparison.png")
plt.close()
