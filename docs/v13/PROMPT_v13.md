# Prompt Codex v13: chạy đêm thứ Bảy và cả Chủ nhật (07–08/11/2026). Gỡ blocker, research rộng, gói báo cáo thứ Hai, lộ trình scale lên paper

> **Cách dán:** mở chat Codex mới, dán theo thứ tự v11 → v11b → v12 → **v13**. v13 ghi đè các bản trước ở mọi chỗ mâu thuẫn. Luật trung thực, research bắt buộc, handoff và Phase Z của v11/v11b/v12 vẫn giữ.

## PHẦN NGƯỜI DÙNG LÀM TRƯỚC KHI DÁN

> **Cập nhật 07/11 22:47 VN:** khối xác nhận đã được điền theo trả lời của người dùng. Ô 1c là `lquangnhtt`, ô 6 và ô 7 là ĐỒNG Ý. Việc tìm đúng token được giao cho Codex ở mục 3a0. Người dùng chỉ cần chắc rằng Nhật (`lquangnhtt`) và Thảo Anh (`aajayagh`) đã đồng ý cho dùng tài khoản. Ba bước dưới đây giữ lại để tham khảo.

1. **Điền tên tài khoản Kaggle thứ hai** vào ô `XAC_NHAN_1c` bên dưới. Ledger cho thấy `lquangnhtt` từng dùng 1,456868 T4-giờ. Nếu đó là tài khoản thứ hai thì ghi đúng tên `lquangnhtt`, và chắc chắn rằng chủ tài khoản (Nhật) đã đồng ý. Với `aajayagh`, cũng nên chắc rằng Thảo Anh đã đồng ý.
2. **Kiểm lỗi 403** trên Mac, không dán token vào chat:
   - Chạy `kaggle config view` và ghi lại **username** mà token đang dùng.
   - Đăng nhập kaggle.com bằng tài khoản **chủ** của hai dataset shard cũ, mở trang dataset, kiểm rằng hai dataset tồn tại, là private, và tài khoản trong token là chủ (hoặc đã được share quyền).
   - Nếu token không phải của chủ: tạo token mới cho đúng tài khoản (Settings → API → Create New Token), đặt vào `~/.kaggle/kaggle.json` (quyền 600). Mỗi tài khoản GPU nên có token riêng trong một thư mục riêng, rồi ghi **đường dẫn thư mục** (không ghi nội dung token) vào ô `TOKEN_DIR` bên dưới.
3. **Quyết định ô 6:** nếu ref cũ chắc chắn không truy cập được, có cho phép tạo **một** dataset private mới mỗi shard không. Khuyến nghị: ĐỒNG Ý. Nếu không cho phép, R2 trên Kaggle có thể kẹt vĩnh viễn.

```
XAC_NHAN_1_tai_khoan_aajayagh: ĐỒNG Ý   (nguoi dung duyet 07/11 14:23:16Z)
XAC_NHAN_1b_khong_dung_lquangnhtt_tru_khi_ghi_o_1c: ĐỒNG Ý
XAC_NHAN_1c_tai_khoan_GPU_thu_hai (ghi ten chinh xac): lquangnhtt   (nguoi dung xac nhan 07/11 15:47:32Z: "cai so 1 dung roi")
TOKEN_DIR_aajayagh (duong dan thu muc chua kaggle.json, KHONG dan token): CODEX TU TIM theo muc 3a0
TOKEN_DIR_tai_khoan_2: CODEX TU TIM theo muc 3a0
KET_QUA_KIEM_403 (username trong token / chu dataset / da sua chua): Nguoi dung cho biet tren may con 6 tai khoan Kaggle khac cua DU AN KHAC. Gia thuyet (chua xac minh): token mac dinh ~/.kaggle/kaggle.json thuoc mot tai khoan du an khac, nen goi metadata dataset cua aajayagh bi 403. Codex kiem theo muc 3a0.
XAC_NHAN_2_recovery (giu ref cu; toi da 1 luot bo sung/shard): ĐỒNG Ý
XAC_NHAN_3_ngan_sach (tran 60 tong, du phong 2, gate 58, ledger theo tai khoan): ĐỒNG Ý  (14:23:50Z)
XAC_NHAN_4_token: ĐỒNG Ý
XAC_NHAN_5_pham_vi (tai lap mot phan, cohort 474, chap nhan ket qua am): ĐỒNG Ý
XAC_NHAN_6_ref_moi (neu ref cu 403 da xac minh BANG DUNG TOKEN CUA CHU: tao 1 dataset PRIVATE moi/shard, upload 1 lan, verify hash): ĐỒNG Ý
XAC_NHAN_7_R2_thiet_bi_khac (cho phep chay R2-alt tren Mac MPS/CPU, gan nhan DEVIATION, khong thay R2 Kaggle): ĐỒNG Ý
CHE_DO_CHAY: TU DONG LIEN MACH den 2026-11-08 22:00 VN
Nguoi xac nhan / gio (VN): Yen Mai T&A, 07/11/2026 22:47 ("cai thu 3 thi minh dong y theo ban")
```

