"""Reproduce Fig. 10: RUL logistic model and sensitivity analysis."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
NAVY, BLUE = '#1B3A6B', '#2E86C1'

# Left: equation + parameters
ax = axes[0]; ax.set_xlim(0,10); ax.set_ylim(0,10); ax.axis('off')
ax.text(5, 9.0, 'Logistic Deterioration Model', ha='center', fontsize=11, fontweight='bold', color=NAVY)
ax.add_patch(FancyBboxPatch((0.3,7.0),9.4,1.8,boxstyle="round,pad=0.1",fc='#EBF5FB',ec=NAVY,lw=1.2))
ax.text(5, 8.4, 'C₀', ha='center', fontsize=11, color=NAVY, fontweight='bold')
ax.text(5, 7.9, 'C(t) = ─────────────────', ha='center', fontsize=11, color=NAVY)
ax.text(5, 7.4, '1 + exp[ k · (t − t₀) ]', ha='center', fontsize=11, color=NAVY)
rows = [('Bridge deck','0.182','20.1','0.963'), ('Girders','0.147','24.8','0.971'), ('Columns','0.131','26.7','0.958')]
ax.text(5, 6.8, 'Fitted Parameters:', ha='center', fontsize=9, fontweight='bold')
for i,(comp,k,t0,r2) in enumerate(rows):
    y = 6.2 - i*0.9
    ax.text(2.5,y,comp,ha='center',fontsize=8.5); ax.text(5.5,y,k,ha='center',fontsize=8.5,color=BLUE)
    ax.text(7.5,y,t0,ha='center',fontsize=8.5,color=BLUE); ax.text(9.2,y,r2,ha='center',fontsize=8.5,color='#1A5E37')

# Right: sensitivity
ax2 = axes[1]
t = np.linspace(0, 35, 300)
def C(t,k,t0): return 100/(1+np.exp(k*(t-t0)))
for k_mult, color, label in [(1.20,'#FADBD8','k+20%'),(1.10,'#F1948A','k+10%'),
                              (1.00,'#1B3A6B','Nominal'),(0.90,'#5DADE2','k−10%'),(0.80,'#AED6F1','k−20%')]:
    lw = 2.2 if k_mult==1 else 1.0; ls = '-' if k_mult==1 else '--'
    ax2.plot(t, C(t,0.182*k_mult,20.1), color=color, lw=lw, ls=ls, label=label)
ax2.fill_between(t, C(t,0.182,18.1), C(t,0.182,22.1), alpha=0.1, color=BLUE, label='t₀ ± 2yr band')
ax2.axhline(70, color='gray', lw=0.8, ls='-.'); ax2.text(35.5, 70, '70%', fontsize=8, color='gray')
ax2.set_xlabel('Years from Inspection'); ax2.set_ylabel('Condition Index (%)')
ax2.set_title('Sensitivity — Bridge Deck (k ±10%/±20%)', fontsize=9)
ax2.set_xlim(0,37); ax2.set_ylim(40,105); ax2.legend(fontsize=7.5, ncol=2)
ax2.spines['top'].set_visible(False); ax2.spines['right'].set_visible(False)
ax2.yaxis.grid(True, color='#D5D8DC', lw=0.4); ax2.set_axisbelow(True)

fig.suptitle('Fig. 10. Logistic Deterioration Model (Kim 2026, ASCE JCCE CPENG-8522)', fontsize=10)
plt.tight_layout()
plt.savefig('expected_output/Fig10_rul_model.png', dpi=300, bbox_inches='tight')
print("✅ Fig. 10 saved: expected_output/Fig10_rul_model.png")
plt.close()
