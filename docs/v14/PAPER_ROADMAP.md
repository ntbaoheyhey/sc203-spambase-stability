# Lộ trình paper - kế hoạch, chưa viết bài

## Verified - Điểm xuất phát

Phân tích hiện tại là validation thăm dò; chưa R2 đầy đủ, chưa đánh giá test độc lập hoặc nghe thử. [DIRECTIONS](DIRECTIONS_v14.md) chọn M4 và M3; [LIT_REVIEW](LIT_REVIEW_v14.md) giới hạn novelty. Gói thứ Hai mô tả kết quả thật, không phải bản thảo submission.

## Assumed - Hai câu chuyện và bằng chứng bắt buộc

**A. “When doing nothing scores better: auditing music restoration evaluation”.** Ba đóng góp dự kiến: baseline no-op cùng frontier hai trục; audit metric/thiết bị/cỡ mẫu tái lập; meta-evaluation với người nghe trên nguồn mới. Claim cần chứng minh là thứ hạng reference có thể bất đồng có hệ thống với preference trong những loại suy giảm xác định, không phải “metric reference sai”. Cần ít nhất hai mô hình và hai dataset độc lập, nghe mới ngoài toàn bộ cohort, prereg trước thu thập, CI chênh lệch preference hoặc tương quan ngoài zero sau Holm. Phân tích âm vẫn báo nếu không có bất đồng lặp lại; fallback là audit kỹ thuật có phạm vi, không claim tổng quát.

Outline: câu hỏi và phạm vi; related work; dataset/identity/splits; no-op và kiểm metric; Pareto/subgroups; listening meta-evaluation; sensitivity/limitations. Hình/bảng: flow dữ liệu, frontier, no-op theo suy giảm, FAD theo n/embedding, người-nghe-vs-metric, lỗi tái lập và compute. `paper/v14/main.tex` chỉ outline và TODO-NUMBER.

**B. “Conservative residual control for music restoration”.** Ba đóng góp dự kiến: gate local có bypass/data consistency; chứng minh headroom trước học; audit Pareto và ablation có nghe. Claim phương pháp chỉ hợp lệ nếu tốt hơn cả copy và SonicMaster trên ít nhất một reference độc lập **và PQ**, không tệ quá practical threshold trên trục khác, CI có hướng và Holm p<0,05 theo PREREG_v12; FAD chỉ phụ. Ngưỡng khóa: mel 0,02; MR 0,05; LSD 0,5; SI-SDR 1 dB; PQ 0,10. Cần R2, oracle-band, train/val riêng, freeze trước test, seed/ablation khóa. Không dùng scalar pilot thất bại để đổi ngưỡng. Outline: headroom; gate; training/constraints; comparison; ablation; listening; failure cases. Hình/bảng: mask và bypass, oracle gap, frontier, OOD, ablation, chi phí. Fallback sang A nếu headroom/gate không đạt.

## Kế hoạch sáu tuần, có thể kéo tới tám tuần

Dự toán T4-h có margin, chưa là quota mới được duyệt. Ledger hiện 23,693540/60; phần tới gate58 khoảng34,306460. Reset aajayagh ghi ở receipt quota v14 là 14/11/2026 00:00Z; cần đọc quota mới trước mỗi submission, reset không xóa ledger tích lũy của chiến dịch.

| Tuần | Việc và gate | GPU dự kiến aajayagh / lquangnhtt | CPU / con người | Fallback |
|---|---|---|---|---|
|1|Giải quyền/ref và hash của cả hai shard. Chỉ full khi cohort đủ; quyết định CLAP bằng amendment prospective, không nới gate cũ.|3,5 / 3,5 T4-h R2|4-8 CPU-h; 4-8 giờ chuẩn bị|Nếu dataset không verified, tiếp tục A local và công khai không R2.|
|2|Oracle-band train+val; kiểm gate P1-full. Lập cohort mới cho nghe, audit ID/giấy phép. Khóa baseline thứ hai nếu có code/checkpoint hợp lệ.|0 / 4 T4-h tối đa|8-16 CPU-h; 8-12 giờ chuẩn bị|Không headroom thì dừng M3, không thêm HPO.|
|3|M3 chỉ nếu P1 đạt; đầy đủ seed và ablation theo prereg, chưa test. Pilot variance người nghe sau duyệt.|4 / 4 T4-h tối đa|8-16 CPU-h; 4-8 giờ nghe pilot|Memory/budget/gate fail thì không chạy; giữ story A.|
|4|Freeze phương pháp, confirm/test một lần đúng cohort; main listening chỉ sau sample-size gate ≥80% cho effect5 dưới variance pilot.|2 / 2 T4-h tối đa|6-12 CPU-h; 20-35 giờ người nghe tổng|Không đủ power thì ghi exploratory, không claim listener superiority.|
|5|Meta-evaluation hai model/hai dataset; subgroup prereg, robustness embedding và artifact; tổng hợp objections.|0 / 0|8-16 CPU-h; 8-12 giờ nghiên cứu|Nếu chỉ một dataset hoặc ranking không lặp, thu hẹp claim.|
|6-8|Viết sau khi đủ evidence; audit nguồn/số, blind package, xin TA phản biện và chọn kỳ có deadline đã kiểm.|0 / 0, dự trữ4 tổng chưa phân account|8-16 CPU-h; 16-24 giờ viết|Chưa đủ novelty/confirm thì báo cáo kỹ thuật, không gửi vội.|

