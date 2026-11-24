"""Generate a Vietnamese manuscript scaffold and quantitative claims from registry artifacts."""
import csv,subprocess,time
from common import *
def main():
 ctx=launch('paper','scripts/v11/paper_bundle.py',600);paper=P('paper/v11');paper.mkdir(exist_ok=True)
 rows=[json.loads(l) for l in REG.read_text().splitlines()];known={a['path']:a['sha256'] for r in rows for a in r['metrics']+r['artifacts']}
 def get(p):assert sha(p)==known[str(p)];return read(p)
 h=get(OUT/'pilot-hpo.json');p1=get(OUT/'pilot-p1.json');fig=get(OUT/'figures-manifest.json');split=read(OUT/'split-final.json');best=h['best'];table=list(csv.DictReader((OUT/'figures/T2_pilot.csv').open()));prereg=read(OUT/'prereg-commit.json')
 refs=read(OUT/'literature-access.json')
 def escape(s):return str(s).replace('&',r'\&').replace('_',r'\_').replace('%',r'\%').replace('#',r'\#')
 bib=[]
 for r in refs:bib.append('@misc{'+r['id']+',\n title={'+r['title']+'},\n author={'+r['authors'].replace(';',' and')+'},\n year={'+str(r['year'])+'},\n howpublished={\\url{'+r['url']+'}},\n note={Access: '+r['access']+'}\n}')
 (paper/'refs.bib').write_text('\n\n'.join(bib)+'\n')
 tex=[r'\documentclass[11pt,a4paper]{article}',r'\usepackage[margin=23mm]{geometry}',r'\usepackage{fontspec}',r'\setmainfont{TeX Gyre Termes}',r'\setsansfont{TeX Gyre Heros}',r'\usepackage{graphicx,booktabs,longtable,hyperref}',r'\hypersetup{colorlinks=true,urlcolor=blue}',r'\title{Khi bộ trộn quay về đầu vào:\\Khung nghiên cứu tính hợp lệ của đánh giá phục hồi nhạc}',r'\author{Bản thảo nội bộ SC203}',r'\date{07-11-2026}',r'\begin{document}',r'\maketitle',r'\begin{abstract}',
 'Đây là khung bản thảo từ pilot thăm dò trên validation cũ, không phải kết luận paper. TODO-SỐ: kết quả tái lập R2 và held-out vẫn chưa có. Chúng tôi kiểm tra một bộ trộn thích ứng trên đầu ra SonicMaster đóng băng, đồng thời đặt copy-input làm đối chứng. Cổng headroom không đạt; phương án chọn trên validation quay về đầu vào. Các con số dưới đây được sinh tự động từ registry, không dùng để khẳng định chất lượng nghe.',r'\end{abstract}',
 r'\section{Động lực và đóng góp dự kiến}',
 'Phục hồi sinh có thể đổi độ trung thực và chất lượng cảm nhận theo các hướng khác nhau. Hiện tượng trong ảnh không tự động giải thích âm nhạc. Ba đóng góp dự kiến là quy trình đối soát có hash; phân tích no-op và headroom; kiểm độ ổn định của importance. Đóng góp phương pháp mới chưa được chứng minh.',
 r'\section{Công trình liên quan}',
 'SonicMaster là hệ thống phục hồi/mastering có điều khiển. Audiobox Aesthetics là predictor chất lượng; FAD có phụ thuộc embedding và cỡ mẫu. Adaptive remixing trong speech đã có prior art. Chúng tôi chỉ dùng các nguồn đã mở được, phần lớn ở mức abstract; chi tiết mức truy cập ở LIT REVIEW. Không tuyên bố đã đọc toàn bộ PDF.',
 r'\section{Phương pháp và thiết lập}',
 r'$y=x+\alpha(s-x)$ với đầu vào $x$ và đầu ra mô hình đóng băng $s$. ARM-G chọn một mức từ training fold; ARM-C dự đoán mức theo clip từ input/output. Target chỉ dùng tạo nhãn training và chấm validation. Không train lại SonicMaster. Hyperparameter selection dùng pooled OOF nên không là đánh giá test độc lập.',
 f'Pilot gồm {p1["n_sources"]} nguồn validation cũ, {h["n_trials"]} trial và 5 fold theo nguồn. Ngưỡng, search và seed đã commit trước pilot tại {prereg["commit_sha"][:12]}.',
 f'Cohort R2 giữ nguyên {split["cohort"]} nguồn. Split P chỉ ở mức metadata: {split["counts"]["train"]} train, {split["counts"]["val"]} val, {split["counts"]["test"]} test; {split["counts"]["quarantine_consumed"]} nguồn trùng test đã tiêu thụ bị cách ly. Đây là tái lập một phần trên cohort khóa, không phải full official test. Dùng phần official test để train ARM là DEVIATION. Không đọc/chấm test v11.',
 r'\section{Kết quả pilot và trạng thái tái lập}',
 f'G-P1 pilot: {p1["gate_pilot"]}; số metric tham chiếu vượt ngưỡng và CI là {len(p1["wins"])}. Chuyển hướng P-B. R2/R3/R4 chưa chạy trong v11 do quyền chưa mở; không có phán quyết tái lập mới.',
 f'Trial chọn trên validation là {best["number"]}. Đây là ARM-G với alpha bằng 0 trên toàn validation, tương đương copy-input. Chênh PQ so với SonicMaster là {best["pq_delta"]:.6f}. Không có cải thiện vượt copy-input.',
 r'\begin{center}\small\begin{tabular}{lrrrr}\toprule Metric & Copy & SonicMaster & Oracle & ARM OOF\\\midrule']
 for metric in ['mel_ssim','mr_stft','lsd','si_sdr','pq','fad_clap']:
  rr={r['method']:float(r['mean']) for r in table if r['metric']==metric};tex.append(escape(metric)+' & '+' & '.join(f'{rr[m]:.5f}' for m in ['Copy','SonicMaster','Oracle (target-dependent)','ARM selected OOF'])+r'\\')
 tex += [r'\bottomrule\end{tabular}\end{center}','Oracle có dùng target, không triển khai được ở inference. Bảng này là validation pilot; bảng held-out T2 vẫn NA.',r'\begin{center}',r'\includegraphics[width=\linewidth]{'+str(OUT/'figures/F2_comparison.png')+'}',r'\end{center}',r'\section{Ablation và thống kê}',
 'Ablation và đánh giá nhiều seed trên held-out chưa chạy trong nhánh pilot. Không trình bày p-value Holm/Wilcoxon hoặc hiệu ứng held-out giả. CI trong hình là pointwise bootstrap theo nguồn, chỉ thăm dò. Không dùng seed như nguồn độc lập.',
 r'\section{Hyperparameter importance}',
 'fANOVA và PED-ANOVA được tính cho trial ARM và sweep inference lịch sử. Báo biên độ so với ngưỡng, bootstrap trial, CV của surrogate và tương quan thứ hạng. Các tham số family/features không hoạt động trong ARM-G: importance gộp có confounding, không suy nhân quả hoặc giá trị tối ưu phổ quát.',
 r'\includegraphics[width=\linewidth]{'+str(OUT/'figures/F4_importance.png')+'}',r'\section{Tính hợp lệ của đánh giá}',
 'Copy-input là baseline bắt buộc để tránh gọi việc ít thay đổi là tiến bộ của mô hình. Không có FAD từng nguồn; ô NA ở ma trận không được thay bằng proxy. PQ không là đánh giá người nghe. COHORT DIAGNOSTIC mô tả thành phần dữ liệu, không giải thích nhân quả chênh lệch kết quả.',
 r'\includegraphics[width=\linewidth]{'+str(OUT/'figures/F1_blend.png')+'}',r'\section{Giới hạn và tái lập}',
 'Chưa có đánh giá người nghe, chưa có dữ liệu độc lập hoặc kết quả R2 mới. Pilot dùng sáu mức alpha cache, không oracle theo dải hoặc lưới dày. Chưa chứng minh novelty. Gói nghe A/B chỉ lưu local, không gửi ai. Repo chứa lệnh, script SHA lúc launch, tham số, registry append-only và claims ledger. Khung này chưa sẵn sàng gửi venue A/A*.',
 r'\section*{Nguồn đã mở}',r'\begin{enumerate}']
 for r in refs:tex += [r'\item '+escape(r['title'])+' ('+str(r['year'])+'). '+escape(r['authors'])+'. '+r'\url{'+r['url']+'}. '+escape(r['access'])+'.']
 tex += [r'\end{enumerate}',r'\end{document}']
 tex.insert(tex.index(r'\begin{document}'),r'\emergencystretch=3em')
 (paper/'main.tex').write_text('\n'.join(tex)+'\n')
 claims=[]
 for line,r in enumerate(rows,1):
  if r['run_id'] in ['pilot_p1','pilot_hpo_summary','figures_v11','independent_audit'] or r['run_id'].startswith('importance_'):
   claims.append({'claim':r['run_id'],'registry_line':line,'artifacts':r['metrics']+r['artifacts'],'status':'thăm dò validation; không held-out'})
 put(OUT/'claims.json',{'claims':claims,'metadata':[artifact(OUT/'split-final.json'),artifact(OUT/'prereg-commit.json')],'no_manual_quantitative_results':True})
 md=['# Claims ledger v11','','Các số trong bảng pilot và caption được sinh bởi scripts/v11/paper_bundle.py; không gõ tay. Claims định lượng không có bằng chứng không được đặt vào bản thảo.','',f'PREREG commit `{prereg["commit_sha"]}`; split `{sha(OUT/"split-final.json")}`.','', '| Claim / vùng bản thảo | Registry dòng | Bằng chứng + SHA256 | Trạng thái |','|---|---|---|---|']
 for r in claims:
  md.append('| '+r['claim']+' | '+str(r['registry_line'])+' | '+'; '.join('`'+a['path']+'` '+a['sha256'] for a in r['artifacts'])+' | '+r['status']+' |')
 md += ['','Metadata 474 / 247 / 82 / 83 / 62 và commit PREREG lấy split-final/prereg-commit (hash trong claims.json). Số trang, số thứ tự trial và fold là thông số thiết kế. Không có claim full reproduction, cải thiện held-out, SOTA hay đánh giá người nghe.']
 P('docs/v11/CLAIMS_LEDGER.md').write_text('\n'.join(md)+'\n')
 P('docs/v11/FIGURES.md').write_text('# Hình và bảng v11\n\nTất cả từ registry và file metric có hash; script tools/make_figures_v11.py. Phạm vi validation pilot.\n\n'+'\n'.join('- '+r['name']+': '+r['image']['path']+' SHA256 '+r['image']['sha256']+'; CSV '+r['source']['path']+' SHA256 '+r['source']['sha256'] for r in fig['figures'])+'\n\nT1 R2, T2 held-out, T3 ablation: NA có lý do; T2_pilot là bảng bổ sung validation, không thay T2 held-out. T4/T5 có CSV nguồn trong manifest. Gói nghe 24 cặp local, chưa nghe thử.\n')
 record(ctx,'paper_scaffold','stat',{'scope':'internal Vietnamese scaffold; no held-out claim'},[paper/'main.tex',paper/'refs.bib',OUT/'claims.json',P('docs/v11/CLAIMS_LEDGER.md')],parent='figures_v11')
if __name__=='__main__':main()
