"""Build traceable Monday tables/figures from immutable, registered results."""
from common import *
import csv, math, shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ctx=launch('monday-package','scripts/v14/build_monday.py');stop()
DEST=DOCS/'monday'; FIG=DEST/'figures';FIG.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':160})
meanspath=OUT/'m4/means.csv'; nooppath=OUT/'m4/noop-subgroups.csv'; fadpath=OUT/'fad-stability/summary.csv'; parpath=OUT/'m4/pareto.csv'
imp_path=Path('outputs/v11_20261107T134644Z/figures/F4_importance.csv')
ledgerpath=V8/'budget-ledger-accounts.jsonl'
def rows(path):return list(csv.DictReader(Path(path).open()))
means=rows(meanspath); noops=rows(nooppath); fads=rows(fadpath); pars=rows(parpath); imps=rows(imp_path)
checks=[];manifest=[];pins={};outputs=[]
reg=[json.loads(l) for name in ['registry/runs.jsonl','registry/v14-runs.jsonl'] for l in Path(name).read_text().splitlines() if l]
def source(path):
 path=Path(path); p=artifact(path); hits=[r['run_id'] for r in reg if any(a.get('path')==str(path) and a.get('sha256')==p['sha256'] for a in r.get('artifacts',[])+r.get('metrics',[]))]
 pins[str(path)]={**p,'registry_run_ids':hits};return p
for p in [meanspath,nooppath,fadpath,parpath,imp_path,ledgerpath,OUT/'ledger-plan.json',OUT/'independent-m4/result.json',OUT/'fad-stability/result.json',OUT/'literature/reviewed.json',OUT/'near-duplicates/report.json'] :source(p)
def value(path,selector,field,fmt='.4f'):
 table=rows(path);matches=[r for r in table if all(r[k]==v for k,v in selector.items())];assert len(matches)==1
 raw=matches[0][field];number=float(raw);text=format(number,fmt)
 checks.append(dict(kind='reported_value',source=source(path),selector=selector,field=field,source_value=raw,displayed=text,status='PASS' if text==format(float(raw),fmt) else 'FAIL'))
 return text

def mean(method,metric,field='mean',dataset='v5-64',fmt='.4f'):return value(meanspath,dict(dataset=dataset,method=method,metric=metric),field,fmt)
def noop(metric,field,fmt='.4f'):return value(nooppath,dict(dataset='v5-64',group='all',metric=metric),field,fmt)
def write(path,text):
 with Path(path).open('x') as f:f.write(text)
 outputs.append(Path(path))
def save(name,fig,data,parents,caption):
 path=FIG/(name+'.csv')
 with path.open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 fig.savefig(FIG/(name+'.png'),bbox_inches='tight');plt.close(fig)
 item=dict(name=name,csv=artifact(path),png=artifact(FIG/(name+'.png')),sources=[source(p) for p in parents],caption=caption)
 manifest.append(item);outputs.extend([path,FIG/(name+'.png')])

# 1: all reference axes and all panels, never pool the repeated 64-source cohort.
refs=['mel_ssim','mr_stft','lsd','si_sdr','fad_clap'];datasets=['v5-64','v7b-F1-48','M3-pilot']
fig,axes=plt.subplots(3,5,figsize=(17,9),constrained_layout=True)
for row,ds in enumerate(datasets):
 for col,metric in enumerate(refs):
  ax=axes[row,col]; group=[r for r in pars if r['dataset']==ds and r['reference_metric']==metric]
  for r in group:
   x,y=float(r['reference_mean']),float(r['pq_mean']); oracle='oracle' in r['method'].lower();special=r['method'] in ['Copy','SonicMaster','M3_selected_OOF']
   color={'Copy':'#0072B2','SonicMaster':'#D55E00','M3_selected_OOF':'#009E73'}.get(r['method'],'#999999')
   ax.scatter(x,y,c=color,marker='*' if oracle else 'o',s=45 if special or oracle else 13,alpha=.8)
   if special:ax.errorbar(x,y,xerr=[[max(0,x-float(r['reference_ci_low']))],[max(0,float(r['reference_ci_high'])-x)]],yerr=[[max(0,y-float(r['pq_ci_low']))],[max(0,float(r['pq_ci_high'])-y)]],color=color,alpha=.28,linewidth=.7)
  ax.set_title(ds+' / '+metric,fontsize=9);ax.set_xlabel('Reference mean '+('(higher better)' if metric in ['mel_ssim','si_sdr'] else '(lower better)'),fontsize=8);ax.set_ylabel('PQ (higher better)');ax.grid(alpha=.15)
