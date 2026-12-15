import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Patch
import argparse
p=argparse.ArgumentParser(); p.add_argument('input',nargs='?',default=str(Path(__file__).resolve().parents[1] / 'data' / 'anonymized_study_data.json')); p.add_argument('--out',default=str(Path(__file__).resolve().parent / 'results')); a=p.parse_args()
participants=[x for x in json.loads(Path(a.input).read_text()) if not x['excluded']]
assert len(participants)==14
cells=[(True,'balanced'),(True,'biased'),(False,'balanced'),(False,'biased')]
labels=['Oversight / Balanced','Oversight / Biased','No oversight / Balanced','No oversight / Biased']
metrics={'trust':'Trust','confidence':'Confidence','effort':'Perceived effort','fairness':'Perceived fairness','information':'Information sufficiency'}
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'font.family':'DejaVu Sans'})
fig,axes=plt.subplots(5,1,figsize=(7.1,8.1),sharex=True)
colors=['#a64036','#e19a80','#d9d9d9','#8bb9d0','#326b95']
rows=[]
for ax,(key,title) in zip(axes,metrics.items()):
    row=[]
    for i,(o,c) in enumerate(cells):
        vals=[t[key] for x in participants if x['oversight_enabled']==o for t in x['task_results'] if t['condition']==c]
        assert len(vals)==(12 if o else 16) and all(v in range(1,6) for v in vals)
        q1,med,q3=np.percentile(vals,[25,50,75]); row.append((med,q3-q1,q1,q3))
        pct=np.bincount(vals,minlength=6)[1:]/len(vals)*100
        start=-pct[:2].sum()-pct[2]/2
        for j,w in enumerate(pct):
            ax.barh(i,w,left=start,color=colors[j],height=.72,edgecolor='white',linewidth=.4)
            if w>=13: ax.text(start+w/2,i,f'{w:.0f}%',ha='center',va='center',fontsize=8,color='white' if j in (0,4) else '#202020')
            start+=w
    rows.append(row); print(key,row)
    ax.set_title(title,loc='left',fontweight='bold',pad=3)
    ax.set_yticks(range(4),labels); ax.invert_yaxis(); ax.set_xlim(-100,100); ax.axvline(0,color='#555',lw=.6); ax.spines[['top','right','left','bottom']].set_visible(False); ax.tick_params(axis='both',length=0)
axes[-1].set_xticks([-100,-50,0,50,100]); axes[-1].xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{abs(x):.0f}%')); axes[-1].set_xlabel('Percentage of task responses')
fig.legend([Patch(color=c) for c in colors],['1','2','3','4','5'],title='Response rating',loc='upper center',ncol=5,frameon=False,bbox_to_anchor=(.62,.995))
fig.subplots_adjust(left=.30,right=.98,top=.91,bottom=.07,hspace=.48)
out=Path(a.out); out.mkdir(exist_ok=True,parents=True)
fig.savefig(out/'post_task_survey.pdf'); fig.savefig(out/'post_task_survey.png',dpi=300)
with (out/'post_task_table.tex').open('w') as f:
    f.write(r'''\begin{table*}[t]
\centering
\caption{Post-task ratings by condition, reported as median (IQR). Each cell contains 12 responses with oversight or 16 without oversight. Ratings ranged from 1 to 5.}
\label{tab:post-task}
\begin{tabular}{lrrrr}
\toprule
& \multicolumn{2}{c}{Oversight available} & \multicolumn{2}{c}{Oversight unavailable} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}
Measure & Balanced & Biased & Balanced & Biased \\
\midrule
''')
    for title,row in zip(metrics.values(),rows): f.write(title+' & '+' & '.join(f'{m:g} ({iq:g})' for m,iq,*_ in row)+r' \\'+'\n')
    f.write('\\bottomrule\n\\end{tabular}\n\\end{table*}\n')
