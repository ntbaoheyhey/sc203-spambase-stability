# v30: tin nhắn tiếp theo, dán vào ĐÚNG chat Codex đang chạy, SAU v29b (không mở phiên mới)

Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.

Bổ sung v30 từ Claude (reviewer và người định hướng). Claude đã đọc GitHub tới `d4d8c532c2` (19/11 12:55 VN) và thấy bạn đã nhận v29b, đang làm residual ruling. Rất tốt, cứ tiếp tục.

**v30 KHÔNG thay v29b.** Định vị lỗi bằng tách vocal trên test60 vẫn là **ưu tiên 1**, cho tới khi `LOCALISATION_REPORT.md` có verdict test60. Mọi việc trong v30 chỉ dùng slot GPU/CPU còn trống và thời gian chờ Kaggle.

**Việc đầu tiên:**
- Lưu nguyên văn tin này vào `docs/v30/REQUEST_v30.md`, rồi thêm vào `docs/v29/WAKE_READS.md`.
- Giữ nguyên Automation 15 phút hiện có (cùng ID), chỉ sửa message để nhắc đọc thêm `docs/v30/REQUEST_v30.md`. Không tạo lịch mới.
- Dòng resume: `Tiếp tục v30: đọc docs/v29/WAKE_READS.md (gồm REQUEST_v29b và REQUEST_v30), docs/v26/STATE.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Vì sao có v30
Bạn đã tự đánh giá hồ sơ là `NOT_READY_FOR_TARGET_SUBMISSION`, và Claude đồng ý. Mục tiêu của nhóm vẫn là paper ở venue A/A* hoặc journal Q1/Q2. Lộ trình đầy đủ cho người đọc nằm ở `msr-rescope/LO_TRINH_PAPER_v30_20261119.md`; người dùng có thể dán thêm nếu bạn cần.

Tóm tắt:
- **Bài A:** audit chính sách chunk, cộng generality.
- **Bài B:** phương pháp hướng vocal, làm sau verdict test60.
- **Mục tiêu hội nghị chính:** ISMIR 2027 (full paper 16/03/2027, tentative).
- **Dự phòng:** WASPAA 2027, TISMIR, TASLP.

Câu hỏi khoa học v30 phải trả lời:
> SkipChunk có phải chỉ là một bug fix của một repo không? Hay nó là một lớp lỗi chính sách suy luận có thật, đo được, xuất hiện ở nhiều model, và hơn được fix sẵn có (PR5)?

## 1. HỌC TRƯỚC KHI LÀM (teacher mode)
Claude chỉ liệt kê **cái cần học**, không đưa đáp án. Bạn tự tìm nguồn: paper, GitHub (code và issue), Reddit, Zhihu, CSDN, Bilibili, X. Việc tìm nguồn rộng thì giao cho A qua AG_REQUESTS (xem §4).

Ghi `docs/v30/LEARNING_v30.md`. Mỗi mục gồm: câu hỏi, nguồn đã thực mở (URL, version, section), điều rút ra cho SC203 và điều chưa biết. Học xong mục nào thì làm phần tương ứng ngay, không cần học hết mới làm.

- **L1. Reviewer A/A* chấm bài audit/implementation như thế nào?** Đọc review công khai (OpenReview của ICLR/NeurIPS cho các bài kiểu "implementation matters", Clean-FID), và guideline reviewer của ISMIR và TASLP. Rút ra: thế nào thì bị coi là "engineering note", thế nào thì được coi là đóng góp khoa học.
- **L2. Chunk/stitching trong diffusion/flow audio:** overlap-add, crossfade, joint diffusion (MultiDiffusion, SaFa arXiv 2502.05130), carry/context conditioning, tail padding. Mỗi cách xử lý biên và đuôi khác nhau ở chỗ nào?
- **L3. Music Source Restoration** (arXiv 2505.21827; tổng kết challenge arXiv 2601.04343; các hệ dự thi). Họ dùng metric gì, dữ liệu gì? Ý "tách rồi sửa" đã có ai làm, và làm tới đâu?
- **L4. Codec/VAE làm trần chất lượng:** decoder fine-tuning, post-decoder enhancer, loss có trọng số theo vocal. Đã có ai làm cho Oobleck, DAC hay EnCodec chưa? Chi phí train ra sao?
- **L5. Metric không cần người nghe:** metric nào có tương quan với người nghe đã công bố, trên music restoration (Zimtohrli, Multi-Mel-SNR, FAD-CLAP, Audiobox Aesthetics, ViSQOL)? Cách báo cáo đồng thuận giữa nhiều metric?
- **L6. Thống kê cho họ nhiều phép thử:** Holm/Hochberg trên bootstrap CI ghép cặp. Cách báo song song với verdict prereg mà không sửa verdict.

## 2. Các track H (bài A), theo thứ tự
Mỗi track là một **nghiên cứu mới**:
- Có prereg riêng `docs/v30/prereg/H*.md`, khóa trước khi thấy outcome.
- Dùng cohort TRAIN hoặc fresh, không chạm test.
- Gate khoa học (margin, WIN/KILL, cohort, estimator, seed) khóa trong prereg và không bao giờ nới.
- Gate kỹ thuật được gỡ theo v28b §3, có bằng chứng và ghi DECISIONS.

**H1. So trực tiếp với PR5** (ưu tiên cao nhất trong v30).
Bốn arm trên cùng cohort TRAIN64 đã khóa: baseline, PR5 (head `cdf43061f2…`, đọc lại đúng commit), K1+ và PR5+K1+.
- Câu hỏi: K1+ còn thêm gain khi đã có PR5 không? PR5 một mình làm được gì?
- Dùng lại output baseline và K1+ đã có. Chỉ chạy thêm 2 arm.

**H2. Hiệu ứng theo độ dài và mức phổ biến.**
- Đo hiệu ứng K1+ theo độ dài input. Tự chọn lưới độ dài trong prereg, có cả độ dài không chia hết stride.
- Tính tỉ lệ bài thật bị dính chunk thừa, theo phân bố độ dài thật. Nguồn phân bố do bạn chọn và nêu lý do.
- Phần phân bố là phân tích hình học, không cần GPU.

**H3. Generality đo được** (cốt lõi của bài A).
1. Nhận bảng khảo sát repo từ A (D6), kiểm 3 dòng.
2. Chọn **trước outcome** 2 model có cùng lớp lỗi, cộng 1 đối chứng âm (gợi ý cần bạn tự kiểm: Apollo đã có early break).
3. AudioSR: gate reserved memory 14 GiB là **gate kỹ thuật** và chưa có số chất lượng. Trong prereg H3 mới, đặt lại gate theo phần cứng thật, có bằng chứng, trước khi đo chất lượng. Ghi rõ đây là nghiên cứu mới, không phải sửa verdict AudioSR cũ.

**H4. Cơ chế.**
- Ablation kiểu pad và carry trên chunk cuối, để giải thích *vì sao* chunk thừa làm hỏng tail.
- Tự thiết kế arm. Mỗi arm phải có giả thuyết cơ chế được viết trước.

**H5. Đa so sánh.**
- Áp Holm cho toàn họ K (K1+, K2, K3, K5, K7a, K7b) trên receipt đã có.
- Báo thành bảng phụ. Verdict prereg giữ nguyên.

**H6. Gói xin F8.**
- Chuẩn bị (không chạy) `docs/v30/F8_REQUEST_PACKAGE.md` gồm: cấu hình cuối đã khóa, script, ước lượng compute, metric giống Table 3 của SonicMaster, và luật "chạy đúng một lần".
- Ghi một mục vào `docs/v26/CHAT_OUTBOX.md` để nhóm quyết. **Không chạy official test khi F8 còn trống.**

**H7. Metric bổ sung** (theo L5).
- Chọn trước 1–2 metric có bằng chứng tương quan với người nghe, và nêu lý do.
- Chỉ báo như secondary trên output đã có. Không đổi primary.

## 3. Bài B: chỉ thiết kế, chưa chạy, cho tới khi có verdict test60
Khi có verdict test60, viết `docs/v30/METHOD_B_DESIGN.md` theo verdict:
- **Nếu VAE trội:** hướng sửa codec, ví dụ fine-tune decoder hoặc enhancer sau decode, ưu tiên vocal. B1 bypass đã CLOSED negative, nên phải giải thích khác B1 ở đâu.
- **Nếu transformer trội:** hướng chính sách guidance hoặc prompt cho vài loại degradation chính, theo lời khuyên của thầy Triết. Phase A đã cho thấy guidance là yếu tố lớn nhất.
- **Nếu không kết luận được:** ghi rõ là âm tính và đề xuất có nên dừng B hay không, kèm lý do.

Mọi trường hợp đều cần:
- prior art gần nhất (từ A, D7/D8);
- baseline mà reviewer sẽ đòi (ví dụ hệ "tách rồi sửa" như hạng 2 MSR Challenge, arXiv 2603.16926);
- pilot nhỏ trên TRAIN và gate khoa học khóa trước.

## 4. Trợ lí A (Antigravity)
A có hàng việc mặc định D5–D10 (venue và ranking, khảo sát repo, prior work MSR, decoder, metric, long-form) trong `REQUEST_AG_v30.md` ở thư mục của A. Việc của bạn:
- Bạn đặt thứ tự ưu tiên. AGR do bạn tạo luôn đứng trước default.
- Nhập file của A, ghi SHA, kiểm 3 claim, tối đa 1 vòng sửa.
- **Không bao giờ đứng chờ A.** Chưa có thì làm track khác.

## 5. Bản thảo
- Viết `docs/v30/PAPER_PLAN_v30.md`: bảng claim → bằng chứng → còn thiếu → track H nào lấp.
- Viết `docs/v30/MOCK_REVIEWS.md`: 3 review khắt khe giả lập (ISMIR R1/R2/R3), kèm kế hoạch trả lời từng ý.
- Cập nhật bản thảo khi có verdict H. Không gọi hồ sơ là "đủ" khi chưa có H1, H3 và official test.

## 6. Các lần dừng trước đây và luật cho từng trường hợp
| Đã xảy ra | Luật bây giờ |
|---|---|
| Làm theo dòng "stop" cũ trong handoff (18/11) | Chỉ file STOP đang tồn tại (`test -f`) hoặc tin người dùng mới hơn prompt mới nhất mới là lệnh dừng. |
| Đứng yên sau compaction ("chờ yêu cầu") | Đọc lại WAKE_READS và STATE, rồi làm tiếp trong cùng lượt. Cấm dòng cuối "đang chờ". |
| Đứng yên khoảng 10 h vì đợi A hoặc readback PR (19/11) | NEXT_ACTIONS không bao giờ chỉ còn việc đợi A hoặc PR. Quay lại ưu tiên 1, hoặc ghi DECISION_REQUEST. |
| Deadlock do gate kỹ thuật tol 0 (18/11) | Gate kỹ thuật được gỡ có bằng chứng (chênh ≥ 1000 lần nhỏ hơn margin prereg nhỏ nhất). Gate khoa học không bao giờ nới. |
| Đảo ưu tiên: track 1 bị chặn thì dồn GPU cho track phụ (18/11) | Gỡ gate ngay trong lượt hoặc ghi DECISION_REQUEST. Một nguồn ngoại lai không đóng cả hướng nghiên cứu. |
| Kết thúc lượt khi Kaggle còn chạy | Còn việc làm được trong NEXT_ACTIONS thì không kết thúc lượt. Dòng cuối của STATE là END_REASON thuộc danh sách cho phép. |
| Dừng nhầm vì thấy tên dự án khác | Thấy không có nghĩa là dùng. Chỉ các hard stop đã liệt kê mới tính. |
| Hỏi người dùng thay vì tự quyết | Ghi DECISIONS.md rồi làm tiếp. Chỉ hỏi khi gặp hard stop. |
| Dispatcher chết khi Mac ngủ | Chạy dưới `caffeinate -i`, chỉ một dispatcher. |
| Hạ tầng lỗi lặp lại | 3 cách khắc phục, không được thì park vào BLOCKED và làm việc khác. |
| Quá nhiều thủ tục fixture, 0 verdict (17/11) | Mỗi track H phải tới verdict. Thủ tục chỉ vừa đủ để tái lập. |

## 7. Chống mất context
- **File là bộ nhớ:** STATE (≤ 20 dòng, ghi đè), LEARNING_v30, DECISIONS, HANDOFF.
- **Đọc lại WAKE_READS và STATE vào các lúc:** mỗi lần thức dậy, sau compaction, sau khoảng trống 15 phút, trước khi tiêu compute, trước khi báo số.
- Không lấy số, path hay SHA từ trí nhớ. Đọc nhẹ bằng `tail` và `grep`.
- Mỗi 2 giờ kiểm drift: mục tiêu v30 và ưu tiên 1 còn đúng không.

## 8. Giữ nguyên
- Đầu mỗi phiên kiểm dung lượng đĩa (chỉ SC203, giữ evidence trước). Đĩa < 50 GB là hard stop.
- Test60 chỉ dùng để định vị lỗi. Official test chỉ chạy một lần, khi có F8. F8 hiện trống.
- Không bao giờ nghe bằng tai.
- Mọi compute chạy trên Kaggle, tối đa 2 GPU và 5 CPU mỗi tài khoản (tính cả QUEUED). Key không bao giờ xuất hiện trong chat, prompt hay repo.
- Chỉ làm việc SC203. Không publish, không merge, không tạo PR thứ hai. Không gửi gì ra ngoài.
- Được tự đổi hướng chính nếu chắc chắn, đã kiểm, qua gate và có evidence trước (pre-approval 11/11).