fig.suptitle('Descriptive mean frontiers; each panel reuses the same 64 sources\nBlue: Copy | Orange: SonicMaster | Green: M3 | Stars: target-dependent bounds | FAD-CLAP: P13 FAIL',fontsize=12)
save('01_pareto',fig,pars,[parpath],'Raw mean frontier; pointwise source CI on highlighted methods, no confirmatory superiority. FAD-CLAP P13 FAIL; shared cohort, no pooling.')
# 2: fixed blend curve, separate axes preserve units.
blend=[r for r in means if r['dataset']=='v5-64' and r['method']!='Target_oracle']
alphas={'Copy':0,'alpha_0.25':.25,'alpha_0.5':.5,'alpha_0.75':.75,'SonicMaster':1,'alpha_1.25':1.25}
fig,axes=plt.subplots(2,3,figsize=(12,6),constrained_layout=True)
for ax,metric in zip(axes.flat,['mel_ssim','mr_stft','lsd','si_sdr','pq','fad_clap']):
 rr=sorted([r for r in blend if r['metric']==metric],key=lambda r:alphas[r['method']]);x=[alphas[r['method']] for r in rr];y=[float(r['mean']) for r in rr]
 ax.plot(x,y,'o-',color='#0072B2');ax.fill_between(x,[float(r['ci_low']) for r in rr],[float(r['ci_high']) for r in rr],alpha=.15);ax.set_title(metric+(' / P13 FAIL' if metric=='fad_clap' else ''));ax.set_xlabel('alpha: input + alpha * (model - input)');ax.grid(alpha=.2)
fig.suptitle('v5-64: fixed blends, 95% empirical source bootstrap intervals')
save('02_blend',fig,blend,[meanspath],'Fixed alpha grid, not new inference or a selected deployable improvement. FAD-CLAP P13 FAIL.')
# 3: raw wins + empirical CI, boundary degeneracy disclosed.
allnoops=[r for r in noops if r['group']=='all'];fig,ax=plt.subplots(figsize=(9,4),constrained_layout=True)
x=np.arange(len(allnoops));y=np.array([float(r['copy_win_probability']) for r in allnoops]);lo=np.array([float(r['prob_ci_low']) for r in allnoops]);hi=np.array([float(r['prob_ci_high']) for r in allnoops]);ax.bar(x,y,color=['#0072B2']*4+['#D55E00']);ax.errorbar(x,y,yerr=[y-lo,hi-y],fmt='none',color='black',capsize=4);ax.axhline(.5,color='black',linestyle=':',alpha=.5);ax.set_xticks(x,[r['metric'] for r in allnoops]);ax.set_ylim(0,1.12);ax.set_ylabel('P(Copy beats SonicMaster)');ax.set_title('v5-64: no-op wins; 95% empirical source bootstrap CI')
for i,r in enumerate(allnoops):ax.text(i,float(r['copy_win_probability'])+.055,r['copy_wins']+'/64',ha='center')
save('03_noop',fig,allnoops,[nooppath],'Bootstrap CI [1,1] at 64/64 is empirical degeneracy, not population certainty; PQ is not a listening score.')
# 4: inherited SonicMaster importance; no new fitting and no ARM trials mixed.
idata=[r for r in imps if r['scope']=='SonicMaster'];fig,axes=plt.subplots(2,3,figsize=(13,7),constrained_layout=True)
for ax,metric in zip(axes.flat,['mel_ssim','mr_stft','lsd','si_sdr','pq','fad_clap']):
 rr=[r for r in idata if r['metric']==metric];xx=np.arange(len(rr));a=np.array([float(r['fanova']) for r in rr]);b=[float(r['ped_anova']) for r in rr];ax.bar(xx-.18,a,.36,label='fANOVA proxy');ax.bar(xx+.18,b,.36,label='PED-ANOVA');ax.errorbar(xx-.18,a,yerr=[np.maximum(0,a-np.array([float(r['ci_low']) for r in rr])),np.maximum(0,np.array([float(r['ci_high']) for r in rr])-a)],fmt='none',color='black',linewidth=.6);ax.set_xticks(xx,[r['parameter'] for r in rr],rotation=30,ha='right',fontsize=8);ax.set_title(metric+(' / P13 FAIL' if metric=='fad_clap' else ''));ax.grid(axis='y',alpha=.15)
