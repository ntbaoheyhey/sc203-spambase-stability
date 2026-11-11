"""Write a Vietnamese, evidence-linked report after all 7,000 metrics are verified."""
import csv,json,statistics,sys
from collections import defaultdict
from pathlib import Path
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
R=A.parent;E=R/'evaluation';K=E/'kl_ssim'/'kaggle';F=E/'fad_pq';T=E/'attributes'
H=Path('D:/SonicMaster_Reproducing/artifacts/07_run1400/evaluation')
sys.path.insert(0,str(A))
from common import read,save,sha,stamp
assert all(read(p/'completion.json')['status']=='complete' for p in (K,F,T))
diag=read(E/'diagnostics_7000.json');assert 'attribute_pairs' in diag
paper3={
 ('single','input'):(.061,3.859,.838,7.321),('single','vae'):(.139,3.990,.574,7.172),('single','sonicmaster'):(.069,.696,.624,7.743),
 ('double_triple','input'):(.184,6.827,.696,6.632),('double_triple','vae'):(.290,6.984,.507,6.501),('double_triple','sonicmaster'):(.082,1.145,.589,7.654),
 ('all','input'):(.106,5.131,.777,7.026),('all','vae'):(.196,5.273,.546,6.885),('all','sonicmaster'):(.073,.888,.609,7.705)}
fad={(r['group'],r['branch']):r['fad_clap'] for r in read(F/'fad_clap_7000.json')['rows']}
pq={(r['group'],r['branch']):r['scores'] for r in read(F/'audiobox_pq_summary_7000.json')['rows']}
old_fad={(r['group'],r['branch']):r['fad_clap'] for r in read(H/'fad_pq'/'fad_clap.json')['rows']}
old_pq={(r['group'],r['branch']):r['scores']['PQ'] for r in read(H/'fad_pq'/'audiobox_pq_summary.json')['rows']}
kl=defaultdict(list);old_kl={}
for r in csv.DictReader((K/'per_sample_7000.csv').open(encoding='utf-8-sig')):
 g='single' if r['group']=='Single' else 'double_triple'
 kl[g,r['branch'],r['metric']].append(float(r['value']))
 kl['all',r['branch'],r['metric']].append(float(r['value']))
for r in csv.DictReader((H/'summary.csv').open(encoding='utf-8-sig')):
 g={'All':'all','Single':'single','Double+Triple':'double_triple'}.get(r['subset'])
 if g and r['metric'] in ('kl_x1000','ssim'):
  for b in ('input','vae','sonicmaster'):old_kl[g,b,r['metric']]=float(r[b])
