"""Reviewed source catalogue: metadata from retrieved sources, manual bounded notes."""
from common import *
ctx=launch('literature-review','scripts/v14/write_literature_review.py')
notes={
'2509.19831':([6,7],'§2/4/5: chuẩn hóa nhiều reward để giảm lệch về một predictor. Kết quả text-to-audio không chứng minh phục hồi giữ đúng waveform; M2 chỉ đáng thử khi có đa dạng output thật.'),
'2503.16669':([7,10],'§3/5/7: kiểm độ nhạy metric bằng suy giảm tổng hợp và đối chiếu MusicPrefs; MAD/MERT có ích trong TTM. Áp dụng cách thiết kế meta-evaluation, chưa thay metric khóa.'),
'2511.13300':([2,5],'§3/4/5: distillation biểu diễn WavLM và hai luồng giữ nội dung/âm sắc để giảm hallucination. Chỉ là căn cứ cơ chế cho nhạc; prior ngữ âm không chuyển miền trực tiếp.'),
'2506.16889':([3,7],'§3/5/6: tối ưu embedding tham chiếu lúc inference điều khiển mastering; alignment cao chưa bảo đảm sở thích/chất lượng khi tham chiếu kém. Cần tách restoration và style transfer.'),
'2609.02835':([3,10],'§4/5/6: thí nghiệm nghe phân tách lỗi grouping/loudness; khả năng chuyển mô hình full-mix sang subtask phụ thuộc mô hình, chỉ ba đoạn pop/rock. Mẫu tốt cho câu chuyện phân tích có giới hạn.'),
'2608.05506':([3,5],'§3/7: ghép stem tuần tự bằng latent flow; chưa bằng SOTA ở tonal balance/style trên full mixing. Không coi thứ tự/gating tự động cải thiện mọi chỉ số.'),
'2608.05442':([3,6],'§2/5/6: diffusion sinh effect embedding rồi giải mã thành tham số DSP; điều khiển reference và hiệu ứng tường minh. Cơ chế giảm sửa waveform ngoài ý muốn là giả thuyết cho hướng mới.'),
'2505.04457':([2,6],'§2/3.6/4: frozen USM với adapter và vocoder cho speech đa ngữ; code/checkpoint không phát hành. Có căn cứ cho adapter tiết kiệm, chưa có đường tái lập tức thời cho SonicMaster.'),
'2609.28683':([1,2,5],'§2/4: sáu stem tách hiss/click/residual và phần cao tần sinh riêng để người dùng điều khiển. Có trích SonicMaster trong toàn văn; không cùng dataset/protocol nên không so trực tiếp số.'),
'2407.08889':([3,5],'§2/5/6: differentiable mixing console, controller và loss phong cách; ràng buộc DSP tạo điều khiển diễn giải được. Đầu vào multitrack khác stereo restoration, không chuyển kết quả chất lượng.'),
'2506.19085':([7,10],'§IV/V/VI: khảo sát sở thích và benchmark metric cho nhạc sinh; encoder CLAP huấn luyện nhạc có ích trong phạm vi đó. Kết luận validity phải gắn corpus/nhiệm vụ và người nghe.'),
'2411.12719':([8,10],'§6/7: reference-matching bias và hướng dẫn đánh giá mơ hồ ảnh hưởng MUSHRA TTS; các biến thể được kiểm trên Hindi/Tamil. Giữ hidden reference cho restoration, viết rõ trục đánh giá và kiểm bias riêng.'),
'2506.00950':([8,7],'§4/5: sàng lọc người nghe và thiết kế thủ tục giúp crowdsourced MUSHRA lặp lại; ranking và mức điểm tuyệt đối khác nhau theo nền tảng. Không suy số người tối thiểu chung cho nhạc.'),
'2405.16475':([4,5],'§6/7 và kết quả: tradeoff uncertainty–perception liên quan hallucination trong inverse problem ảnh; phụ thuộc định nghĩa entropy/divergence. Không phải định lý áp nguyên dạng cho mel-SSIM/PQ.'),
'2409.03179':([4,6],'Discussion/Conclusion: tối ưu Bayesian đa mục tiêu thay trọng số loss cho super-resolution. Chỉ chuyển cách xem frontier hữu hạn; không chuyển ngưỡng ảnh sang audio.'),
'2403.11732':([5,7],'Conclusion và phần thí nghiệm: tối ưu predictor không tham chiếu có thể tạo artifact để tăng điểm, trong khi người nghe/metric intrusive phát hiện. Cần trục fidelity và nghe độc lập với reward.'),
'2601.20800':([9,10],'Results/Conclusion: biến chỉ hoạt động có điều kiện có thể nhận importance sai do leakage của gating. Hợp trực tiếp cảnh báo các hyperparameter inactive của M3; không đổi importance hồi tố.'),
'2506.03164':([6],'Results/Conclusion: tìm noise trajectory ở mỗi bước SDE cải thiện reward cho ảnh nhưng tăng compute. SonicMaster đã tất định với recipe hiện tại; muốn thử phải khóa cơ chế tạo đa dạng mới trước.'),
'2509.19219':([8],'§3/Conclusion: MUSHRA–1S nhạy với miền chất lượng cao hơn ACR trong speech; chọn anchor/reference ảnh hưởng độ nhạy. Sáu hoặc mười lăm phản hồi trong nguồn là kết quả riêng, không phải power guarantee cho ta.'),
'2509.07521':([2,5],'Results/Conclusion: target matching và backbone âm thanh giữ đường chuyển có điều kiện, đánh giá chất lượng lẫn SI-SDR. Cần huấn luyện mới; không phải adapter có thể cắm ngay.'),
'2511.22688':([6,4],'§1/3.1: flow-map lookahead đưa reward cuối đường về quá trình lấy mẫu; demo MNIST/image. Hữu ích phân biệt reward ở endpoint và reward surrogate, chưa chứng minh giữ fidelity audio.'),
'2610.29093':([1,3,7],'Conclusion/Limitations: agent điều khiển effect plan và critic; chính tác giả nêu một mix tham chiếu không bao quát mọi mix hợp lệ, metric còn giới hạn. Có trích SonicMaster; cập nhật novelty cho steering/mastering.'),
'2304.10255':([9],'Conclusion và thiết kế local HPI: PED-ANOVA đo importance trong vùng tốt; global importance có thể đánh lạc hướng. Importance là phụ thuộc miền tìm kiếm, không quan hệ nhân quả.'),
'2309.07314':([2],'Conclusion: AudioSR phục hồi bandwidth cho nhiều loại audio; nghe thử và tính tổng quát là hai phần đánh giá riêng. Không suy sửa được clipping/dynamics của SonicMaster.'),
'2109.13731':([2,5],'Conclusion/reproducibility: analysis–synthesis với neural vocoder xử lý nhiều suy giảm speech; mở rộng nhạc là công việc tương lai trong nguồn. Không dùng như bằng chứng universal-music.'),
'1709.06560':([9,10],'Discussion: seed, hyperparameter và implementation làm thay đổi kết luận RL; cần uncertainty/significance và disclosure. Chuyển nguyên tắc minh bạch, không chuyển cỡ mẫu giữa task.'),
'2108.13264':([9,10],'Discussion: điểm ước lượng và protocol không ổn định làm sai kết luận; cố định seed không giải quyết variability của thuật toán. Phân biệt bootstrap nguồn với inference/training seed.'),
'2201.11793':([4,5],'Conclusion: diffusion prior giải inverse problem tuyến tính thông qua posterior sampling. Hữu ích cho data consistency khi operator biết; SonicMaster suy giảm hỗn hợp không đáp ứng giả định sẵn.'),
'2303.01469':([6],'Mô hình/phụ lục consistency distillation: rút quá trình sinh nhiều bước thành ánh xạ nhất quán; cần học/distillation. Không đổi steps khóa để giả làm tốc độ tương đương.'),
'2308.05734':([2,6],'Conclusion: audio representation thống nhất hỗ trợ generation speech/music/sound và in-context. Generation phổ quát không đồng nghĩa restoration fidelity phổ quát.'),
'fanova':([9],'Abstract và Conclusion: tích phân biên của random forest lượng hóa hiệu ứng chính/tương tác trong miền hyperparameter. Cần surrogate đủ tốt; không gọi partial dependence gần đúng là exact fANOVA.'),
'demsar':([9],'Abstract và §1–3: so sánh paired nhiều dataset, Wilcoxon/Friedman và kiểm đa so sánh. Đơn vị dataset trong bài không phải nhiều seed; ở đây bootstrap theo source và Holm theo family khóa.')}
index={r['id']:r for r in read(OUT/'literature/fulltext/index.json')['sources']}
meta={r['id']:r for r in read(OUT/'literature/metadata/index.json')['sources']}
review=[]
for ident,(topics,note) in notes.items():
 r=index[ident];assert r['status']=='fulltext_retrieved'
 if ident in meta:
  m=meta[ident]['meta'];year=int(m['citation_date'][0][:4]);authors='; '.join(m.get('citation_author',[]));title=m['citation_title'][0];venue='arXiv; venue chưa kiểm riêng'
 else:
  year,title,authors,venue={'fanova':(2014,'An Efficient Approach for Assessing Hyperparameter Importance','Frank Hutter; Holger Hoos; Kevin Leyton-Brown','ICML/PMLR32'),'demsar':(2006,'Statistical Comparisons of Classifiers over Multiple Data Sets','Janez Demšar','JMLR7')}[ident]
 if ident=='2503.16669':venue='ISMIR2025; official program đã mở'
 if ident=='2506.19085':venue='ICASSP2025; ghi trong toàn văn'
 if ident=='2506.00950':venue='Interspeech2025; ISCA archive'
 raw=Path(r['local_text']).read_text()
 occurrences=[m.start() for m in re.finditer('SonicMaster',raw)]
 review.append({'id':ident,'title':title,'authors':authors,'year':year,'venue':venue,'url':r['url'],'format':r['format'],'read_scope':note.split(':')[0],'note_vi':note,'topics':topics,'source_receipt':artifact(OUT/'literature/fulltext'/(ident+'.json')),'metadata_receipt':artifact(OUT/'literature/metadata'/(ident+'.json')) if ident in meta else None,'fulltext_sha256':r['text_sha256'],'SonicMaster_mentions':len(occurrences)})