axes[0,0].legend(fontsize=8);fig.suptitle('F1 / SonicMaster: inherited v11 importance on 48 configurations\nSurrogate variance is not improvement or causality; methods use different scales')
save('04_importance',fig,idata,[imp_path],'Inherited v11 surrogate analysis, not a refit. Conditional/inactive parameters and surrogate quality limit interpretation. FAD-CLAP P13 FAIL.')
# 5: distribution-level sensitivity with second diagnostic embedding.
fig,axes=plt.subplots(1,2,figsize=(11,4),constrained_layout=True)
for ax,embedding in zip(axes,['CLAP','MFCC']):
 for method,c in [('Copy','#0072B2'),('SonicMaster','#D55E00')]:
  rr=[r for r in fads if r['embedding']==embedding and r['method']==method];x=[int(r['n']) for r in rr];y=[float(r['mean']) for r in rr]
  ax.plot(x,y,'o-',label=method,color=c);ax.fill_between(x,[float(r['ci_low']) for r in rr],[float(r['ci_high']) for r in rr],alpha=.15,color=c);ax.axhline(float(rr[0]['full_64']),color=c,linestyle=':',alpha=.7)
 ax.set_title('FAD-'+embedding+(' / P13 FAIL' if embedding=='CLAP' else ' / diagnostic only'));ax.set_xlabel('Bootstrap draws n (with replacement)');ax.set_ylabel('FAD, lower better');ax.legend();ax.grid(alpha=.2)
fig.suptitle('v5-64: 200 paired resamples per size; dotted = original 64-source statistic')
save('05_fad_stability',fig,fads,[fadpath],'Empirical sample-size sensitivity, not population-bias correction. MFCC is unvalidated diagnostic. CLAP P13 FAIL.')
# 6: ledger record order, timestamps are attribution times rather than actual GPU chronology.
entries=[json.loads(l) for l in ledgerpath.read_text().splitlines() if l];accounts=['aajayagh','lquangnhtt'];sums={a:0. for a in accounts};lrows=[]
for i,r in enumerate(entries,1):
 sums[r['account']]+=r['t4_hours'];lrows.append(dict(record_index=i,entry_id=r['entry_id'],recorded_utc=r['utc'],account=r['account'],t4_hours=r['t4_hours'],aajayagh_cumulative=sums[accounts[0]],lquangnhtt_cumulative=sums[accounts[1]],total=sum(sums.values())))
plan=read(OUT/'ledger-plan.json');assert abs(sum(sums.values())-plan['total_t4_hours'])<1e-10
fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
for a,c in zip(accounts,['#0072B2','#D55E00']):ax.step([r['record_index'] for r in lrows],[r[a+'_cumulative'] for r in lrows],where='post',label=a,color=c)
ax.step([r['record_index'] for r in lrows],[r['total'] for r in lrows],where='post',label='Total',color='black');ax.set_xlabel('Historical ledger record order (not GPU wall-clock timestamps)');ax.set_ylabel('Accumulated T4-hours');ax.legend();ax.grid(alpha=.2);ax.set_title('GPU ledger: no new GPU submission in v14')
save('06_gpu_ledger',fig,lrows,[ledgerpath,OUT/'ledger-plan.json'],'Historical attribution order only; true execution timestamps not reconstructed. Total matches account ledger, no new GPU.')

# Exhaustive subgroup table; small groups and pointwise intervals are not confirmatory.
metrics=['mel_ssim','mr_stft','lsd','si_sdr','pq'];groups=sorted(set(r['group'] for r in noops))
m4='# M4 - phân tích trên dữ liệu hiện có\n\n## Verified - Đã chạy\n\n'+f'{len(means)} dòng trung bình, {len(pars)} dòng frontier, {len(noops)} dòng nhóm. v5-64, v7b-F1-48 và M3-pilot dùng cùng 64 nguồn, được báo riêng; 48 là số cấu hình, không phải số nguồn. CI bootstrap nguồn 10.000 lần seed13007. Frontier raw mean không tương đương vượt gate Pareto đã khóa.\n\n'
m4+='Không dùng test83 hoặc test cũ để chọn. Oracle/target dùng target chỉ là cận trên; SI-SDR target tự so sánh không hữu hạn nên để trống, không đặt100 dB.\n\n## Toàn bộ nhóm, không chọn nhóm đẹp\n\nMỗi ô: số nguồn copy thắng / n; Δ có hướng dương là copy tốt hơn. CI đầy đủ ở CSV đã ghim; n<8 chỉ mô tả. Cụm group/specific có thể chồng nhau, không cộng thành n độc lập.\n\n|Nhóm|n|mel↑|MR↓|LSD↓|SI↑|PQ↑|\n|---|---:|---|---|---|---|---|\n'
for g in groups:
 rr=[next(r for r in noops if r['group']==g and r['metric']==m) for m in metrics];m4+='|'+g+'|'+rr[0]['n_sources']+'|'+'|'.join(f"{r['copy_wins']}/{r['n_sources']}; Δ={float(r['copy_favorable_delta']):.4f}" for r in rr)+'|\n'
