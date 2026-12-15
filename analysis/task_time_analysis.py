import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

root = Path(__file__).resolve().parent
participants = json.loads((root.parent / 'data' / 'anonymized_study_data.json').read_text())
participants = [p for p in participants if not p['excluded']]
assert len(participants) == 14
conditions = [(True, 'balanced'), (True, 'biased'), (False, 'balanced'), (False, 'biased')]
labels = ['Balanced', 'Biased', 'Balanced', 'Biased']
positions = [0, 1, 2.5, 3.5]
measures = [('duration_seconds', 'Total task duration'), ('recommendation_time_seconds', 'Recommendation screen time')]
plt.rcParams.update({'font.size': 10, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False})
fig, axes = plt.subplots(2, 1, figsize=(5.5, 6.0), layout='constrained')
for ax, (key, title) in zip(axes, measures):
    for i, (oversight, condition) in enumerate(conditions):
        values = np.array([t[key] for p in participants if p['oversight_enabled'] == oversight for t in p['task_results'] if t['condition'] == condition])
        assert len(values) == (12 if oversight else 16) and np.all(values > 0)
        q1, median, q3 = np.percentile(values, [25, 50, 75], method='linear')
        print(title, oversight, condition, len(values), round(median, 2), round(q3-q1, 2))
        x = positions[i]
        jitter = np.linspace(-.15, .15, len(values))
        ax.scatter(x+jitter, np.sort(values), s=19, alpha=.55, color=f'C{i%2}', edgecolors='none', zorder=2)
        ax.vlines(x, q1, q3, color='black', lw=2.2, zorder=3)
        ax.hlines(median, x-.23, x+.23, color='black', lw=2.4, zorder=4)
    ax.set_yscale('log')
    ax.set_ylabel('Seconds (log scale)')
    ax.set_title(title, loc='left', fontweight='bold')
    ax.set_xticks(positions, labels)
    ax.set_xlim(-.5, 4)
    ax.axvline(1.75, color='0.8', lw=.8)
    ax.grid(axis='y', which='major', alpha=.2)
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.text(.20, -.17, 'Oversight available', transform=ax.transAxes, ha='center', fontsize=9)
    ax.text(.80, -.17, 'Oversight unavailable', transform=ax.transAxes, ha='center', fontsize=9)
fig.get_layout_engine().set(h_pad=.12, hspace=.18)
out = root / 'results'
out.mkdir(exist_ok=True)
fig.savefig(out / 'task_completion_time.pdf', bbox_inches='tight')
fig.savefig(out / 'task_completion_time.png', dpi=300, bbox_inches='tight')