text='# Tổng quan tài liệu v14\n\n## Verified — Đã xác minh\n\n'+f'Đã mở toàn văn và đọc có chọn lọc phần ghi cho **{len(review)} nguồn** ngoài N1–N10 của v12; **{sum(2024<=r["year"]<=2026 for r in review)} nguồn năm2024–2026** theo năm preprint. Không tuyên bố đọc mọi trang/chứng minh. Metadata/receipt có hash; bản toàn văn giữ local-only, không phát hành lại. Số bài không phải số kết quả thực nghiệm của dự án.\n\n'
for i,r in enumerate(review,1):
 text+=f'### V14-{i:02} — {r["title"]}\n\n{r["authors"]}; {r["year"]}; {r["venue"]}. [Toàn văn]({r["url"]}). Chủ đề {", ".join(map(str,r["topics"]))}.\n\n{r["note_vi"]}\n\n'
text+='''## Mười chủ đề và quyết định

| Chủ đề | Nguồn | Áp dụng / không áp dụng |
|---|---|---|
|1 SonicMaster và công trình sau|RESTORE; Agentic Music Post-Production|Áp dụng cập nhật novelty steering/restoration; không khẳng định tìm hết bài trích dẫn.|
|2 All-in-one|Miipher-2; VoiceFixer; AudioSR; RESTORE|Áp dụng thiết kế phân tách nội dung/suy giảm; speech và bandwidth không thay benchmark nhạc hiện tại.|
|3 Mixing/mastering|Diff-MST; ITO-Master; Diff2Mix|Áp dụng phân biệt style preference với khôi phục target duy nhất.|
|4 Perception–distortion|Looks Too Good; MOBOSR; DDRM|Áp dụng báo frontier hai trục; không suy định lý ảnh cho cặp metric của ta.|
|5 Over-processing|PASE; Hallucination metric-driven; RESTORE|Áp dụng copy-input, kiểm vùng tốt và fidelity; mechanism chưa được chứng minh trong dữ liệu ta.|
|6 Frozen model|SCORE; Miipher-2; Consistency Models; Noise Trajectory|Áp dụng làm giả thuyết vòng sau; không phát GPU khi chưa có diversity/memory gate.|
|7 Metric validity|MusicPrefs/MAD; Benchmarking Music; ITO-Master|Áp dụng M4 chính và nghe; không đổi metric khóa sau khi xem số.|
|8 Listening|Crowdsourcing MUSHRA; Rethinking MUSHRA; MUSHRA–1S|Áp dụng screening, hướng dẫn, anchor và sensitivity analysis; không tuyên bố n nghe chung đủ power.|
|9 HPO/statistics|fANOVA; PED-ANOVA; conditional PED; Demšar; Henderson; Agarwal|Áp dụng uncertainty theo đơn vị phù hợp, inactive parameters và multiple comparisons.|
|10 Evaluation/negative evidence|Aligning TTM; Benchmarking Music; Statistical Precipice; Subtask Mixing|Áp dụng câu chuyện có kiểm soát, phạm vi và failure conditions; kết quả âm không tự đủ novelty.|

## Assumed — Chưa xác minh
Semantic Scholar citation API đã trả429 trong phiên trước; giữ nhánh dừng, không retry và không nói đã quét exhaustive forward/backward. Tìm kiếm web và kiểm bibliography toàn văn chỉ là bổ sung có giới hạn. RESTORE và Agentic được kiểm có nhắc SonicMaster; sự nhắc đến không tự chứng minh sao chép hay quan hệ ưu tiên.

Đã loại arXiv2306.14874 vì là ANYmal Parkour, khác đề tài; hai URL khác không tải được được giữ receipt, không tính nguồn. Metadata arXiv2608.05506 tách tên Yun-Ning/Hung bất thường, giữ metadata nguyên bản; tên đầy đủ cần đối chiếu PDF trước bibliography xuất bản. CORE/deadline chưa kiểm không tự điền. Nguồn v12 N1–N10 giữ riêng, không cộng lại vào số mới.
'''
with (DOCS/'LIT_REVIEW_v14.md').open('x') as f:f.write(text)
put(OUT/'literature/reviewed.json',{'utc':now(),'count':len(review),'recent_count':sum(2024<=r['year']<=2026 for r in review),'sources':review,'excluded':['2306.14874','2404.17821','webmushra'],'review_scope':'selected methods/results/discussion/conclusions; not all pages','new_relative_to_v12_N1_N10':True})
record(ctx,'v14_literature_review',[DOCS/'LIT_REVIEW_v14.md',OUT/'literature/reviewed.json'])