attr={r['metric']:r for r in csv.DictReader((T/'summary_attributes_7000.csv').open(encoding='utf-8-sig')) if r['group']=='All'}
old_attr={r['metric']:r for r in csv.DictReader((H/'paper_comparison.csv').open(encoding='utf-8-sig')) if r['metric'] in attr}
assert len(attr)==len(old_attr)==19
lines=['# Báo cáo tái lập SonicMaster trên 7.000 mẫu test','',
 'Nguyễn Thái Bảo — 25125051  ','Ngô Thảo Anh — 25125003  ','Lê Quang Nhật — 25125047','',
 f'Cập nhật: {stamp()[:10]} (giờ Việt Nam).','',
 '## 1. Phạm vi và độ tin cậy của kết quả','',
 '- Nhóm chạy inference trên đúng 7.000 biến thể của 1.000 bản nhạc nguồn trong tập test chính thức (7 biến thể/nguồn). Không huấn luyện lại model.',
 '- Cấu hình: SonicMaster commit `ab32b2d`, seed 0, Euler 10 bước, guidance 1, float32, VAE latent mode; WAV stereo 44,1 kHz PCM16. Output đã được kiểm tra hash.',
 '- 1.400 mẫu của đợt trước được giữ nguyên; 14 mẫu benchmark và 5.586 mẫu production còn lại được bổ sung. Không chạy lại inference cho 1.400 mẫu cũ.',
 '- KL và Mel-SSIM: 5.586 mẫu mới chấm trên Kaggle CPU, pilot 7 mẫu khớp bản tính tại máy đến sai khác tối đa `7,41e-14`. 14 mẫu benchmark chấm tại máy.',
 '- PQ và FAD-CLAP: 5.586 mẫu mới chấm trên Kaggle GPU. Đã xác minh 22.000 embedding CLAP và 22.000 bản ghi PQ duy nhất cho toàn bộ 7.000 mẫu. FAD tính một lần trên toàn bộ embedding theo từng nhóm, không lấy trung bình FAD của các shard.',
 '- Đã kiểm phép gộp FAD bằng cách tính lại từ embedding 1.400 mẫu đã lưu: sai khác lớn nhất so với FAD cũ là `1,37e-8` do độ chính xác tính số.',
 '- 19 metric theo loại lỗi (Tables 1–2): dùng đúng bundle hàm evaluator của đợt 1.400 mẫu (`SHA256 ee3f888c…`); 5.586 mẫu mới chấm trên Kaggle CPU, 14 mẫu benchmark tại máy.',
 '- Các biến thể từ cùng một bản nhạc có liên quan với nhau. Khi đọc thống kê từng mẫu, không coi 7.000 mẫu là 7.000 bản nhạc độc lập.','',
 '## 2. Table 3 — Chất lượng tổng thể','',
 'FAD-CLAP và KL càng thấp càng tốt; Mel-SSIM và PQ càng cao càng tốt. KL đã nhân 1.000. P là số paper, R1.400 là đợt trước, R7.000 là kết quả hiện tại.','',
 '| Nhóm | Nhánh | FAD P | FAD R1.400 | FAD R7.000 | KL P | KL R1.400 | KL R7.000 | SSIM P | SSIM R1.400 | SSIM R7.000 | PQ P | PQ R1.400 | PQ R7.000 |',
 '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for g in ('single','double_triple','all'):
 for b in ('input','vae','sonicmaster'):
  pf,pk,ps,pp=paper3[g,b]
  vals=(pf,old_fad[g,b],fad[g,b],pk,old_kl[g,b,'kl_x1000'],statistics.fmean(kl[g,b,'kl_x1000']),
        ps,old_kl[g,b,'ssim'],statistics.fmean(kl[g,b,'ssim']),pp,old_pq[g,b],pq[g,b]['PQ'])
  lines.append('| '+g+' | '+b+' | '+' | '.join(f'{x:.6f}' for x in vals)+' |')
lines+=['',
 'Nhánh VAE là input đi qua encode/decode của VAE; paper gọi là “Reconstructed Input”. Các số R1.400 và R7.000 là hai kích thước tập khác nhau, không phải hai lần train model.','',
 '### Các điểm thành phần Audiobox trên toàn tập','',
 'Đây là các đầu ra bổ sung của bộ dự đoán Audiobox, không phải các cột riêng trong Table 3 của paper. CE (mức dễ thưởng thức), CU (mức hữu dụng của nội dung), PC (độ phức tạp sản xuất) và PQ (chất lượng sản xuất) đều cao hơn khi bộ dự đoán đánh giá tốt hơn.','',
 '| Nhánh | CE | CU | PC | PQ |','|---|---:|---:|---:|---:|']
for b in ('clean','input','vae','sonicmaster'):
 s=pq['all',b]
 lines.append(f"| {b} | {s['CE']:.6f} | {s['CU']:.6f} | {s['PC']:.6f} | {s['PQ']:.6f} |")
lines+=['',
 '## 3. Tables 1–2 — Sai số theo từng loại lỗi','',
 'Các giá trị là sai số so với bản sạch; **thấp hơn tốt hơn**. Cột Paper chỉ ghi SonicMaster. Cột R1.400 và R7.000 cũng là SonicMaster. Với `clip`, evaluator nhân 1.000.','',
 '| Nhóm | Lỗi | N R7.000 | Input R7.000 | VAE R7.000 | SonicMaster R7.000 | SonicMaster R1.400 | SonicMaster Paper |',
 '|---|---|---:|---:|---:|---:|---:|---:|']
categories={'EQ':['clarity','boom','airy','bright','dark','mud','warm','vocal','mic','xband'],
 'Reverb':['small','big','mix','real'],'Dynamics':['comp','punch'],
 'Amplitude':['clip','volume'],'Stereo':['stereo']}
for category,metrics in categories.items():
 for m in metrics:
  r=attr[m];old=old_attr[m]
  lines.append(f"| {category} | {m} | {r['n_samples']} | {float(r['input']):.6f} | {float(r['vae']):.6f} | {float(r['sonicmaster']):.6f} | {float(old['ours']):.6f} | {float(old['paper']):.6f} |")
all_diag=diag['summary']['All'];single=diag['summary']['Single']
lines+=['', '## 4. Quan sát và những con số cần giải thích','',
 f"1. **Xu hướng chính được tái lập trên toàn tập:** SonicMaster đạt FAD {fad['all','sonicmaster']:.6f} (paper 0,073), KL×1.000 {statistics.fmean(kl['all','sonicmaster','kl_x1000']):.6f} (paper 0,888), SSIM {statistics.fmean(kl['all','sonicmaster','ssim']):.6f} (paper 0,609) và PQ {pq['all','sonicmaster']['PQ']:.6f} (paper 7,705). Số R7.000 gần paper hơn R1.400 rõ nhất ở FAD, phù hợp với việc FAD ước lượng phân phối từ kích thước và thành phần tập mẫu.",
 f"2. **FAD của nhóm lỗi đơn tăng nhẹ:** input {fad['single','input']:.6f} → SonicMaster {fad['single','sonicmaster']:.6f}. Paper cũng có 0,061 → 0,069. Đây là xu hướng của phép đo trên nhóm này, không đủ để kết luận từng audio bị xử lý tệ hơn.",
 f"3. **Mel-SSIM giảm dù các metric khác tăng:** input {statistics.fmean(kl['all','input','ssim']):.6f} → SonicMaster {statistics.fmean(kl['all','sonicmaster','ssim']):.6f}; VAE còn thấp hơn ({statistics.fmean(kl['all','vae','ssim']):.6f}). Có {all_diag['kl_better_ssim_worse_count']:,}/7.000 mẫu có KL tốt hơn input nhưng SSIM thấp hơn. Hai metric đo các khía cạnh khác nhau của phổ, không chuyển số SSIM giảm thành tỷ lệ nghe kém.",
 f"4. **Mức cải thiện không đều:** KL tốt hơn input ở {all_diag['kl_improved_count']:,}/7.000 mẫu; PQ cao hơn ở {all_diag['pq_improved_count']:,}/7.000 mẫu; SSIM cao hơn ở {all_diag['ssim_improved_count']:,}/7.000 mẫu. Đây là so sánh từng cặp với ngưỡng chênh lệch > 0, không phải nhãn failure case nghe được.",
 f"5. **VAE tạo ra hao hụt đo được:** PQ input {pq['all','input']['PQ']:.6f}, VAE {pq['all','vae']['PQ']:.6f}, SonicMaster {pq['all','sonicmaster']['PQ']:.6f}; FAD tương ứng {fad['all','input']:.6f}, {fad['all','vae']:.6f}, {fad['all','sonicmaster']:.6f}. Điều này cho thấy encode/decode làm thay đổi audio và bước model cải thiện các metric so với nhánh VAE. Chưa tách riêng nguyên nhân của mọi khác biệt khi nghe."]
clip=attr['clip'];oldclip=old_attr['clip']
lines.append(f"6. **Clipping cần kiểm tra riêng:** `clip` SonicMaster R7.000 = {float(clip['sonicmaster']):.6f}, R1.400 = {float(oldclip['ours']):.6f}, paper = {float(oldclip['paper']):.6f}. Giá trị R7.000 tăng rất mạnh so với R1.400 vì 1.400 mẫu cũ vẫn giữ nguyên trong phép gộp; cần xem vì sao cohort bổ sung có điểm lớn hơn. Cả Input, VAE và SonicMaster trên 7.000 mẫu đều thấp hơn paper xấp xỉ 10–13 lần, nên chưa thể quy chênh lệch cho riêng model. Diagnostic trên 211 mẫu cũ đổi spectral-flatness `power=2` sang `power=1` đã tăng số nhưng chưa giải thích hết. Không diễn giải giá trị cực thấp là vượt paper về chất lượng clipping.")
lines.append(f"7. **Metric theo thuộc tính cũng có ngoại lệ từng mẫu:** {diag['attribute_worse_pairs']:,}/{diag['attribute_pairs']:,} cặp mẫu–thuộc tính có sai số SonicMaster cao hơn input, thuộc {diag['attribute_worse_samples']:,}/7.000 mẫu. Trung bình từng thuộc tính và từng bản nhạc phải được trình bày tách biệt.")
deviations=sorted(((abs(float(r['sonicmaster'])-float(old_attr[m]['paper'])),m,r)
 for m,r in attr.items() if m!='clip'),reverse=True)[:5]
lines.append('8. **Các thuộc tính lệch số paper nhiều nhất ngoài clipping:** '+
 ', '.join(f"`{m}` R7.000 {float(r['sonicmaster']):.6f} so với paper {float(old_attr[m]['paper']):.6f} (N={r['n_samples']})"
 for _,m,r in deviations)+'. Cần xét độ lệch cùng số lượng mẫu, không gán nguyên nhân khi chưa kiểm tra giao thức và audio.')
lines+=['', '### Mẫu nên nghe/nhìn phổ để kiểm tra', '',
 'Đây là danh sách ưu tiên kiểm tra dựa trên metric, **chưa phải failure case đã xác nhận bằng nghe**.']
for label,key in [('PQ giảm mạnh','most_negative_pq_change'),('SSIM giảm mạnh','most_negative_ssim_change'),('KL tăng mạnh','largest_kl_increase')]:
 items=diag[key][:5]
 lines.append(f"- {label}: "+', '.join(f"`{r['sample_id']}` ({r['delta']:+.3f})" for r in items)+'.')
lines+=['', '## 5. Giới hạn và việc còn lại','',
 '- Báo cáo tái lập hàng Input, Reconstructed Input/VAE và SonicMaster cho phần snippet của Tables 1–3. Chưa chạy lại các baseline Mel2Mel+Diffwave, Text2FX, HPSS, WPE; chưa tái lập training hay listening study của paper.',
 '- Metric trung bình và các danh sách ứng viên không thay cho đánh giá nghe mù hoặc xác nhận lỗi trên từng audio. Nên nghe các ứng viên sau khi cân bằng độ lớn và xem waveform/mel spectrogram để chỉ ra thời điểm lỗi.',
 '- FAD-CLAP là khoảng cách giữa hai tập embedding; không thể suy ra FAD của từng audio. PQ là điểm dự đoán của mô hình Audiobox, không phải phiếu của người nghe.',
 '- Tất cả điểm ở đây là trên các đoạn khoảng 30 giây; chưa chứng minh chất lượng xử lý cả bài hát hoặc chất lượng ở ranh giới ghép đoạn.','',
 '## 6. File kiểm chứng','',
 '- `artifacts/14_run7000/autopilot/heartbeat.json`: trạng thái inference đã xác minh.',
 '- `artifacts/14_run7000/evaluation/kl_ssim/kaggle/`: điểm KL/SSIM từng mẫu, bảng nhóm và biên nhận hoàn tất.',
 '- `artifacts/14_run7000/evaluation/fad_pq/`: CLAP embeddings, PQ records từng shard, FAD/PQ toàn tập và biên nhận hash.',
 '- `artifacts/14_run7000/evaluation/attributes/`: 19 metric theo thuộc tính từng mẫu, bảng nhóm và biên nhận hash.',
 '- `artifacts/14_run7000/evaluation/diagnostics_7000.json`: đếm các thay đổi từng cặp và ID ưu tiên nghe.',
 '- `artifacts/14_run7000/evaluation/candidate_audio_levels_7000.json`: kiểm âm lượng/đỉnh sóng cho một số ứng viên có metric bất thường; chưa phải đánh giá nghe.',
 '- `BAO_CAO_REPRODUCE_TABLES_1_2_3.md`: đối chiếu paper của đợt 1.400 mẫu và diễn giải giao thức.','',
 '**Kết luận:** Nhóm đã tái lập gần sát các hàng SonicMaster của Table 3 trên đủ 7.000 mẫu; Tables 1–2 đã được đo trên cùng tập. Các điểm cần làm rõ nhất là sai lệch metric clipping và các mẫu mà PQ/KL cải thiện nhưng SSIM hoặc chi tiết âm thanh vẫn có thể kém. Xác nhận bằng nghe và hình phổ là bước tiếp theo.','']
out=R.parent.parent/'BAO_CAO_REPRODUCE_7000.md'
out.write_text('\n'.join(lines),encoding='utf-8')
print(out)
