"""Layout-only revision with historical Git evidence for every replaced pin."""
from common import *
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ctx=launch('refine-presentation','scripts/v14/refine_presentation.py');stop()
commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
base=next(json.loads(l) for l in REGISTRY.read_text().splitlines() if json.loads(l)['run_id']=='v14_monday_build')
old={a['path']:a for a in base['artifacts']+base['metrics']};changed=[]
FIG=DOCS/'monday/figures'
def preserve(p):
 p=Path(p);assert sha(p)==old[str(p)]['sha256'];assert hashlib.sha256(subprocess.check_output(['git','show',commit+':'+str(p)])).hexdigest()==sha(p);changed.append(p)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':160})
# Move counts clear of uncertainty bars.
rr=list(csv.DictReader((FIG/'03_noop.csv').open()));fig,ax=plt.subplots(figsize=(9,4),constrained_layout=True)
x=np.arange(len(rr));y=np.array([float(r['copy_win_probability']) for r in rr]);lo=np.array([float(r['prob_ci_low']) for r in rr]);hi=np.array([float(r['prob_ci_high']) for r in rr]);ax.bar(x,y,color=['#0072B2']*4+['#D55E00']);ax.errorbar(x,y,yerr=[y-lo,hi-y],fmt='none',color='black',capsize=4);ax.axhline(.5,color='black',linestyle=':',alpha=.5);ax.set_xticks(x,[r['metric'] for r in rr]);ax.set_ylim(0,1.14);ax.set_ylabel('P(Copy beats SonicMaster)');ax.set_title('v5-64: no-op wins; 95% empirical source bootstrap CI')
for i,r in enumerate(rr):ax.text(i,hi[i]+.035,r['copy_wins']+'/64',ha='center',va='bottom')
p=FIG/'03_noop.png';preserve(p);fig.savefig(p,bbox_inches='tight');plt.close(fig)
# Draw finite deployable nondominated frontiers, not a significance boundary.
pars=list(csv.DictReader((FIG/'01_pareto.csv').open()));fig,axes=plt.subplots(3,5,figsize=(17,9),constrained_layout=True)
for row,ds in enumerate(['v5-64','v7b-F1-48','M3-pilot']):
 for col,metric in enumerate(['mel_ssim','mr_stft','lsd','si_sdr','fad_clap']):
  ax=axes[row,col];group=[r for r in pars if r['dataset']==ds and r['reference_metric']==metric]
  front=sorted([r for r in group if r['nondominated_deployable']=='True'],key=lambda r:float(r['reference_mean']))
  ax.plot([float(r['reference_mean']) for r in front],[float(r['pq_mean']) for r in front],'--',color='#222222',linewidth=1,alpha=.7)
  for r in group:
   x,y=float(r['reference_mean']),float(r['pq_mean']);oracle='oracle' in r['method'].lower();special=r['method'] in ['Copy','SonicMaster','M3_selected_OOF'];color={'Copy':'#0072B2','SonicMaster':'#D55E00','M3_selected_OOF':'#009E73'}.get(r['method'],'#999999')
   ax.scatter(x,y,c=color,marker='*' if oracle else 'o',s=45 if special or oracle else 13,alpha=.8,zorder=3)
   if special:ax.errorbar(x,y,xerr=[[max(0,x-float(r['reference_ci_low']))],[max(0,float(r['reference_ci_high'])-x)]],yerr=[[max(0,y-float(r['pq_ci_low']))],[max(0,float(r['pq_ci_high'])-y)]],color=color,alpha=.28,linewidth=.7)
  ax.set_title(ds+' / '+metric,fontsize=9);ax.set_xlabel('Reference mean '+('(higher better)' if metric in ['mel_ssim','si_sdr'] else '(lower better)'),fontsize=8);ax.set_ylabel('PQ (higher better)');ax.grid(alpha=.15)
fig.suptitle('Same 64 sources per panel; dashed = finite deployable mean frontier, not significance\nBlue: Copy | Orange: SonicMaster | Green: M3 | Stars: target-dependent bounds | FAD-CLAP: P13 FAIL',fontsize=12)
p=FIG/'01_pareto.png';preserve(p);fig.savefig(p,bbox_inches='tight');plt.close(fig)
# Spacing only, no numbers or conclusions change.
replacements={'ngưỡng0,10':'ngưỡng 0,10','CI95%':'CI 95%','trang2':'trang 2','trang3':'trang 3','trang4':'trang 4','trang5':'trang 5','trang6':'trang 6','Test83':'Test 83','test83':'test 83','Sweep48':'Sweep 48','HPO150':'HPO 150','hash948FLAC':'hash 948 FLAC','owner-token403':'owner-token 403','blob200':'blob 200','dự toán26,937':'dự toán 26,937','giới hạn14':'giới hạn 14','equivalence8/8':'equivalence 8/8','hơn5%':'hơn 5%','vượt1e-4':'vượt 1e-4','kiểm538':'kiểm 538','nguồn,8':'nguồn, 8','viên,0':'viên, 0','aajayagh22':'aajayagh 22','lquangnhtt1':'lquangnhtt 1','tổng23':'tổng 23','gate58':'gate 58','thử150':'thử 150','đạt18/21':'đạt 18/21','đạt13/21':'đạt 13/21','có32':'có 32','mới,22':'mới, 22','nguồn2024':'nguồn 2024','kiến36':'kiến 36','người×24clip':'người × 24 clip','gồm9':'gồm 9','Cùng64':'Cùng 64','F1:0/48':'F1: 0/48','M3:gain':'M3: gain','nhóm;32':'nhóm; 32','full ước tính26':'full ước tính 26','26,937h>14h':'26,937 h > 14 h','giữ23':'giữ 23'}
for name in ['BAO_CAO_THU_HAI.md','ONE_PAGE_SUMMARY.md']:
 p=DOCS/'monday'/name;preserve(p);s=p.read_text()
 for a,b in replacements.items():s=s.replace(a,b)
 p.write_text(s)
p=DOCS/'monday/FIGURE_MANIFEST.json';preserve(p);r=read(p)
for item in r['figures']:item['png']=artifact(item['png']['path'])
r['presentation_revision_utc']=now();r['historical_commit']=commit
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
record(ctx,'v14_monday_presentation_revision',changed,supersedes='v14_monday_build',supersede_reason='Only plot frontier/label visibility and prose spacing; all CSV/numeric sources unchanged; originals retained in Git.',superseded_artifacts=[{**old[str(p)],'historical_commit':commit} for p in changed])
print(json.dumps({'changed':len(changed),'historical_commit':commit,'numbers_changed':False}))