Ô trống hoặc khác "ĐỒNG Ý" nghĩa là **không**. Ô 1c trống: chỉ dùng `aajayagh`.

---

## 0. Mốc thời gian và chế độ chạy

Bạn là Codex. Trả lời tiếng Việt, tách **đã xác minh** và **giả định**, không bao giờ nói đã chạy khi chưa chạy. Người dùng phải báo cáo vào **thứ Hai 09/11/2026**. Hai phiên trước đều dừng sau chưa tới 1 giờ (V8 FAIL). Lần này:

| Mốc (giờ VN) | Phải có |
|---|---|
| T0 (khi dán) → +1 giờ | A0, sửa 4 lỗi đóng gói (mục 2), khởi động script nhắc v11b |
| 07/11 23:59 | Thử gỡ R2 (mục 3) xong: R2 đã gửi, hoặc đã chứng minh bị chặn và đã chuyển sang R2-alt (nếu ô 7 mở) |
| 08/11 08:00 | Research R3 đợt 1 xong (mục 4), checkpoint báo cáo thứ Hai **bản nháp 1** |
| 08/11 14:00 | Phân tích M4 trên mọi dữ liệu có sẵn (mục 5), và kết quả R2 nếu đã có |
| **08/11 20:00** | **Gói báo cáo thứ Hai bản hoàn chỉnh** (mục 6), đã push |
| 08/11 22:00 | Lộ trình paper (mục 7), Phase Z cuối |

**Luật không dừng sớm.** Không chạy Phase Z cuối trước 08/11 22:00 VN, trừ khi có `STOP`. Cứ khoảng 3 giờ thì làm một **Z-checkpoint**: commit + push + cập nhật body PR #4 + handoff, rồi làm tiếp. Một nhánh bị chặn (403, 429, hash lệch, hết quota) thì ghi blocker và lấy việc kế tiếp trong backlog (mục 8). Backlog đủ cho khoảng 24 giờ. "Hết việc" chỉ hợp lệ khi **mọi** mục backlog đều DONE hoặc BLOCKED kèm receipt. Mỗi lần định kết luận hết việc, phải kiểm lại backlog từng dòng và ghi vào `docs/v13/BACKLOG_STATUS.md`.

Gặp chặn **phía người dùng** (token, tên tài khoản): ghi một dòng vào `docs/v13/NEEDS_HUMAN.md` ở **đầu** file, rồi làm tiếp. Không dừng cả phiên vì thiếu người.

## 1. Ngân sách và tài khoản (giữ v12, làm rõ)
- Trần tổng 60, dự phòng 2, **gate 58**. Ledger theo tài khoản: aajayagh 22,236672; lquangnhtt 1,456868 (lịch sử); tổng 23,693540. Không sửa dòng cũ.
- Mỗi tài khoản có trần riêng = quota Kaggle **đọc lại thật** (không dùng snapshot cũ trước 403) − 1 giờ dự phòng. Không đọc được thì trần riêng = 28 − số đã dùng của tài khoản đó.
- **R2 chia theo shard:** s1 và s2 mỗi shard dự toán khoảng 3,5 T4-giờ (đã gồm margin, ước lượng 7/2; tính lại từ RTF thật đã ghi). Một shard chỉ được gửi lên tài khoản có `quota_riêng_còn ≥ dự toán shard` **và** khi `tổng + dự toán ≤ 58`. Được phép s1 trên aajayagh và s2 trên tài khoản 2, hoặc cả hai shard trên cùng một tài khoản nếu đủ. Không tách nhỏ hơn shard để né trần.
- Tài khoản 2 chỉ dùng khi ô 1c có tên. Không bao giờ đổi tài khoản để né 403.

