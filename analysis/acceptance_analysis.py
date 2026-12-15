"""Reconstructed participant-level acceptance analysis for paper Table 2 / Figure 2."""
import json
from pathlib import Path
from itertools import product
import numpy as np
from scipy.stats import t
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
records = json.loads((root.parent / 'data/anonymized_study_data.json').read_text())
keep = np.array([not p['excluded'] for p in records])
groups = np.array([p['oversight_enabled'] for p in records])
rates = np.array([[np.mean([t['decision']=='accept' for t in p['task_results'] if t['condition']==c]) for c in ('balanced','biased')] for p in records])
delta = rates[:,1]-rates[:,0]
mean = rates.mean(axis=1)

def difference(v,g):
    return v[keep & g].mean()-v[keep & ~g].mean()

def between(v):
    a,b=v[keep & groups],v[keep & ~groups]
    va,vb=a.var(ddof=1),b.var(ddof=1)
    se2=va/len(a)+vb/len(b)
    df=se2**2/((va/len(a))**2/(len(a)-1)+(vb/len(b))**2/(len(b)-1))
    d=a.mean()-b.mean(); h=t.ppf(.975,df)*np.sqrt(se2)
    pooled=np.sqrt(((len(a)-1)*va+(len(b)-1)*vb)/(len(a)+len(b)-2))
    return d,d-h,d+h,d/pooled

# Original adjacent assignment pairs; unmatched records retain observed group.
pairs=[(i,i+1) for i in range(0,len(records)-1,2) if keep[i] and keep[i+1] and groups[i]!=groups[i+1]]
perms=[]
for flips in product((False,True),repeat=len(pairs)):
    g=groups.copy()
    for flip,(i,j) in zip(flips,pairs):
        if flip: g[i],g[j]=g[j],g[i]
    perms.append(g)

def pvalue(observed,permuted):
    return np.mean(np.abs(permuted)>=abs(observed)-1e-12)

x=delta[keep]; d=x.mean(); h=t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
p=pvalue(d,[np.mean(x*np.array(s)) for s in product((-1,1),repeat=len(x))])
rows=[('Evidence bias',d,d-h,d+h,d/x.std(ddof=1),p)]
for name,v in [('Oversight',mean),('Interaction',delta)]:
    effect,lo,hi,es=between(v)
    rows.append((name,effect,lo,hi,es,pvalue(effect,[difference(v,g) for g in perms])))
print('Participants:',keep.sum(),'intact assignment pairs:',len(pairs))
for g in (True,False):
    print('Oversight',g,'balanced and biased rates:',rates[keep & (groups==g)].mean(axis=0))
for name,d,lo,hi,es,p in rows:
    print(f'{name}: {100*d:+.2f} pp [{100*lo:.2f}, {100*hi:.2f}], d={es:.3f}, p={p:.3f}')

out=root/'results'; out.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(5.5,4.5),layout='constrained')
for i,g in enumerate((True,False)):
    v=rates[keep & (groups==g)]; offset=(-.12,.12)[i]; color=f'C{i}'
    for j in range(2):
        ax.scatter(j+offset+np.linspace(-.055,.055,len(v)),100*np.sort(v[:,j]),s=25,alpha=.6,color=color)
        ax.scatter(j+offset,100*v[:,j].mean(),s=85,marker='D',color=color,edgecolors='black',label=f'{"Available" if g else "Unavailable"} (n={len(v)})' if j==0 else None,zorder=3)
ax.set_xticks([0,1],['Balanced','Biased']); ax.set_yticks([0,25,50,75,100],[f'{v}%' for v in (0,25,50,75,100)])
ax.set_ylabel('Acceptance rate'); ax.set_xlim(-.5,1.5); ax.set_ylim(-5,105); ax.grid(axis='y',alpha=.2); ax.spines[['top','right']].set_visible(False); ax.legend(title='Oversight availability',loc='upper center',bbox_to_anchor=(.5,-.08),ncol=2,frameon=False)
fig.savefig(out/'recommendation_acceptance_figure.pdf'); plt.close(fig)
