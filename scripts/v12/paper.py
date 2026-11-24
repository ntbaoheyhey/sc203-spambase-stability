"""Generate internal manuscript and quantitative claim ledger from verified outputs."""
from common import *
import re

def main():
 ctx=launch('P7_paper','scripts/v12/paper.py',300);out=P('paper/v12');out.mkdir(parents=True,exist_ok=True)
 means=list(csv.DictReader((OUT/'m4-means.csv').open()));stats=list(csv.DictReader((OUT/'pilot-statistics.csv').open()));h=read(OUT/'pilot-hpo.json');analysis=read(OUT/'analysis-summary.json');ab=read(OUT/'ablation-summary.json');imp=read(OUT/'importance-summary.json');claims=[]
 def value(method,metric):
  r=next(r for r in means if r['method']==method and r['metric']==metric);v=float(r['mean']);claims.append({'claim_id':f'mean_{method}_{metric}','value':v,'locator':{'method':method,'metric':metric,'column':'mean'},'evidence':artifact(OUT/'m4-means.csv'),'scope':'pilot64 validation OOF, not test'});return f'{v:.5f}'
 metrics=['mel_ssim','mr_stft','lsd','si_sdr','pq','fad_clap'];methods=['Copy','SonicMaster','PQ_feasible_oracle','M3_selected_OOF'];table=[]
 for m in metrics:table.append(m.replace('_',r'\_')+' & '+' & '.join(value(k,m) for k in methods)+r'\\')
 statlines=[]
 for r in stats:
  comp=r['comparison'].replace('M3_seed_mean_vs_','');m=r['metric'];label=m.replace('_',chr(92)+'_');statlines.append(f"{comp} / {label} & {float(r['favorable_delta']):+.4f} & [{float(r['ci_low']):+.4f}, {float(r['ci_high']):+.4f}] & {float(r['holm_p']):.4g}"+r'\\')
  claims.append({'claim_id':'stat_'+comp+'_'+m,'values':{k:float(r[k]) for k in ['favorable_delta','ci_low','ci_high','holm_p']},'evidence':artifact(OUT/'pilot-statistics.csv'),'locator':{'comparison':r['comparison'],'metric':m},'scope':'post-selection pilot, descriptive p-values'})
 for name,v,evidence in [('trial_count',h['n_trials'],'pilot-hpo.json'),('source_count',analysis['sources'],'analysis-summary.json'),('seed_count',analysis['final_seeds'],'analysis-summary.json'),('bootstrap',analysis['bootstrap_sources'],'analysis-summary.json'),('ablation_run_count',len(ab['runs']),'ablation-summary.json')]:claims.append({'claim_id':name,'value':v,'evidence':artifact(OUT/evidence),'scope':'run accounting'})
 delta=next(r for r in stats if r['comparison']=='M3_seed_mean_vs_SonicMaster' and r['metric']=='pq');d=float(delta['favorable_delta']);n=h['n_trials'];na=', '.join(r['ablation'] for r in ab['not_applicable']);na=na.replace('_',r'\_')
 figures=str(OUT/'figures')
 tex=r'''\documentclass[10pt,a4paper]{article}
\usepackage[margin=22mm]{geometry}
\usepackage{fontspec,graphicx,booktabs,hyperref,float}
\setmainfont{Times New Roman}\setsansfont{Arial}
\hypersetup{colorlinks=true,urlcolor=blue}\emergencystretch=3em
\title{Biên quan sát fidelity--PQ trong phục hồi nhạc:\\pilot có đối chứng copy-input và ràng buộc chất lượng}
\author{SC203 -- bản thảo nội bộ, chưa gửi}\date{07-11-2026}
\begin{document}\maketitle
\begin{abstract}
Chúng tôi phân tích một pilot trên 64 nguồn validation cũ của SonicMaster, không phải test độc lập. Bộ trộn scalar với mặt nạ PQ đạt cổng khả thi nhưng chưa đạt tiêu chí cải thiện Pareto đã khóa. Các kết quả được trình bày như bằng chứng thăm dò về đánh giá, không phải xác nhận phương pháp mới. R2 trên cohort 474 chưa chạy: metadata private trả403 và dự toán vượt cổng quota riêng. Không suy lỗi hạ tầng thành kết luận không tái lập khoa học.
\end{abstract}
\section{Câu hỏi và thiết lập}
Mục tiêu là kiểm tra lợi ích đồng thời về fidelity và perceptual predictor, thay vì tối ưu một metric rồi gọi là phục hồi tốt hơn. Copy-input là đối chứng bắt buộc; oracle sử dụng target chỉ là cận quan sát. L2 mở10 công trình mới có toàn văn,7 từ2024--2026; bảng nguồn và giới hạn truy cập trong LIT REVIEW v12. M4 phân tích được chọn chính, M3 là thử nghiệm thứ hai; chưa có căn cứ chạy LoRA hoặc best-of-N.
Khóa v11 giữ split247/82/83 theo nguồn,62 consumed cách ly. PREREG v12 commit\texttt{d81e0a0} trước mọi đọc R2. Pilot dùng64 validation riêng,5fold cố định; test83 và test128 cũ không được chấm. R2 nếu mở lại vẫn đủ474nguồn, không reweight. Phạm vi dự kiến là tái lập một phần, không full official test. Dùng một phần official test để học phương pháp là DEVIATION.
\section{ARM với mặt nạ PQ}
$y=x+\alpha(s-x)$, $\alpha\in\{0,.25,.5,.75,1,1.25\}$. ARM-G chọn scalar theo mean rank tham chiếu của training fold rồi chiếu tới mức gần nhất có PQ ít nhất bằng PQ của SonicMaster trừ0.10. ARM-C dùng GBM/MLP với features input/output, target chỉ tạo nhãn training. PQ ứng viên có sẵn trong cache; triển khai thật phải trả chi phí tính predictor trên ứng viên. Không train hoặc suy luận SonicMaster mới. TPE chạy @TRIALS@ trial; chọn trial@BEST@ (G), nên family/CLAP của trial này không hoạt động. 10 seed của G cho cùng phép tính không tạo10 mẫu dữ liệu độc lập.
\begin{center}\small\begin{tabular}{lrrrr}\toprule
Metric & Copy & SonicMaster & PQ oracle & M3 OOF\\\midrule
@TABLE@
\bottomrule\end{tabular}\end{center}
Bảng là trung bình pilot; CI theo nguồn ở CSV và hình. Oracle có dùng target. PQ không phải số đo người nghe; FAD chỉ định nghĩa theo tập. SI-SDR của target so chính nó là vô hạn, không dùng giá trị cap làm điểm perfect thật.
\clearpage
\section{Pareto và thống kê thăm dò}
\includegraphics[width=\linewidth]{@FIG@/F2_pareto.png}
Diamond chỉ điểm không bị trội trên trung bình quan sát, không chứng minh biên lý thuyết hay significance. CI10,000 bootstrap ghép cặp theo nguồn và seed; Wilcoxon trên trung bình mỗi nguồn, Holm trên10so sánh. Dấu dương trong bảng luôn là chiều tốt hơn. HPO và chấm đều dùng OOF pilot nên p-value chỉ mô tả sau chọn.
\begin{center}\small\begin{tabular}{llrr}\toprule So với / metric & $\Delta$ thuận & CI95\% & Holm $p$\\\midrule
@STATS@
\bottomrule\end{tabular}\end{center}
Mức tăng PQ so SonicMaster là @DELTA@, chưa vượt ngưỡng0.10. Tiêu chí phải thắng có ý nghĩa trên ít nhất một metric tham chiếu và PQ, đồng thời không kém quá ngưỡng trên các trục, so với cảCopy vàSonicMaster. Pilot không đạt; held-out chưa chấm nên không tuyên bố có cải thiện.
\clearpage
\section{Metric thưởng no-op và phân bố can thiệp}
\includegraphics[width=\linewidth]{@FIG@/F1_blend.png}
\includegraphics[width=.72\linewidth]{@FIG@/F3_alpha.png}
No-op có thể đạt fidelity cao hơn nhưng PQ thấp hơn. Điều này gợi ý cần đánh giá nhiều trục; nó không chứng minh predictor sai hoặc mô hình sinh thất bại trên mọi nguồn. COHORT DIAGNOSTIC chỉ mô tả thành phần, chưa là giải thích nguyên nhân. Lưới scalar hữu hạn không thay oracle theo dải; G-P1-full trên329 nguồn và band4/8/16 vẫnNA vì chưaR2.
\clearpage
\section{Importance và ablation}
\includegraphics[width=\linewidth]{@FIG@/F4_importance.png}
fANOVA dùng128 cây,depth16; PED-ANOVA quantile0.25;200bootstrap trial. Min/max,ngưỡng,CV$R^2$,tương quan hạng,top3interaction vàmarginaltop2 đều trong JSON. Tham số inactive ởG có confounding; importance không là tác động nhân quả.48cấu hình inferenceSonicMaster tái dùng từv11, không inference mới.
Ablation áp dụng: bỏPQ,mel-onlylabel,randomalpha; mỗi loại5seed. Những factor không hoạt động (@NA@) ghiNA thay vì dựng hiệu ứng. Seed stability và delta/CI có CSV riêng; chênh dưới ngưỡng thực tiễn không gọi có thông tin. M3 có10seed thăm dò; chưa có đánh giá test độc lập hoặc final configuration freeze.
\includegraphics[width=.70\linewidth]{@FIG@/F5_correlations.png}
\clearpage
\section{Kiểm chứng, giới hạn và bước tiếp}
\includegraphics[width=\linewidth]{@FIG@/F6_spectra.png}
Registry append-only ghi mọi trial/default/fold/seed/script SHA. Kiểm độc lập dùng tổng scalar, covarianceFAD soGram, percentile độc lập, Holm vàfrontier scalar, FFT Welch tự dựng choF6. Không gọi đây là rescore độc lập toàn bộ Audiobox/CLAP. Hash wrapper compile v11 ban đầu còn thiếu; compile mới cóattestation không phục hồi lịch sử. H9 dừng toàn bộ remote sau403; khôngupload/GPU mới.
Bản thảo chưa sẵn sàngA/A*: chưa kết quảR2,held-out,nghe thử hoặc novelty đã kiểm. Gói24cặpA/B chỉ localQA, chưa gửi ai. Thiết kế tương lai dự kiến24người/24clip độc lập theoblock, cầnpoweranalysis vàconsent trước tuyển; ngân sách chỉ dự toán. Chưa đọc đủ PDF tiêu chuẩnITU1534, không tuyên bố tuân thủMUSHRA. Không publish/merge hoặc tuning sau test.
\section*{Nguồn và căn cứ}
\begin{enumerate}
\item SonicMaster (2025), Melechovsky, Mehrish, Herremans. \url{https://arxiv.org/html/2508.03448v1}.
\item Blau and Michaeli (2018), The Perception-Distortion Tradeoff. \url{https://arxiv.org/pdf/1711.06077}. Định lý không tự động áp cho cặpPQ/mel.
\item Lemercier và cộng sự (2024), Diffusion Models for Audio Restoration. \url{https://arxiv.org/html/2402.09821v2}.
\item Moliner và cộng sự, A Diffusion-based Generative Equalizer for Music Restoration. \url{https://arxiv.org/html/2403.18636v2}.
\item DiTSE (2025). \url{https://arxiv.org/html/2504.09381v2}.
\item Audiobox Aesthetics (2025). \url{https://arxiv.org/html/2502.05139v1}. Predictor không thay nghe thử.
\item Adapting FAD for Generative Music Evaluation. \url{https://arxiv.org/html/2311.01616v2}. Cỡ mẫu/embedding ảnh hưởng đánh giá.
\item Hu và cộng sự (2021), LoRA. \url{https://arxiv.org/pdf/2106.09685}. Chưa kiểm memorySonicMasterT4.
\item ITU-R BS.1534-3, metadata đã mở, PDFtimeout. \url{https://www.itu.int/rec/R-REC-BS.1534/en}.
\end{enumerate}
\end{document}
'''
 for k,v in {'@TRIALS@':str(n),'@BEST@':str(h['best']['number']),'@TABLE@':'\n'.join(table),'@STATS@':'\n'.join(statlines),'@DELTA@':f'{d:+.6f}','@FIG@':figures,'@NA@':na}.items():tex=tex.replace(k,v)
 (out/'main.tex').write_text(tex)
 put(OUT/'claims.json',{'utc':now(),'quantitative_claims':claims,'design_and_gate_sources':[artifact('docs/v12/PREREG_v12.md'),artifact('docs/v12/LIT_REVIEW_v12.md'),artifact(OUT/'remote-reconcile.json'),artifact(OUT/'ablation-summary.json'),artifact(OUT/'importance-summary.json')],'scope':'internal pilot manuscript only'})
 lines=['# Claims ledger v12','', 'Mọi số thực nghiệm trong bảng được sinh từ CSV; đơn vị là nguồn, không seed. Thiết kế/ngưỡng lấy nguyên PREREG. Nguồn literature không phải số đo run.','', '| Claim | Value / locator | Evidence SHA256 |','|---|---|---|']
 for r in claims:lines.append('|'+r['claim_id']+'|'+json.dumps(r.get('value',r.get('values')),ensure_ascii=False)+'|'+r['evidence']['sha256']+'|')
 lines+=['','File nguồn và locator đầy đủ: '+str(OUT/'claims.json')+'.','Không claim cải thiện, full reproduction, nhân quả hoặc kết quả nghe thử. COHORT_DIAGNOSTIC mô tả.']
 P('docs/v12/CLAIMS_LEDGER.md').write_text('\n'.join(lines)+'\n');record(ctx,'paper',{'numbers_generated':True,'scope':'pilot only'},[out/'main.tex',OUT/'claims.json','docs/v12/CLAIMS_LEDGER.md'],parent='v12_figures');print('PAPER SOURCE GENERATED',len(claims),'claims',flush=True)
if __name__=='__main__':main()
