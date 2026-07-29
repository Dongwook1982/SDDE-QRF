"""
Reproduce Fig. 9: Logistic deterioration curves.
Kim (2026) ASCE JCCE CPENG-8522.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def C(t, k, t0, C0=100):
    return C0 / (1 + np.exp(k * (t - t0)))

t = np.linspace(0, 35, 300)
components = {
    "Bridge Deck": {"k": 0.182, "t0": 20.1, "color": "#2E86C1", "conv_rul": 12},
    "Girders":     {"k": 0.147, "t0": 24.8, "color": "#1A5E37", "conv_rul": 18},
    "Columns":     {"k": 0.131, "t0": 26.7, "color": "#E67E22", "conv_rul": 20},
}

fig, ax = plt.subplots(figsize=(9, 5.5))
for name, p in components.items():
    c_dt  = C(t, p["k"], p["t0"])
    c_con = C(t, p["k"]*1.25, p["t0"]*0.82)  # conventional: faster deterioration
    ax.plot(t, c_dt,  color=p["color"], lw=2.0, label=f'{name} (DT-enhanced)')
    ax.plot(t, c_con, color=p["color"], lw=1.0, ls='--', alpha=0.6, label=f'{name} (Conventional)')
    # RUL annotation
    ax.axvline(p["conv_rul"], color=p["color"], lw=0.5, ls=':', alpha=0.4)

ax.axhline(70, color='#5D6D7E', lw=1.0, ls='-.', alpha=0.7)
ax.text(35.3, 70, '70% maintenance\nthreshold', ha='left', va='center', fontsize=8, color='#5D6D7E')
ax.set_xlabel('Years from Present Inspection', fontsize=11)
ax.set_ylabel('Condition Index (%)', fontsize=11)
ax.set_title('Fig. 9. Predicted Deterioration Curves — DT-Enhanced vs. Conventional\n'
             '(Kim 2026, ASCE JCCE CPENG-8522)', fontsize=10)
ax.set_xlim(0, 37); ax.set_ylim(40, 105)
ax.legend(fontsize=8.5, ncol=2)
ax.yaxis.grid(True, color='#D5D8DC', lw=0.5, zorder=0)
ax.set_axisbelow(True)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig('expected_output/Fig9_deterioration_curves.png', dpi=300, bbox_inches='tight')
print("✅ Fig. 9 saved: expected_output/Fig9_deterioration_curves.png")
plt.close()
