"""
Reproduce Fig. 11: Radar chart comparison.
Kim (2026) ASCE JCCE CPENG-8522.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

labels    = ['Detection\nAccuracy', 'Time\nEfficiency', 'Interoperability', 'Scalability', 'Lifecycle\nIntegration']
conv      = [5.0, 4.0, 4.5, 5.0, 3.0]
proposed  = [6.5, 6.4, 6.5, 6.75, 4.5]

N = len(labels)
angles = [n / N * 2 * np.pi for n in range(N)]
angles += angles[:1]
conv     += conv[:1]
proposed += proposed[:1]

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
ax.plot(angles, conv,     'o--', color='#AED6F1', linewidth=1.5, label='Conventional', markersize=5)
ax.fill(angles, conv,     alpha=0.15, color='#AED6F1')
ax.plot(angles, proposed, 's-',  color='#1B3A6B', linewidth=2.0, label='Proposed (SDDE-QRF)', markersize=6)
ax.fill(angles, proposed, alpha=0.20, color='#1B3A6B')

ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels, fontsize=10)
ax.set_ylim(0, 10)
ax.set_yticks([2, 4, 6, 8, 10])
ax.set_yticklabels(['2','4','6','8','10'], fontsize=7.5, color='gray')
ax.set_title('Fig. 11. Comparative Evaluation — Five Dimensions (0–10 scale)\n'
             '(Kim 2026, ASCE JCCE CPENG-8522)', y=1.08, fontsize=10)
ax.legend(loc='upper right', bbox_to_anchor=(1.25, 1.15), fontsize=10)
ax.grid(color='#D5D8DC', lw=0.6)
plt.tight_layout()
plt.savefig('expected_output/Fig11_radar_chart.png', dpi=300, bbox_inches='tight')
print("✅ Fig. 11 saved: expected_output/Fig11_radar_chart.png")
plt.close()