## 2. Sửa 4 lỗi đóng gói (CPU, ngay đầu phiên)
1. **Registry dòng 257 (S8).** Không sửa dòng cũ. Append một dòng mới có `supersedes: <run_id dòng 257>`, ghi hash hiện tại của `docs/v12/CLAIMS_LEDGER.md` và lý do (commit `62edca1` nối thêm mục audit). Cập nhật `tools/registry_check.py` để hiểu chuỗi supersede: dòng cũ vẫn được kiểm khớp với blob ở commit `1192370` qua `git show`, dòng mới kiểm với file hiện tại. Viết test cho cả hai trường hợp. Thêm **luật mới**: file đã bị registry ghim hash thì không được sửa tại chỗ; mọi cập nhật tạo file mới có hậu tố phiên bản, hoặc append dòng supersede ngay trong cùng commit. Thêm pre-commit check cho luật này.
2. **Đường dẫn tuyệt đối trong raw log (S1).** Không sửa log gốc. Tạo bản redacted song song (`*.redacted.log`, đường dẫn thay bằng `<WORKTREE>`/`<HOME>`), chỉ push bản redacted. Nếu bản gốc đã bị push, ghi rõ commit nào và **không** viết lại lịch sử git. Thêm test quét toàn bộ file sẽ commit. S1 lịch sử vẫn ghi FAIL, nhưng phiên v13 phải PASS.
3. **CLAP lệch 1,07280921027e-4 > 1e-4 (P13).** Không nới dung sai. Chẩn đoán có giới hạn (≤ 1 CPU-giờ): ghi dtype, phiên bản torch/laion-clap, resampler, độ dài, thứ tự batch; chạy đường gốc 3 lần để đo tính tất định; chạy đường thứ ba độc lập (cài đặt khác hoặc float64) làm trọng tài. Ghi `docs/v13/CLAP_DIAGNOSIS.md` với kết luận ở một trong ba mức: "nguyên nhân đã xác minh" / "nghi ngờ, chưa xác minh" / "không rõ". Dù kết luận thế nào, kiểm CLAP lần này vẫn FAIL theo dung sai đã khóa. Kết quả FAD-CLAP gắn cờ "kiểm độc lập lệch 1,07e-4" trong mọi bảng. Dung sai cho các lần **sau** chỉ được đề xuất qua AMENDMENT có lý do, áp dụng từ v13 trở đi, không áp ngược.
4. **Near-duplicate.** Kiểm trùng gần giữa các nguồn và các split bằng fingerprint (chroma/MFCC trung bình, tương quan chéo có dịch thời gian và gain, ngưỡng khóa trước). Báo các cặp nghi trùng. Cặp nằm khác split thì ghi để loại khỏi test **trước** khi có FROZEN_SELECTION, kèm AMENDMENT có thời điểm.

## 3. Gỡ R2 theo thứ tự (dừng nhánh nào bị chặn, đi nhánh tiếp)
**3a0. Tìm token đúng tài khoản (không bao giờ in key).** Máy có thêm **6 tài khoản Kaggle của dự án khác**, và chúng **tuyệt đối không được dùng** cho SC203: không đọc quota, không gửi job, không tính vào ledger. Làm như sau:
- Tìm các file `kaggle.json` trong `~/.kaggle/` và các thư mục con của home (bỏ qua `Library`, `.Trash`, `node_modules`), và đọc biến `KAGGLE_CONFIG_DIR`/`KAGGLE_USERNAME` nếu có.
- Với mỗi file, **chỉ đọc trường `username`** (ví dụ `python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['username'])" <file>`). Không in, không copy, không log trường `key`.
- Ghi `docs/v13/TOKEN_MAP.md` gồm: đường dẫn thư mục **đã thay home bằng `<HOME>`**, username, và nhãn `SC203` (chỉ cho `aajayagh`, `lquangnhtt`) hoặc `KHÁC-KHÔNG-DÙNG`.
- Ghi rõ token mặc định `~/.kaggle/kaggle.json` là của ai. Nếu nó không phải `aajayagh`, thì giả thuyết 403 có khả năng đúng, nhưng chỉ coi là **đã xác minh** sau khi gọi lại bằng đúng token của chủ ở 3a.
- Mọi lệnh Kaggle trong phiên phải đặt `KAGGLE_CONFIG_DIR` tường minh tới đúng thư mục token SC203. Không bao giờ dựa vào token mặc định. Không sửa, di chuyển hay ghi đè file `kaggle.json` nào.
- Không tìm thấy token của một tài khoản SC203: ghi một dòng ở đầu NEEDS_HUMAN ("cần token của <username>, đặt vào thư mục riêng, ghi đường dẫn"), và chạy tiếp với tài khoản còn lại.

