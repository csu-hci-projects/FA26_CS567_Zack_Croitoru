"""Reconstructed descriptive analysis for paper Table 6."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parent
p=[p for p in json.loads((root.parent/'data/anonymized_study_data.json').read_text()) if not p['excluded']]
for label,group in [('Oversight',[x for x in p if x['oversight_enabled']]),('No oversight',[x for x in p if not x['oversight_enabled']]),('Overall',p)]:
    surveys=[x['final_survey'] for x in group]
    counts=Counter(x['bias_awareness'] for x in surveys)
    print(label, 'n=',len(group))
    for key in ('yes','no','unsure'):
        print(key,counts[key],f'{100*counts[key]/len(group):.1f}%')
    for key in ('trust_change','overall_difficulty'):
        q1,med,q3=np.percentile([x[key] for x in surveys],[25,50,75]); print(key,f'{med:g} ({q3-q1:g})')
print('Written feedback:')
for x in p:
    if x['final_survey']['bias_explanation'].strip(): print(x['final_survey']['bias_explanation'])