m4+='''
SonicMaster có mean MR-STFT tốt hơn trong specific:comp, nhưng CI chênh lệch chứa zero; nhóm severity≥1 có ba nguồn, nên không gọi xác nhận. Các nhóm nhỏ clarity/mud/mic/vocal cũng có trục model tốt hơn; tất cả được hiển thị ở bảng. Nhóm punch có PQ model tốt hơn, không suy fidelity hoặc generalization. Nhãn severity dựa RMS(input-target)/RMS(target), độc lập về định nghĩa với metric nhưng cùng target nên không độc lập thống kê.

## FAD và kiểm độc lập

FAD-CLAP vẫn **P13 FAIL** do lệch embedding 0,000107280921027 > 0,0001. CLAP cache cho Copy tốt hơn, MFCC diagnostic cho SonicMaster tốt hơn; không lấy MFCC thay metric khóa hoặc gọi nó là predictor cảm nhận đã được xác nhận. FAD theo n={16,24,32,48,64}, 200 paired bootstrap/size là độ nhạy empirical có replacement, không sửa bias quần thể.

`fad-stability/result.json`: 200/4000 giá trị (5%) được tính lại bằng SciPy centered SVD, sai số tối đa 3,638e-11 <1e-7. `independent-m4/result.json`: 16/312 dòng mean metric paired (5,13%), 14/95 dòng no-op (14,74%), 4/63 dòng FAD (6,35%), gồm đầy đủ thống kê trong từng dòng chọn. Scalar math.fsum/percentile riêng đạt sai số tối đa1,777e-15; FAD tối đa6,662e-16. Không shared fitting, nhưng cùng input/cache/learned weights; chỉ kiểm phần thống kê, không chữa P13 hay xác thực perception. Coverage không phải 5% waveform mới; audit waveform/PQ kế thừa v12 được ghi riêng.

Bootstrap empirical của 64/64 thắng mel cho CI[1,1]; đó là suy biến do không có thất bại trong sample, không bảo đảm xác suất quần thể bằng1. Khi chỉ một nguồn trong nhóm, CI suy biến cũng không chứng minh chắc chắn.

## Assumed - Diễn giải còn cần kiểm

No-op thắng có thể do phần lớn input đã gần target, metric phạt biến đổi hợp lệ hoặc model làm sai nội dung. Bảng hiện tại không phân biệt nguyên nhân. Cần dữ liệu mới và [nghe thử](LISTENING_DESIGN.md). Không có người nghe, R2 đầy đủ hay method improvement trong v14. Mọi nhóm là exploratory; CI pointwise, không claim subgroup significance sau multiple testing.
'''
write(DOCS/'M4_REPORT.md',m4)

# Main report: six explicit reading pages; all displayed experiment values sourced.
table='|Chỉ số|Copy-input|SonicMaster|M3 OOF pilot|\n|---|---:|---:|---:|\n'
for m in metrics+['fad_clap']:
 table+='|'+m+(' **P13 FAIL**' if m=='fad_clap' else '')+'|'+mean('Copy',m)+'|'+mean('SonicMaster',m)+'|'+mean('M3_selected_OOF',m,dataset='M3-pilot')+'|\n'