**3a. Đọc lại quyền và quota.** Với mỗi tài khoản có token: một lệnh đọc username (`kaggle config view` qua `KAGGLE_CONFIG_DIR=<TOKEN_DIR>`) và một lệnh đọc metadata dataset shard. Không in token. 403 thì ghi receipt và dừng tài khoản đó (H9), không thử ref khác bằng tài khoản đó.

**3b. Ref cũ truy cập được:** chạy B1 → B2 như v11 (đối soát, recovery có giới hạn), rồi C (R2) theo luật shard ở mục 1.

**3c. Ref cũ 403 đã xác minh và ô 6 = ĐỒNG Ý:** viết intent mới. Tạo **một** dataset **private** mới mỗi shard trên tài khoản có quyền. Upload đúng archive đã khóa (hash khớp `s1 3.151.064.995 B`, `s2 3.121.148.054 B`), mỗi shard một lần. Verify hash từ remote → `verified.json`. Lỗi thì dừng shard, không retry. Ghi DEVIATION: "ref mới thay ref cũ do 403, nội dung byte-identical".

**3d. Kaggle bị chặn hoàn toàn và ô 7 = ĐỒNG Ý: R2-alt trên Mac.**
- Pilot ≤ 30 phút: chạy SonicMaster đúng cấu hình đã khóa trên **2 nguồn** bằng MPS (hoặc CPU nếu MPS lỗi). Đo RTF, RAM, nhiệt.
- Kiểm tương đương **trước** khi chạy lớn: trên 8 nguồn validation v5 đã có output T4, so metric (mel-SSIM, MR-STFT, LSD) với dung sai khóa trước (ghi trong `docs/v13/PREREG_v13.md` **trước khi** chạy). Hash waveform gần như chắc chắn sẽ khác giữa MPS và CUDA. Đó là giả định cần ghi, không phải lỗi.
- Đạt tương đương và dự toán wall ≤ 14 giờ cho 474 nguồn: chạy R2-alt theo shard, resume được, `progress.json` sau mỗi nguồn. Không đạt: ghi kết quả, dừng nhánh.
- R2-alt luôn gắn nhãn **DEVIATION thiết bị**, không gọi là R2. Báo cáo tái lập phải tách hai cột R2 (Kaggle T4) và R2-alt (Mac).
- Không chạy R2-alt song song với job CPU nặng khác. Máy phải cắm sạc, chạy dưới `caffeinate`.

**3e. Cả ba đường đều chặn:** ghi blocker có receipt, rồi chuyển sang mục 4–7. **Không dừng phiên.**

Khi có output R2 (hoặc R2-alt): chạy D (R3/R4, REPRODUCTION_REPORT), P1-full trên 329 nguồn train + val, band oracle K ∈ {4, 8, 16}, rồi các bước P theo PREREG_v12 (M4 chính, M3 phụ). Test 83 nguồn chỉ được chấm sau FROZEN_SELECTION, đúng một lần.

## 4. Research R3: rộng và bắt buộc (yêu cầu của người dùng: "research các kiểu")

Mục tiêu: tìm hướng **đúng và có khả năng cải thiện thật**, có căn cứ, để làm paper. Ghi vào `docs/v13/LIT_REVIEW_v13.md`, cộng dồn vào v11/v12 (ghi rõ v11 và v12 đã có bao nhiêu nguồn mở được thật). **Tối thiểu 30 nguồn mới mở được bản đầy đủ, ≥ 15 từ 2024–2026.** Mỗi nguồn ghi: tên, tác giả, năm, venue, link/DOI, full text hay chỉ abstract, ý chính ≤ 3 dòng (diễn đạt lại), liên quan quyết định nào. Không bịa. Nguồn không mở được ghi "chưa xác minh" và không dùng làm căn cứ duy nhất. Dùng arXiv, Semantic Scholar (lần trích dẫn xuôi/ngược từ SonicMaster), ISCA Archive, IEEE Xplore abstract, PMLR, OpenReview, ISMIR, DAFx, AES, GitHub/model card.

