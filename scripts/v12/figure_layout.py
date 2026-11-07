"""Append a label-only FAD plot revision; preserve the original figure/CSV."""
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ctx=launch('figure_layout','scripts/v12/figure_layout.py',30)
source=OUT/'figures/F2b_fad.csv';rows=list(csv.DictReader(source.open()));dest=OUT/'figures-layout';dest.mkdir();fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
colors={'Copy':'#777777','SonicMaster':'#ce7c32','M3_selected_OOF':'#167553','PQ_feasible_oracle':'#7953a1'}
for r in rows:ax.scatter(float(r['reference_mean']),float(r['pq_mean']),label=r['method'].replace('_',' '),color=colors.get(r['method'],'#9aafc1'),marker='D' if r['nondominated']=='True' else 'o')
ax.set(xlabel='FAD-CLAP (lower better)',ylabel='PQ (higher better)',title='F2b | Set-level FAD, validation pilot only');ax.grid(alpha=.15);ax.legend(loc='center left',bbox_to_anchor=(1,0.5),fontsize=8);path=dest/'F2b_fad.png';fig.savefig(path,dpi=160,bbox_inches='tight');plt.close(fig)
put(OUT/'figure-layout-receipt.json',{'utc':now(),'reason':'original top-point labels overlap in contact-sheet review; switched to external legend','source':artifact(source),'original_retained':artifact(OUT/'figures/F2b_fad.png'),'replacement':artifact(path),'numeric_changes':False})
record(ctx,'figure_layout',{'change':'labels only','numeric_changes':False},[OUT/'figure-layout-receipt.json',path],kind='figure',parent='v12_figures')
