import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

root = Path(__file__).resolve().parent
participants = json.loads((root.parent / 'data' / 'anonymized_study_data.json').read_text())
participants = [p for p in participants if not p['excluded'] and p['oversight_enabled']]
conditions = ['balanced', 'biased']
metrics = [('research_time_seconds', 'Research screen time (s)'), ('dropdown_opens', 'Total dropdown openings'), ('unique_dropdowns_opened', 'Unique dropdowns opened')]
print('Participants:',len(participants))
print('Ever opened:',sum(any(t['dropdown_opens']>0 for t in p['task_results']) for p in participants))
for c in conditions:
    tasks = [t for p in participants for t in p['task_results'] if t['condition']==c]
    print(c, 'tasks:',len(tasks),'with openings:',sum(t['dropdown_opens']>0 for t in tasks))
    for key,label in metrics:
        a = np.array([t[key] for t in tasks]); q = np.percentile(a,[25,50,75]); print(label, 'median',q[1],'IQR',q[2]-q[0], 'range',a.min(),a.max())
plt.rcParams.update({'font.size':9,'pdf.fonttype':42})
fig, axes = plt.subplots(1,3,figsize=(7.1,3.1),layout='constrained')
for ax,(key,label) in zip(axes,metrics):
    for i,c in enumerate(conditions):
        a = [t[key] for p in participants for t in p['task_results'] if t['condition']==c]
        q1,med,q3=np.percentile(a,[25,50,75]); ax.scatter(i+np.linspace(-.07,.07,len(a)),a,s=19,alpha=.75)
        ax.vlines(i,q1,q3,color='black',lw=1.5); ax.hlines(med,i-.2,i+.2,color='black',lw=2)
    ax.set_xticks([0,1],['Balanced','Biased']); ax.set_ylabel(label); ax.grid(axis='y',alpha=.2); ax.spines[['top','right']].set_visible(False)
    if key=='research_time_seconds': ax.set_yscale('log'); ax.set_ylim(.5,2000)
    else: ax.yaxis.set_major_locator(MaxNLocator(integer=True)); ax.set_ylim(bottom=-1)
out = root / 'results'
out.mkdir(exist_ok=True)
fig.savefig(out/'oversight_engagement_revised.pdf',bbox_inches='tight'); fig.savefig(out/'oversight_engagement_revised.png',dpi=300,bbox_inches='tight')