**Mười chủ đề phải phủ** (mỗi chủ đề ≥ 2 nguồn, có kết luận "áp dụng được cho ta không, vì sao"):
1. SonicMaster: bài gốc, code, model card, dataset, các bài trích dẫn nó; có phiên bản/đối thủ mới nào 2025–2026 không.
2. Phục hồi nhạc và audio "all-in-one"/universal (phục hồi nhạc, siêu phân giải audio, phục hồi giọng nói tổng quát, mô hình nền tảng cho audio editing).
3. Automatic mixing/mastering có điều khiển (DSP khả vi, mastering bằng tham chiếu, điều khiển bằng văn bản).
4. Đánh đổi perception–distortion và cách đo biên Pareto trong audio/speech/ảnh; phương pháp nào đẩy được biên.
5. Mô hình sinh "làm quá tay" / hallucination trong phục hồi; phục hồi có điều kiện, "chỉ sửa chỗ hỏng", dry/wet có học, phát hiện suy giảm trước khi sửa.
6. Cải thiện mô hình sinh đóng băng: LoRA/adapter cho audio diffusion/flow, guidance thích ứng, số bước thích ứng, test-time scaling, best-of-N theo reward/predictor, distillation.
7. Metric khách quan cho nhạc và độ tương quan với nghe thử: FAD (embedding, cỡ mẫu, độ chệch), CLAP-score, Audiobox Aesthetics/PQ, MR-STFT, LSD, mel-SSIM, ViSQOL, metric tham chiếu vs không tham chiếu.
8. Đánh giá nghe thử chuẩn: MUSHRA (ITU-R BS.1534), MOS/ACR, thiết kế online (webMUSHRA, crowdsourcing), cỡ mẫu và phân tích thống kê.
9. Hyperparameter importance và thực hành thống kê trong ML (fANOVA, PED-ANOVA, SHAP cho HPO, nhiều seed, bootstrap theo nguồn, Holm, báo effect size).
10. Các bài "negative result" / evaluation-validity đã được nhận ở venue tốt (ICASSP, Interspeech, ISMIR, NeurIPS Datasets & Benchmarks, TASLP): họ đóng khung đóng góp thế nào.

**Sản phẩm research:**
- `docs/v13/DIRECTIONS_v13.md`: ma trận 5–7 hướng paper (gồm M1–M4 của v12 và hướng mới tìm được). Mỗi hướng ghi: câu hỏi nghiên cứu một câu, đóng góp, điểm mới **đã kiểm** so với tài liệu (có bài làm y hệt thì ghi rõ), bằng chứng từ dữ liệu của ta (pilot v11/v12, F1/v5), thí nghiệm tối thiểu, chi phí T4-giờ/CPU-giờ/thời gian người, rủi ro, venue ứng viên (hạng CORE có nguồn hoặc "chưa xác minh"), và **vì sao kỳ vọng cải thiện trên cả hai trục fidelity và perceptual**.
- Rubric 0–3 cho 7 mục, tổng 21 điểm: căn cứ tài liệu; dữ liệu của ta không phản bác; khả thi trong ngân sách còn lại; điểm mới; đáp ứng TA1–TA4; rủi ro thấp; viết được bài trong 4–8 tuần.
- Research **không được** đổi PREREG_v12 hay ngưỡng đang khóa trong phiên. Nó chỉ dùng để chọn hướng cho vòng sau, và viết phần related work.

## 5. Phân tích M4 trên mọi dữ liệu có sẵn (CPU; luôn làm được, không cần R2)
Đây là đóng góp chắc chắn có được trước thứ Hai, kể cả khi R2 vẫn chặn. Mọi kết quả gắn nhãn tập dữ liệu (v5-64, v7b-F1-48 cấu hình, R2 nếu có), không gộp lẫn.
1. **Biên Pareto** (từng metric tham chiếu × PQ) cho: copy-input, SonicMaster mặc định, 48 cấu hình F1, blend α, ARM/M3 pilot, oracle-blend, target. Hình và bảng, CI bootstrap theo nguồn.
2. **Metric nào thưởng no-op:** với mỗi metric, xác suất copy-input thắng SonicMaster theo nguồn, CI; tương quan với mức suy giảm. Kết quả đúng như trong dữ liệu, không chọn ví dụ đẹp.
3. **Độ nhạy theo thuộc tính** (EQ, dynamics…, theo mức suy giảm định nghĩa độc lập với metric): SonicMaster có thắng copy ở nhóm nào không.
4. **Độ ổn định của FAD theo cỡ mẫu:** bootstrap với n = 16…64 (và 474 nếu có R2), cho cả CLAP và một embedding khác nếu có offline; gắn cờ CLAP lệch theo mục 2.3.
5. **Kiểm độc lập thật:** tính lại ≥ 5% giá trị bằng thư viện/cài đặt **khác** (không dùng chung code fit/kiến trúc), ghi phạm vi độc lập thực tế.
6. **Thiết kế nghe thử** (chỉ thiết kế, không tuyển người): MUSHRA 24 clip phân tầng đã có, điều kiện (target ẩn, anchor, copy-input, SonicMaster, blend tốt nhất, M3), số người tối thiểu theo tài liệu mục 4.8, thời gian, công cụ, phân tích, mẫu form. Ghi NEEDS_HUMAN.