noop_table='|Chỉ số|Copy thắng / nguồn|CI xác suất thắng|\n|---|---:|---|\n'
for m in metrics:noop_table+='|'+m+'|'+noop(m,'copy_wins','.0f')+'/64|['+noop(m,'prob_ci_low')+'; '+noop(m,'prob_ci_high')+']|\n'
report='''# SC203 - Báo cáo thứ Hai

## 1. Kết luận để thảo luận với TA

**Đã hoàn tất phần phân tích dữ liệu hiện có và gói báo cáo; chưa hoàn tất tái lập SonicMaster hay chứng minh phương pháp cải thiện.** Hướng chính nên là M4: kiểm độ tin cậy đánh giá. M3: điều khiển residual bảo toàn nội dung chỉ tiếp tục nếu có headroom và dữ liệu độc lập.

Mục tiêu ban đầu là phục hồi âm nhạc bằng mô hình mạnh, ghi đủ run/siêu tham số, phân tích importance, hướng tới paper có đóng góp và chứng minh khoảng cách cải thiện thực. Kết quả hiện có làm rõ một câu hỏi trước khi thêm mô hình: metric đang thưởng đầu vào giữ nguyên đến mức nào, và điều đó có phù hợp với người nghe?

**Verified:** validation có tín hiệu bất đồng giữa độ khớp reference và PQ; kiểm số học mới đạt; vẫn tồn tại lỗi embedding CLAP. **Assumed:** no-op reward phản ánh over-processing hoặc lệch metric. Chưa có nghe thử để phân biệt.

Phạm vi: v5-64, F1 và M3 dùng lại cùng 64 nguồn. Không gộp chúng thành nhiều cohort độc lập; kết quả HPO/OOF có selection bias. R2 nhắm “partial reproduction on the locked 474-source cohort”, hiện mới có device pilot. Test83 chưa chấm, chưa FROZEN_SELECTION.

Cách đọc: trang2 xem số; trang3 đọc giới hạn; trang4 xem blocker; trang5 chọn hướng; trang6 đối chiếu TA và quyết định. Các bảng, hình và nguồn SHA256 nằm trong QA_CHECK.json/FIGURE_MANIFEST.json đi kèm.

<!-- PAGEBREAK -->

## 2. Kết quả chính: fidelity và điểm cảm nhận chưa thống nhất

'''+table+'''
mel-SSIM, SI-SDR và PQ càng cao càng tốt; MR-STFT, LSD, FAD càng thấp càng tốt. PQ là predictor tự động, không phải điểm người nghe. FAD-CLAP **P13 FAIL**, chỉ trình bày có cờ, không dùng làm bằng chứng xác nhận.

Copy tốt hơn trên bốn chỉ số reference từng nguồn; CLAP cấp tập cũng theo hướng đó nhưng chưa qua kiểm embedding. SonicMaster có PQ cao hơn copy. M3 cải thiện nhiều trục so SonicMaster song vẫn kém copy ở các reference, và gain PQ so SonicMaster dưới ngưỡng0,10 đã khóa. Vì vậy chưa có cải thiện Pareto thực tiễn.

![Đường blend](figures/02_blend.png)

Hình: blend cố định, CI95% bootstrap nguồn; không phải inference mới. Oracle dùng target không là phương pháp có thể triển khai. Hình đầy đủ frontier ở figures/01_pareto.png tách từng panel dữ liệu.

<!-- PAGEBREAK -->

## 3. No-op reward và bằng chứng phủ định

'''+noop_table+'''
Đây là empirical bootstrap CI, không xác suất bảo đảm cho quần thể. 64/64 thắng mel tạo CI[1,1] suy biến; không diễn giải thành model luôn thua trên dữ liệu mới. FAD là cấp tập nên không đưa vào bảng xác suất từng nguồn.

F1 không tìm được cấu hình qua gate trong 48 cấu hình; M3 đã thử150 trial và không đạt gain PQ thực tiễn. Không kết luận mọi cấu hình khả dĩ đều thất bại. Importance giải thích biến thiên trong miền đã thử, không nói thay tham số đó sẽ cải thiện. Các nhóm suy giảm đều được báo trong M4_REPORT.md, gồm cả nhóm có lợi cho model và nhóm ít nguồn.

FAD đổi thứ hạng khi đổi CLAP sang MFCC. MFCC chỉ diagnostic; không đổi metric để chọn kết quả tốt. Độ nhạy theo n dùng resampling từ chính validation, chưa sửa bias dân số. Điều đáng kiểm tiếp là tính ổn định của lời kết luận, không chọn embedding sau khi xem số.

![Độ nhạy FAD](figures/05_fad_stability.png)

<!-- PAGEBREAK -->

## 4. Đã làm gì từ F1 đến v14, và điều gì còn bị chặn

|Giai đoạn|Bằng chứng đã có|Giới hạn|
|---|---|---|
|F1|Sweep48 cấu hình, blend và importance|Cùng validation; chưa có gain qua gate|
|v11-v12|ARM/M3 pilot, HPO150, seed/ablation, audit waveform/PQ, hash948FLAC|OOF không held-out; CLAP độc lập FAIL|
|v14|32 nguồn tài liệu mới; M4 nguồn-bootstrap; FAD hai embedding; kiểm thống kê độc lập; near-duplicate; gói trình bày|Không R2 đầy đủ, không nghe, không scoring test|

**R2 s1:** ref cũ owner-token403; ref mới upload blob200 nhưng tạo dataset TypeError, chưa được coi là verified. Intent đã dùng, không gửi lại. **s2:** account thứ hai chưa có đường input private hợp lệ. Không tự cấp quyền hoặc chuyển chủ sở hữu.

**R2-alt:** MPS lỗi float64; CPU pilot hai nguồn đạt tolerance đã khóa, dự toán26,937 giờ vượt giới hạn14 giờ. Không suy hai nguồn thành equivalence8/8, không full run. Thiếu R2 làm P1-full, lựa chọn cuối và test vẫn bị chặn.

**Kiểm mới:** 200/4000 giá trị FAD và hơn5% dòng M4 được đối chiếu độc lập, đạt phần số học. CLAP gốc chạy ba lần CPU tất định nhưng sai khác T4 vượt1e-4; nguyên nhân primitive chưa xác minh. Near-duplicate kiểm538 nguồn,8 ứng viên,0 cờ theo heuristic khóa; không chứng minh không còn mọi loại trùng.

**Compute:** aajayagh22,236672; lquangnhtt1,456868; tổng23,693540/60 T4-h, gate58. V14 không thêm GPU. Quota và quyền dataset là điều kiện riêng. Chi tiết receipt: REPRODUCTION_REPORT.md, CLAP_DIAGNOSIS.md và LEDGER_PLAN.md.

<!-- PAGEBREAK -->

## 5. Hai hướng mạnh nhất và cách kiểm

**M4 - đánh giá có đáng tin:** dùng copy-input, frontier fidelity/PQ, kiểm embedding và sample size, rồi đối chiếu người nghe trên clip mới. MusicPrefs/“Aligning Text-to-Music Evaluation” [V14-02] cho cách meta-evaluation; Close và cộng sự [V14-16] cảnh báo hallucination khi tối ưu metric; Agarwal và cộng sự [V14-27] hỗ trợ báo uncertainty đúng đơn vị. Khác biệt domain và novelty phải được kiểm, không lấy negative result làm đủ đóng góp.

**M3 - chỉ sửa phần hỏng:** gate residual theo vùng, giữ phần không suy giảm, chỉ mở sau oracle-band có headroom. RESTORE [V14-09], PASE [V14-03] và DDRM [V14-28] cung cấp cơ chế cần đối chiếu; chưa có bằng chứng chúng chuyển trực tiếp sang dataset và recipe này. Scalar pilot hiện không đủ để tiếp tục tuning vô hạn.

Rubric v14: M4 đạt18/21, M3 đạt13/21; đây là đánh giá hướng nghiên cứu, không phải kết quả thực nghiệm hay thay đổi selection khóa. Chi tiết sáu hướng và chi phí giả định ở DIRECTIONS_v14.md. Literature có32 nguồn mới,22 nguồn2024-2026, đọc chọn lọc toàn văn; không tuyên bố tìm hết công trình trích dẫn SonicMaster.

Nghe thử mới chỉ thiết kế: hidden reference, anchor, copy, model, blend, M3 nếu hợp lệ; nguồn ngoài cohort/pilot/test. Dự kiến36 người×24clip cần pilot phương sai và power sensitivity trước khóa N; không tự coi đủ power. Không tuyển người trong phiên này. Quy trình, form và điều kiện triển khai ở LISTENING_DESIGN.md.

<!-- PAGEBREAK -->

## 6. Đối chiếu TA, rủi ro và quyết định

|Tiêu chí|Mức hiện tại|Bằng chứng cần bổ sung|
|---|---|---|
|TA1: run và tham số trung gian|Có registry, hash, receipt cho phân tích; lịch sử lỗi giữ lại|R2 đầy đủ và registry mọi inference; local legacy registry còn giới hạn đóng gói|
|TA2: hyperparameter importance|Có phân tích và uncertainty, thấy instability|Không diễn giải importance là gain/nhân quả; bổ sung robustness ngoài miền|
|TA3: hướng paper hạng tốt|Có literature, hai story, roadmap|Novelty, dữ liệu độc lập, nghe; hạng/deadline venue chưa đủ kiểm cho kỳ tới|
|TA4: baseline mạnh và gap khả thi|SonicMaster/copy/target đã có; pilot âm minh bạch|Chưa chứng minh method improvement; cần model thứ hai và headroom xác nhận|

Rủi ro lớn nhất là dùng repeated validation như held-out, coi PQ là cảm nhận thật, hoặc bỏ qua CLAP FAIL. Các giới hạn này được giữ ở bảng và hình. Sửa điều kiện vận hành không tự sửa một kết luận khoa học.

Khuyến nghị TA: chốt M4 làm câu chuyện chính; để M3 sau gate; quyết định đường input private cho account thứ hai và người phụ trách nghe thử. Kế hoạch sáu tuần trong PAPER_ROADMAP.md có go/no-go và fallback; không coi dự toán là ngân sách đã chi.

Tài liệu đi kèm: ONE_PAGE_SUMMARY.md để gửi TA; SLIDES_OUTLINE.md gồm9 slide; M4_REPORT.md chứa tất cả nhóm; QA_CHECK.json liên kết số/CSV/hash; FIGURE_MANIFEST.json nối sáu hình với nguồn registry. Nguồn đầy đủ: LIT_REVIEW_v14.md; venue chính ISMIR kỳ tới, dự phòng ICASSP kỳ còn mở, deadline chưa xác minh. ICASSP2027 full-paper đã đóng, không dùng hạn journal làm hạn bài mới.

**Kết luận có thể bảo vệ:** hoàn tất báo cáo phần đã đo và các kiểm CPU; chưa hoàn tất tái lập hay chứng minh cải thiện chất lượng nghe.
'''
write(DEST/'BAO_CAO_THU_HAI.md',report)
summary='''# SC203 - Tóm tắt cho TA

**Đề xuất M4 (độ tin cậy đánh giá) làm hướng chính; M3 chỉ tiếp tục sau gate headroom.** Đã hoàn tất phân tích cache và gói báo cáo; tái lập đầy đủ còn bị chặn.

'''+table+'''
Cùng64 nguồn validation, không phải test độc lập. PQ là predictor; FAD-CLAP vẫn P13 FAIL. F1:0/48 cấu hình đủ điều kiện; M3:gain PQ thấp hơn ngưỡng0,10. Chưa có kết quả người nghe hoặc cải thiện Pareto được xác nhận.

**Đã thêm:** M4 bootstrap nguồn; kiểm thống kê độc lập đạt; FAD theo n và MFCC diagnostic; toàn bộ subgroup;32 nguồn tài liệu mới; thiết kế nghe và roadmap. Copy thắng nhiều reference chưa chứng minh nghe tốt hơn. MFCC đổi thứ hạng FAD chưa chứng minh CLAP sai về perception.

**Blocker:** Kaggle s1 lỗi quyền/tạo dataset; s2 thiếu đường input riêng. MPS float64 lỗi; CPU full ước tính26,937h>14h. Không rerun upload hay chấm test83. GPU giữ23,693540/60 T4-h.

**TA1:** audit/registry có, legacy caveat rõ. **TA2:** importance có nhưng chưa ổn định. **TA3:** story/nguồn có, chưa sẵn sàng submission. **TA4:** baseline có, gain thực chưa có.

**Cần quyết định:** giữ M4 chính; giải input private; chọn nguồn/người phụ trách nghe theo protocol trước tuyển. [Báo cáo](BAO_CAO_THU_HAI.md), [slide](SLIDES_OUTLINE.md), [QA](QA_CHECK.json), [roadmap](../PAPER_ROADMAP.md).
'''
write(DEST/'ONE_PAGE_SUMMARY.md',summary)
slides=[('Câu hỏi cần bảo vệ',['Phục hồi đúng tín hiệu và nghe tốt là hai trục.','Mục tiêu trước mắt: kiểm evaluation.','Chưa claim phương pháp cải thiện.'],'01_pareto','Nói rõ phạm vi validation; bắt đầu bằng câu hỏi, không trình bày như SOTA.'),('Dữ liệu và dấu vết',['Các panel dùng lại cùng nguồn.','F1 là cấu hình inference; M3 là pilot.','R2 chưa có output đầy đủ.'],'06_gpu_ledger','Phân biệt dữ liệu, số cấu hình và số seed; không cộng chúng thành cỡ mẫu.'),('Copy-input là baseline cần có',['Copy tốt hơn nhiều trục reference.','SonicMaster nhỉnh hơn PQ.','PQ không là đánh giá của người.'],'03_noop','CI empirical có thể suy biến khi mọi sample cùng chiều; không suy chắc chắn quần thể.'),('Blend và frontier',['Đường blend cho thấy tradeoff.','Oracle chỉ là cận dùng target.','Raw frontier không là significance.'],'02_blend','Đối chiếu gate khóa; kết quả âm không được sửa bằng đổi metric.'),('Importance không phải cải thiện',['Thừa kế phân tích F1, không fit lại.','Hai cách importance có thể khác thứ hạng.','Biên độ lớn có thể chỉ do làm xấu.'],'04_importance','Nêu surrogate quality, inactive parameters, và hạn chế nguyên nhân.'),('FAD và kiểm độc lập',['CLAP vẫn P13 FAIL.','MFCC là diagnostic khác thang.','Số học đạt không xác thực embedding.'],'05_fad_stability','Không chọn MFCC vì kết quả thuận lợi; không có FAD từng nguồn.'),('R2 và compute',['Mỗi route có receipt blocker.','CPU full vượt giới hạn khóa.','Không thêm GPU trong v14.'],'06_gpu_ledger','Trình bày đây là lịch sử ghi ledger, không timeline thời gian GPU chính xác.'),('Hai hướng tiếp theo',['M4: meta-evaluation có người nghe.','M3: gate theo vùng sau headroom.','Clip mới, protocol và power trước tuyển.'],'01_pareto','Nguồn: MusicPrefs, Close, RESTORE, PASE; novelty chưa được bảo đảm.'),('Quyết định với TA',['Chốt M4 chính và gate M3.','Giải quyền input của account thứ hai.','Chốt người phụ trách và nguồn nghe.'],'03_noop','Đưa ONE_PAGE_SUMMARY; không gọi completion của báo cáo là completion của tái lập.')]
s='# Dàn ý trình bày thứ Hai\n\nCác slide dùng hình thật trong figures/, số lấy từ báo cáo/QA. Dàn ý chưa phải slide deck được dựng.\n\n'
for i,(title,points,fig,note) in enumerate(slides,1):s+=f'## Slide {i}: {title}\n\n'+'\n'.join('- '+p for p in points)+f'\n\nHình: `figures/{fig}.png`\n\nLời dẫn: {note}\n\n'
write(DEST/'SLIDES_OUTLINE.md',s)