Phân bổ dự kiến tổng23 T4-h + dự trữ4, nằm trong phần gate còn lại ở snapshot; mỗi account vẫn phải qua quota mới−1. Đây là kế hoạch ngoài phiên hiện tại, không tự chạy hoặc tuyển. TA1 giữ registry/params; TA2 báo instability của importance; TA3 kiểm venue/rank riêng; TA4 cần khoảng cách khả thi và baseline ngoài một model.

## Venue: fit là nhận định, rank/deadline là dữ kiện riêng

**Chính: ISMIR kỳ tới**, hợp nội dung âm nhạc/evaluation. Trang [guidelines2026](https://ismir2026.ismir.net/authors/author-guidelines) đã mở: 6 trang nội dung, references riêng; không dùng điều đó làm guideline2027. CORE hiện chưa xác minh; deadline kỳ tới chưa xác minh, cần kiểm website chính thức trước chốt lịch.

**Dự phòng: ICASSP kỳ tiếp theo còn nhận bài**, hợp audio/signal processing. [CFP2027](https://2027.ieeeicassp.org/call-for-papers/) mở lại ghi full-paper23/09/2026, đã qua; 06/01/2027 là published journal/letters, không phải hạn paper mới. Không hứa nộp ICASSP2027. Khảo sát [portal CORE](https://portal.core.edu.au/conf-ranks/?by=all&page=1&search=icassp&sort=asource&source=all) v11 ghi Multiconference, không gán A/A*; deadline kỳ sau chưa xác minh.

Nếu TA yêu cầu A/A*: khảo sát [ICML](https://portal.core.edu.au/conf-ranks/?by=acronym&search=ICML) và [ICLR](https://portal.core.edu.au/conf-ranks/?by=acronym&search=ICLR) trong v11 ghi A* ICORE2026; chưa kiểm lại hôm nay, chưa có deadline khả dụng hay đóng góp đủ rộng. Không chọn venue chỉ để đủ hạng. Không có submission/liên hệ ban tổ chức.

## Mười phản biện dự kiến và phép kiểm trả lời

1. Copy thắng vì tập quá dễ: báo suy giảm định nghĩa trước và dataset độc lập có severity đủ rộng.
2. Alignment/normalization làm model thiệt: audit support/resample/dtype, calibration riêng, không fit gain/shift theo test.
3. PQ bị reward gaming: người nghe độc lập, metric khác không tham gia selection, báo artifact cụ thể.
4. CLAP không tái lập: giữ FAIL, cách ly claim phụ thuộc CLAP, phân tích embedding khác với nhãn diagnostic.
5. FAD64 mẫu quá ít: sensitivity paired n và cohort lớn khi có, không gọi bootstrap empirical là bias correction.
6. Leakage cùng bài/crop: roster, PCM, fingerprint trước split; thử pitch/tempo/shift rộng trong protocol mới.
7. HPO chọn trên OOF nên optimistic: nested hoặc train/val/test rõ, test một lần sau freeze, không cộng seed thành n.
8. Baseline yếu/chỉ một model: thêm model mạnh có checkpoint và recipe kiểm, budget-matched.
9. Thống kê sai đơn vị: bootstrap source; listening crossed người×nguồn; Holm family và effect size khóa trước.
10. Novelty chỉ negative result: so trực tiếp MusicPrefs/Close/RESTORE; cần giao thức kiểm và insight lặp lại, không dựa vào 0/48 để claim paper.

## Quyết định cần người dùng/TA

Khuyến nghị giữ M4 chính, chỉ mở M3 sau gate; chọn nguồn nghe có quyền và người phụ trách; giải input private của lquangnhtt; thống nhất fit venue trước yêu cầu hạng. Mỗi quyết định dùng gói evidence hiện có, không yêu cầu thay đổi tolerance hay chọn lại test. Không quyết định nào ở đây được hiểu là đã có approval tuyển người hoặc publish.