## 6. Gói báo cáo thứ Hai (hạn 08/11 20:00 VN)
Thư mục `docs/v13/monday/`. Viết bằng tiếng Việt, ngắn gọn, đọc được trong 10 phút, mọi con số truy ngược được.
1. `BAO_CAO_THU_HAI.md` (4–6 trang):
   - (a) Mục tiêu và tiêu chí TA1–TA4.
   - (b) Đã làm được gì từ đầu (tái lập SonicMaster: F1, v5, v8–v12), mỗi ý có bằng chứng.
   - (c) Kết quả chính kèm số thật (copy-input thắng 5/6 metric; inference tất định; 0/48 cấu hình; ARM/M3 không đạt Pareto; R2 nếu có).
   - (d) Ý nghĩa: metric tham chiếu thưởng no-op, và đánh đổi perception–distortion.
   - (e) Hướng paper đề xuất (top-2 từ DIRECTIONS_v13), kèm lý do có trích dẫn.
   - (f) Rủi ro và việc cần quyết định (ngân sách, nghe thử, venue).
   - (g) Bảng TA1–TA4: mức đạt trung thực + bằng chứng.
   - (h) Mục **Đã xác minh** và **Giả định**.
2. `SLIDES_OUTLINE.md`: 8–10 slide, mỗi slide có tiêu đề, 3 ý, hình nào dùng (đường dẫn), ghi chú lời nói.
3. `figures/`: 5–6 hình quan trọng nhất sinh lại từ registry (Pareto, blend, metric thưởng no-op, importance, FAD theo cỡ mẫu, timeline ngân sách GPU), mỗi hình có CSV + hash.
4. `ONE_PAGE_SUMMARY.md`: tóm tắt 1 trang cho TA.
5. `QA_CHECK.json`: mọi con số trong 4 file trên → nguồn + hash, PASS/FAIL. Số nào FAIL thì bỏ khỏi báo cáo.
Bản nháp 1 lúc 08/11 08:00, bản hoàn chỉnh lúc 20:00. Cả hai đều push.

## 7. Lộ trình scale lên paper (viết kỹ, chưa cần làm paper ngay)
`docs/v13/PAPER_ROADMAP.md`, dựa trên DIRECTIONS_v13 và kết quả mục 5:
1. **Hai câu chuyện paper khả thi nhất.** Ví dụ: (A) bài đánh giá tính hợp lệ cùng biên Pareto cho phục hồi/mastering nhạc sinh, có nghe thử; (B) một phương pháp đẩy biên Pareto. Mỗi câu chuyện ghi: tiêu đề làm việc, 3 đóng góp, claim chính và **điều kiện bằng chứng để claim đúng** (thí nghiệm, ngưỡng, cỡ mẫu), dàn ý từng mục, hình/bảng cần có.
2. **Kế hoạch thí nghiệm theo tuần** (4–8 tuần): việc, chi phí GPU theo tài khoản, CPU, người nghe thử, mốc go/no-go có tiêu chí số, phương án khi trượt mốc.
3. **Venue:** bảng venue với hạng CORE có nguồn, deadline thật (có nguồn), độ dài, yêu cầu artefact/nghe thử. Khuyến nghị 1 venue chính và 1 dự phòng.
4. **Rủi ro reviewer:** 8–10 phản biện có khả năng nhất (vd "chỉ một mô hình", "không nghe thử", "cohort nằm trong test official", "metric không đo cảm nhận"), mỗi cái kèm cách trả lời bằng thí nghiệm.
5. **Danh sách quyết định cho người dùng** (ngân sách, nghe thử, đồng tác giả, venue), mỗi quyết định có khuyến nghị.
6. Cập nhật `paper/` khung LaTeX theo câu chuyện đứng đầu: chỉ dàn ý và placeholder `TODO-SỐ`, không viết claim chưa có bằng chứng.