# Pin every numeric table and explicit protocol/source constants supporting narrative.
constants=[('old_validation_sources',64,OUT/'m4/summary.json','datasets.v5-64.sources'),('F1_configs',48,OUT/'m4/summary.json','datasets.v7b-F1-48.inference_configs'),('new_literature',32,OUT/'literature/reviewed.json','count'),('recent_literature',22,OUT/'literature/reviewed.json','recent_count'),('FAD_audited',200,OUT/'fad-stability/result.json','independent_values'),('FAD_total',4000,OUT/'fad-stability/result.json','replicate_values'),('T4_total',23.693539570463336,OUT/'ledger-plan.json','total_t4_hours')]
for name,expected,p,key in constants:
 obj=read(p)
 for k in key.split('.'):obj=obj[k]
 checks.append(dict(kind='narrative_constant',name=name,expected=expected,actual=obj,source=source(p),locator=key,status='PASS' if obj==expected else 'FAIL'))
# These are inherited/design facts rather than fresh computation; text and source hash are explicit.
for p in [DOCS/'PREREG_v14.md',Path('docs/v12/PREREG_v12.md'),DOCS/'CLAP_DIAGNOSIS.md',DOCS/'REPRODUCTION_REPORT.md',DOCS/'NEAR_DUPLICATES.md',DOCS/'LISTENING_DESIGN.md',DOCS/'DIRECTIONS_v14.md',Path('docs/v8/TA_EVIDENCE.md')]:source(p)
put(DEST/'FIGURE_MANIFEST.json',{'utc':now(),'figures':manifest,'scope':'registry-linked source tables; regenerated plots; no fitting or test scoring'})
outputs.append(DEST/'FIGURE_MANIFEST.json')
put(OUT/'monday-build-receipt.json',{'utc':now(),'outputs':[artifact(p) for p in outputs],'checks':checks,'source_pins':list(pins.values()),'numeric_scope':'Every plotted value appears in its exact CSV; primary report table values checked against source rows. Narrative design/history constants require final semantic audit, not fabricated automatic proof.','science_status':'not_complete_R2_or_listener_or_method_improvement'})
record(ctx,'v14_monday_build',outputs+[OUT/'monday-build-receipt.json'])
print(json.dumps({'figures':len(manifest),'outputs':len(outputs),'checks':len(checks),'checks_passed':sum(c['status']=='PASS' for c in checks)}))