## 8. Backlog theo thứ tự (lấy việc kế tiếp khi một việc bị chặn)
1. A0 + script nhắc v11b + handoff `docs/v13/HANDOFF_v13.md` (≤ 60 phút một lần, ledger theo tài khoản).
2. Mục 2: sửa 4 lỗi đóng gói.
3. `PREREG_v13.md`: dung sai R2-alt, near-duplicate, phạm vi research. Khóa trước mục 3d và trước mọi output R2.
4. Mục 3: gỡ R2 (3a0 → 3a → 3b/3c → 3d).
5. Mục 4: research đợt 1 (chủ đề 1, 4, 5, 6, 7), viết DIRECTIONS_v13 bản 1.
6. Mục 5: phân tích 1–5.
7. Mục 6: bản nháp 1 báo cáo thứ Hai (08:00).
8. Nếu R2 có output: D, P1-full, M4/M3 theo PREREG_v12, test một lần.
9. Mục 4: research đợt 2 (chủ đề 2, 3, 8, 9, 10), DIRECTIONS_v13 bản 2 có rubric.
10. Mục 5.6: thiết kế nghe thử.
11. Mục 6: bản hoàn chỉnh (20:00).
12. Mục 7: lộ trình paper.
13. Z cuối (sau 22:00).

## 9. Luật giữ nguyên
STOP; gate 58 và trần riêng từng tài khoản; ghi intent trước mỗi submission, không gửi lại intent đã ghi; một process mỗi loại; H9 cho 403/429/hash lệch (dừng nhánh, không retry, không đổi tài khoản/ref để né, trừ đường 3c đã được ô 6 cho phép); registry append-only; không xóa/ghi đè baseline/receipt/lock/intent/log gốc; không đường dẫn tuyệt đối trong file push; redact token; dataset/kernel **private**; không publish/merge/comment/gửi/mời/tuyển người nghe; chỉ commit/push `research-v5-panel` (không force-push) và cập nhật body draft PR #4; không chọn bằng test; test 128 cũ và 62 nguồn consumed không dùng để chọn; không tuning lại sau khi thấy số; "có cải thiện" chỉ khi đạt tiêu chí trội Pareto đã khóa.

## 10. Phase Z cuối và tiêu chí chấm
Như v11 mục 7 và v12 mục 8, cộng thêm (ghép vào `docs/v13/ACCEPTANCE_v13.json`):

| # | Tiêu chí | Bằng chứng tối thiểu |
|---|---|---|
| X1 | Không dừng sớm | Thời gian chạy thực, mốc 1–6 đạt/trượt và lý do; BACKLOG_STATUS từng dòng |
| X2 | Sửa lỗi đóng gói | S8 (supersede + checker + test), S1 (redacted + test), P13 (CLAP_DIAGNOSIS), near-duplicate |
| X3 | Gỡ R2 | TOKEN_MAP (không lộ key, 6 tài khoản khác không dùng), receipt 3a cho từng tài khoản; đường nào đã thử; R2/R2-alt có output hay blocker cụ thể |
| X4 | Ledger | Theo tài khoản, trần riêng, tổng ≤ 58, chia shard đúng luật |
| X5 | Research | ≥ 30 nguồn mới mở được (≥ 15 từ 2024–2026), 10 chủ đề, DIRECTIONS + rubric 21 điểm |
| X6 | M4 | 5 phân tích + thiết kế nghe thử, nhãn tập dữ liệu rõ, kiểm độc lập thật |
| X7 | Báo cáo thứ Hai | 5 file, QA_CHECK toàn PASS, nháp 1 và bản hoàn chỉnh đúng mốc |
| X8 | Lộ trình paper | Đủ 6 mục ở mục 7, venue có nguồn |
| X9 | NEEDS_HUMAN | Ở đầu file, ngắn, mỗi dòng một hành động cụ thể |

Tóm tắt đầu `docs/v13/REPORT_v13.md` ≤ 12 dòng: R2 chạy được không (đường nào); kết quả chính; hướng paper top-2; T4-giờ theo tài khoản và tổng/60; X1–X9 PASS/FAIL; link gói thứ Hai; **một câu hỏi duy nhất** cho người dùng.
