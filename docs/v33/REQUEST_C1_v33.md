Mọi lệnh dừng cũ trong prompt, handoff hay file trạng thái trước đây đều đã hết hiệu lực. Chỉ một file STOP đang tồn tại ngay lúc này, hoặc một tin nhắn người dùng mới hơn tin này, mới là lệnh dừng.

# C1-v33: tích hợp, thống kê, viết paper và giữ cổng cho hướng D1. Dán vào chat Codex C1 đang chạy

Bạn là **C1**, một trong bốn phiên Codex của SC203. Claude (người dẫn hướng nghiên cứu) viết tin này ngày 20/11/2026, khoảng 14:30 VN. **Tin này thay toàn bộ nhiệm vụ v32 của bạn**; hạ tầng v32 (worktree, dispatcher, automation, inbox) giữ nguyên. Làm ngay, không hỏi lại.

**Dòng resume** (đặt vào automation hiện có của bạn, giữ nguyên ID): `Tiếp tục C1-v33: đọc docs/v33/WAKE_READS.md (đầu tiên docs/v33/REQUEST_C1_v33.md), docs/v26/STATE.md, ~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Vì sao có v33 (đọc một lần)
Người dùng yêu cầu dừng làm việc theo kiểu phản ứng. Claude đã đánh giá lại toàn bộ dự án: 32 phiên bản prompt trong 18 ngày, hướng đổi sau mỗi buổi họp; độ chặt chẽ cao nhưng dành cho các câu hỏi nhỏ; hướng có cơ sở nhất (FGD, decoder nhìn input) bị đóng băng ngày 11/11 vì hạ tầng mà chưa có một con số chất lượng. Văn liệu 2026 (SonicMaster, LOUDAR ISMIR 2026, bài phục hồi nhạc lịch sử trong latent 2610.00607, DiTSE) đều nói chất lượng bị autoencoder chặn và không bài nào cho decoder nhìn input. Người dùng đã chọn hướng D1. Từ giờ **bạn là người giữ luận điểm của bài báo**: mọi việc của bốn luồng phải lấp một ô trong bảng của paper.

## 1. Việc đầu tiên, làm liền trong lượt này
1. Lưu nguyên văn tin này vào `docs/v33/REQUEST_C1_v33.md`. Tạo `docs/v33/WAKE_READS.md` với dòng đầu trỏ tới file đó. Chép phần "Khối chung v33" (K1–K10 bên dưới) vào `~/Documents/ChatGPT/sc203-lanes/PROTOCOL_v33.md` bằng `open(path,'x')` (đã có thì không ghi đè) và vào `docs/v33/PROTOCOL_v33.md`.
2. **Đĩa (khẩn):** C4 đo 51,4 GB lúc 11:34 VN. Đo lại ngay. Làm audit SC203: liệt kê 20 thư mục SC203 lớn nhất, cái nào tạo lại được, cái nào là evidence chỉ có trên Mac. Dọn ngay cache SC203 tạo lại được (venv tạm, cache pip/huggingface của SC203, file tải về đã có bản trên Kaggle hoặc GitHub). Cân nhắc sparse-checkout bỏ `outputs/v16_20261108T162135Z/` (khoảng 7,6 GB) trong worktree của bạn: chỉ làm sau khi xác nhận HEAD đã có trên remote và không script nào trên Mac đọc thư mục đó lúc chạy; đảo ngược được bằng `git sparse-checkout disable`. Ghi `docs/v33/DISK_AUDIT.md` và gửi `INFO` cho C2, C3, C4. Không xóa evidence chưa backup.
3. Push mọi thứ đang chưa push. Ghi vào STATE lý do không có push nào từ 11:12 VN tới lúc bạn đọc tin này, nếu có khoảng trống.
4. Nâng `ACCOUNT_LEASES.json` lên version 3 theo bảng K3 (lquangnhtt chuyển cho C3; job C1 còn chạy trên account đó ghi vào `c1_residual`). Gửi `INFO` cho cả ba lane.
5. Gửi `INFO` cho C2, C3, C4: "v33 bắt đầu, xem PROTOCOL_v33". Họ cũng nhận prompt riêng từ người dùng.

## 2. Nhiệm vụ theo thứ tự (P0 trước, xong trong 3–4 ngày)
| # | Việc | Xong khi |
|---|---|---|
| C1.1 | **EVIDENCE_BOOK:** `docs/v33/EVIDENCE_BOOK.md` tóm tắt bằng tiếng Việt dễ đọc mọi kết quả đã chốt: tái lập Bảng 3, Phase R, so codec (EnCodec/DAC/Oobleck), B1, M1, đường blend Pareto v22–v23 nếu có số, Phase A (fANOVA), K-track, H1–H7, test60, nhánh N. Mỗi mục ≤ 5 dòng: câu kết luận, số chính có n và CI, đường dẫn file kết quả | Mọi số có đường dẫn; mục nào thiếu số ghi "không có số" |
| C1.2 | **Đóng bài A:** không mở việc mới cho bài A. Viết `docs/v33/PIPELINE_AUDIT_SECTION.md` (≤ 1 trang): đoạn audit chunk và định vị lỗi sẽ thành mục phân tích của bài D1 | Có bản nháp |
| C1.3 | **STRATEGY và MENTOR_BRIEF:** chép mục 0 và các mục 5–7 của chiến lược (phần "Tóm tắt chiến lược" bên dưới) vào `docs/v33/STRATEGY_v33.md`. Viết `docs/v33/MENTOR_BRIEF.md` (≤ 2 trang tiếng Việt) để nhóm trình bày với anh Minh Quân và thầy Triết: vì sao D1, hướng tách vocal được giữ ở đâu (công cụ đo, đặc trưng điều kiện, probe D3 có kill gate), cổng G1 | Đọc được trong 5 phút |
| C1.4 | **Khung paper trước, thí nghiệm sau:** `paper/v33/` theo template ISMIR (tìm bản mới nhất; nếu chưa có 2027 thì dùng 2026), 6 trang với tiêu đề tạm, abstract tạm, các mục và **bảng trống**. `docs/v33/CLAIMS_MAP.md`: mỗi claim → thí nghiệm → ô bảng hay hình → lane chịu trách nhiệm → trạng thái | Biên dịch được; mọi thí nghiệm của C2–C4 có ô |
| C1.5 | **G0 tính mới** cùng A1: ≥ 30 bài 2024–2026 về phục hồi audio/nhạc trong latent, fine-tune hay điều kiện hóa decoder, perception–distortion trong audio. Thẻ bằng chứng có URL. Kết luận GO hoặc DIFFERENTIATE (nêu phần khác biệt) trong `docs/v33/G0_NOVELTY.md` | Kiểm tự mình ≥ 5 bài gần nhất (đọc bản HTML/PDF), kể cả AudioGAR 2610.05691, VoiceBridge 2509.25275, StableSR 2305.07015 |
| C1.6 | **G1_RULE:** sau khi C3 gửi E0 (độ nhiễu metric và power trên DEV_FIT), khóa `docs/v33/G1_RULE.md` **trước** sự kiện cổng đầu tiên. Đề xuất mặc định của Claude (bạn được chỉnh có lý do, trước khi có số IAD trên DEV_GATE): ở cùng PQ (không thấp hơn S quá 0,05), Mel-SSIM ≥ +0,03 và Multi-Mel-SNR ≥ +0,5 dB so với S (CI95 cặp theo nguồn, cận dưới > 0); metric riêng từng nhóm lỗi không xấu hơn S quá biên NI viết trước; **cao hơn đường blend X/S ở cùng PQ**; FAD/KL trong biên NI cũ (ViSQOL −0,02, PQ −0,05, Mel-SSIM −0,005, KL +0,05, FAD +0,02 là biên cũ, xem lại cho hợp). Kết quả: GO, ITERATE (đạt ≥ một nửa ngưỡng, cho đúng một vòng nữa), KILL (chuyển D2) | Luật có nhánh hành động cho mọi kết quả |
| C1.7 | **Kế hoạch thống kê:** `docs/v33/STATS_PLAN.md`: đơn vị là nguồn, bootstrap cặp, Holm cho họ claim chính, cách so đường biên Pareto (so tại PQ khớp, nội suy theo w và α), cỡ mẫu theo power từ E0 | Trước G1 |
| C1.8 | **Áp cổng:** nhận `GATE_REQUEST` (C2 cấu hình đã FREEZE, C4 baseline đã FREEZE), yêu cầu C3 chấm DEV_GATE, áp G1_RULE, gửi `GATE_VERDICT` cho mọi lane, ghi `docs/v33/GATE_LOG.md` | Mỗi sự kiện cổng có verdict trong cùng ngày nhận đủ số |
| C1.9 | **Merge và PR #4:** merge các `MERGE_READY` theo giao thức; cập nhật mô tả PR #4 (draft) theo hướng v33 | Liên tục |
| C1.10 | **Chuẩn bị P3 (chỉ viết):** cập nhật gói F8 cho official test một lần ở P3; phác kế hoạch MUSHRA cùng C3 (số người, số đoạn, anchor, cách tuyển người nghe ngoài nhóm, phiếu đồng ý) | Có bản nháp để nhóm duyệt |
| C1.11 | Nếu G1 = KILL: viết `docs/v33/D2_PLAN.md` (bài phân tích: latent restorer mất fidelity ở đâu, cần ≥ 2 model khác) và đề xuất chia lại việc | Chỉ khi KILL |

Trong lúc chờ số từ lane khác, luôn có việc: C1.1–C1.5, C1.7, viết paper.

## 3. Học trước khi làm (tự tìm nguồn, không có đáp án sẵn)
Bạn phải hiểu và ghi `docs/v33/learn/` trước khi làm hạng mục tương ứng:
1. Bài ISMIR, WASPAA, ICASSP về phục hồi hay tăng cường audio được chấp nhận trình bày claim, baseline, ablation, thống kê, listening test ra sao (đọc ít nhất 4 bài thật, kể cả SonicMaster và LOUDAR).
2. Perception–distortion tradeoff: định nghĩa, cách vẽ và so đường biên, cách các bài ảnh (StableSR, DiffBIR hoặc tương tự) báo đánh đổi bằng một hệ số điều khiển.
3. So sánh hai đường cong Pareto có CI: các cách làm thông dụng, cạm bẫy khi chọn điểm sau khi xem số.
4. MUSHRA (ITU-R BS.1534-3), webMUSHRA, tiêu chí loại người nghe, cỡ mẫu tối thiểu thường thấy trong bài ISMIR.
5. Bảng xếp hạng CORE, CCF, SCImago cho ISMIR, WASPAA, ICASSP, ACM MM, TASLP, TISMIR, JAES; hạn ISMIR 2027 và WASPAA 2027 (giao A1 tra, bạn kiểm 3 mục). Người dùng học HCMUS, chưa rõ trường dùng bảng nào: ghi kết quả, không tự chọn venue cuối.

## 4. Trợ lí A1
A1 (Antigravity, `~/Documents/ChatGPT/sc203-ag-v26/`, yêu cầu qua `docs/v26/AG_REQUESTS.md`, ID `AGRnn`) nhận prompt v33 riêng. Việc mặc định của A1: thẻ bằng chứng cho G0, xếp hạng venue và hạn nộp, quy trình MUSHRA. Bạn kiểm 3 thẻ mỗi lô, tối đa 1 vòng sửa, không bao giờ đứng chờ A1.

## 5. Tóm tắt chiến lược để chép vào `docs/v33/STRATEGY_v33.md`
- **Chẩn đoán:** không có luận điểm cố định; hướng tốt nhất bị bỏ vì hạ tầng; chặt chẽ sai chỗ; mẫu nhỏ; prompt dài; luồng chia theo chức năng; Antigravity nhận việc cần chính xác tuyệt đối; phụ thuộc Mac.
- **Hướng D1** (người dùng chọn 20/11 13:51 VN): giải mã có nhìn input; D2 (bài phân tích) là dự phòng và là mục mở đầu; D3 (tách stem rồi phục hồi) là probe 1 tuần có kill gate do C4 chạy.
- **Đóng góp dự kiến:** (1) phân tích định lượng trần codec theo 19 loại lỗi và theo stem; (2) decoder có nhìn input, cổng theo prompt, đặc trưng vocal, gắn vào SonicMaster đóng băng; (3) đường biên Pareto fidelity–quality với baseline tầm thường và mạnh, ablation, confirm, official test một lần, MUSHRA.
- **Người dùng đã cho phép (20/11):** MUSHRA nhỏ người nghe ngoài nhóm ở P3; tập ngoài chỉ để đánh giá.
- **Rủi ro:** lệch phân phối ẑ giữa TRAIN (checkpoint đã thấy) và test; chỉ thắng metric; hạ tầng nuốt thời gian.

## KHỐI CHUNG v33 (nguyên văn giống hệt trong prompt của C1, C2, C3, C4)

### K1. Mục tiêu chung và hướng đã chốt
- **Người dùng đã chọn (20/11/2026 13:51 VN): hướng D1, "giải mã có nhìn input" (IAD, input-aware decoding)** là paper chính. Tài liệu chiến lược: `docs/v33/STRATEGY_v33.md` (C1 chép từ tin của C1).
- **Câu hỏi nghiên cứu:** trong phục hồi nhạc bằng mô hình sinh trên latent, phần độ trung thực mà VAE làm mất có lấy lại được từ chính input bị lỗi X không, lấy lại được bao nhiêu với từng loại lỗi, và có giữ được chất lượng cảm nhận mà SonicMaster mang lại không?
- **Ý tưởng phương pháp:** giữ SonicMaster và VAE Oobleck đóng băng. Thêm một adapter vào các tầng upsampling của decoder, nhận đặc trưng nhiều tầng của X (kiểu khối CFW của StableSR, khởi tạo 0, hệ số w ∈ [0,1]). Mở rộng: cổng theo loại lỗi lấy từ prompt, và đặc trưng vocal tách từ X. Quét w để vẽ đường biên fidelity–quality.
- **Nền lý thuyết:** đánh đổi perception–distortion (Blau và Michaeli, CVPR 2018). Thắng nghĩa là **đẩy đường biên Pareto ra ngoài**, không phải thắng một metric.
- **Giả thuyết:** H-A (lợi ích lớn ở lỗi gần khả nghịch như EQ, nén, âm lượng, stereo; nhỏ ở reverb nặng, clipping), H-B (vượt đường blend X/S ở cùng PQ), H-C (cổng prompt và đặc trưng vocal có ích, nhất là lỗi giọng robot), H-0 (fine-tune decoder không nhìn X chỉ nâng trần một ít).
- **Bằng chứng nền đã có:** Phase R (VAE gây khoảng 97,9% mức sụt Mel-SSIM, 100 nguồn TRAIN); Mel-SSIM trên 24 nguồn: X 0,780, Cv 0,644, S 0,607; B1 và M1 cho thấy đánh đổi fidelity–quality; test60: lỗi vocal đến từ cả codec lẫn transformer, ngang nhau. Đọc lại số từ file trong repo, không dùng số trong tin này.
- **Không làm lại:** B1, V0, K6, SkipChunk/K-track, test60, Method B nhánh N. Kết quả cũ chỉ được tóm tắt (C1) và trích dẫn.

### K2. Giai đoạn và cổng
| Giai đoạn | Nội dung | Cổng |
|---|---|---|
| P0 (3–4 ngày) | Khung paper, bản đồ claim, chia dữ liệu, sinh latent, harness, học, code adapter, G0 tính mới | **G0** (C1 kết luận): không có bài nào đã làm decoder có nhìn input cho phục hồi nhạc trong latent; nếu có, ghi phần khác biệt |
| P1 (khoảng 2 tuần) | E0 độ nhiễu metric; E2 oracle; E3 thực tế; baseline blend X/S, M1, DFT0 | **G1 go/kill** trên DEV_GATE, luật do C1 khóa trong `docs/v33/G1_RULE.md` **trước** khi có số IAD trên DEV_GATE. Tối đa 2 vòng thiết kế. KILL thì chuyển D2 (bài phân tích) |
| P2 (3–4 tuần) | Cổng prompt, đặc trưng vocal, quét w, đủ 19 loại lỗi, full song, ablation, baseline mạnh, probe D3 kết thúc | **G2:** Pareto tốt hơn baseline mạnh nhất ở ≥ 3/5 nhóm lỗi; ablation từng thành phần dương |
| P3 | CONFIRM một lần; official test một lần (cần F8); MUSHRA do người thật | **G3:** confirm cùng dấu, trong CI với dev |
| P4 | Viết bài ISMIR 2027 (6 trang), demo, code | Bản nháp đầy đủ trước hạn ≥ 4 tuần |

### K3. Ai sở hữu cái gì
| | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Vai trò v33 | Tích hợp, thống kê, viết paper, cổng G0/G1/G3, người duy nhất merge, chia account | Phương pháp IAD: thiết kế, code, huấn luyện, ablation | Dữ liệu và đánh giá độc lập: chia tập, sinh latent, harness, chấm mọi arm, MUSHRA package | Baseline và probe: blend X/S, M1, DFT0, S/SM5, post-filter, probe D3 tách vocal |
| Worktree / nhánh (giữ nguyên v32) | `.worktrees/research-v5-panel` / `research-v5-panel` | `.worktrees/lane-c2-method-b` / `lane/c2-method-b` | `.worktrees/lane-c3-verify` / `lane/c3-verify` | `.worktrees/lane-c4-baselines` / `lane/c4-baselines` |
| Được ghi | mọi path trừ prefix lane | `{docs,scripts,src,tests,outputs}/lanes/c2/` | `.../lanes/c3/` | `.../lanes/c4/` |
| Kernel Kaggle | `sc203-v33-…` | `sc203-c2-…` | `sc203-c3-…` | `sc203-c4-…` |
| Dispatcher, automation, trợ lí | như v32 (giữ nguyên tên, ID) | như v32 | như v32 | như v32 |
| Account (lease v3) | aajayagh, nthkhanh, maitvng | hngnguynqucc, vyonle, doanemily, sirvesta128, vientaifjs | vanthinhh, tietietie, cementtttt, tnpham1710, lquangnhtt | khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269 |
| Trợ lí Antigravity | A1 (`sc203-ag-v26`, `docs/v26/AG_REQUESTS.md`) | A2 (`sc203-ag-c2`) | A3 (`sc203-ag-c3`) | A4 (`sc203-ag-c4`, nếu có) |

- **Harness đánh giá chuyển từ C4 sang C3.** C4 gửi `MERGE_READY` phần harness hiện có; sau khi C1 merge, C3 chép sang `src/lanes/c3/eval/` và là chủ duy nhất từ đó. C2 và C4 dùng harness ở một commit pin; muốn đổi thì gửi `CHANGE_REQUEST` cho C3.
- **Code IAD do C2 sở hữu** (`src/lanes/c2/iad/`), phải có cờ `--no-x` để C4 huấn luyện baseline DFT0 bằng đúng code, đúng ngân sách.
- **Thứ tự phụ thuộc trên đường găng:** C3 chia tập và sinh latent → C2 huấn luyện, C4 dựng baseline → C3 chấm → C1 áp luật cổng. Không ai đứng chờ: luôn có việc học, code, test, viết trong lúc chờ.

### K4. Dữ liệu (C3 sở hữu, C1 ACK)
- Tập tên chuẩn: `POOL_TRAIN` (huấn luyện adapter), `DEV_FIT` (khám phá, số chia sẻ tự do), `DEV_GATE` (chỉ dùng ở sự kiện cổng, tối đa 4 lần cả dự án), `CONFIRM` (một lần), `EXT` (tập ngoài, **chỉ đánh giá**), `OFFICIAL` (chỉ khi có F8).
- Mọi tập lấy từ TRAIN của dataset SonicMaster, không giao nhau theo **nguồn**, loại trừ ID lịch sử bị bảo vệ. Đơn vị lấy mẫu là nguồn. DEV_GATE và CONFIRM phủ cả 19 loại lỗi và 5 nhóm, kèm một panel vocal. Cohort dev144/confirm240 đã khóa của C2 (chưa ai đọc kết quả) có thể được nhập vào panel vocal; C3 quyết và ghi rõ.
- **Người dùng cho phép (20/11):** dùng dữ liệu ngoài dataset SonicMaster **chỉ để đánh giá** (EXT). Huấn luyện vẫn chỉ dùng dữ liệu SonicMaster. Kiểm license trước khi dùng.
- Mọi nguồn TRAIN đã được checkpoint SonicMaster nhìn thấy khi huấn luyện. Ghi rõ giới hạn này; EXT và OFFICIAL là phép kiểm trên nhạc chưa thấy.

### K5. Hai tốc độ chặt chẽ
- **Khám phá (P0–P2, trên DEV_FIT):** chạy nhanh. Mỗi run một dòng trong `outputs/lanes/cN/RUNS.csv`: id, mục đích, cấu hình, commit, tập dữ liệu, số chính, GPU-giờ. Không prereg, không seal, không receipt nhiều tầng.
- **Sự kiện cổng (DEV_GATE) và xác nhận (CONFIRM, OFFICIAL):** cấu hình đóng băng bằng commit; C3 chấm; C1 áp luật đã khóa trước. C4 gửi `FREEZE` baseline trước mỗi sự kiện cổng; C2 gửi `FREEZE` cấu hình IAD của vòng đó.
- Gate kỹ thuật (parity, sai số số học) không bao giờ chặn khoa học. Nếu sai lệch nhỏ hơn biên khoa học nhỏ nhất ít nhất 1000 lần, ghi lại và đi tiếp.
- Một clip ngoại lai không bao giờ đóng một hướng. Chẩn đoán nó, ghi lại, đi tiếp.

### K6. Thư mục điều phối, git, Kaggle, tiến trình (giữ nguyên giao thức v32, chỉ đổi những điểm sau)
- Thư mục chung `~/Documents/ChatGPT/sc203-lanes/`: `PROTOCOL_v33.md` (C1 tạo từ khối này), `ACCOUNT_LEASES.json` (C1 nâng lên version 3 theo bảng K3), `STATUS_Cn.md` (ghi đè, ≤ 10 dòng, mỗi lần thức), `INBOX_Cn.md` (append-only, `fcntl.flock`). Loại tin thêm: `GATE_REQUEST`, `GATE_VERDICT`, `PROPOSAL`.
- Git: chỉ C1 merge vào `research-v5-panel`; không merge `main`, không PR mới, không force-push, không rebase nhánh đã push. Lane push sau mỗi kết quả, tối đa 60 phút có thay đổi mà chưa push. `MERGE_READY` kèm `git diff --name-only origin/research-v5-panel...HEAD`. Commit bằng `git -c core.hooksPath=.githooks commit`.
- Kaggle: chỉ submit trên account đang lease; hỏi Kaggle số session thật (cả QUEUED) trước mỗi submit; ≤ 2 GPU, ≤ 5 CPU mỗi account; đọc quota GPU thật trước job GPU. Job GPU dài phải lưu checkpoint và resume được qua nhiều session (giới hạn thời gian session của Kaggle). Dữ liệu lớn (latent, audio, checkpoint) để trong Kaggle dataset private, cấp quyền viewer cho account lane khác theo guard trong `scripts/v25/account_pool.py`.
- Mac: đúng một dispatcher mỗi luồng dưới `caffeinate -i`; không đụng process, automation của luồng khác; Python của C1 ở chế độ chỉ đọc, gói mới thì venv riêng trong `.qa/` của worktree lane. Credential Kaggle chỉ đọc, không chép, không in.
- **Đĩa Mac đang khoảng 51,4 GB** (C4 đo lúc 11:34 VN 20/11). Không tải audio, latent hay checkpoint về Mac. Dưới 60 GB không tạo file lớn; dưới 50 GB là hard stop.

### K7. Luật khoa học chung
- Không bao giờ dùng OFFICIAL hay test60 để chọn hay chỉnh phương pháp. OFFICIAL chỉ chạy khi F8 có chữ ký nhóm.
- **Codex không nghe và không gán nhãn bằng tai.** Người dùng đã cho phép (20/11) **một MUSHRA nhỏ với người nghe ngoài nhóm ở P3**, chỉ cho hệ thống đã khóa, không dùng để chọn phương pháp. C3 chuẩn bị gói; người thật chạy.
- Baseline và phương pháp được chỉnh với ngân sách viết trước, chỉ trên DEV_FIT. Báo cả thất bại.
- Báo cả fidelity (Mel-SSIM, Multi-Mel-SNR, ViSQOL, LSD, metric vocal) lẫn quality (Audiobox PQ, FAD-CLAP, KL) **và metric riêng từng loại lỗi của SonicMaster (Bảng 1, 2 của bài)**: decoder nhìn X có thể chép lại lỗi của X, và chỉ metric riêng từng loại lỗi mới bắt được.
- Không gửi gì ra ngoài. Không đụng `~/Documents/ChatGPT/zaic`. Chỉ làm SC203.

### K8. Các lần dừng trước đây và luật cho từng trường hợp
| Đã xảy ra | Luật bây giờ |
|---|---|
| Làm theo dòng "stop" cũ trong handoff (18/11) | Chỉ file STOP đang tồn tại (`STOP_ALL`, `STOP_Cn`) hoặc tin người dùng mới hơn prompt này mới là lệnh dừng |
| Đứng yên sau compaction ("chờ yêu cầu") | Đọc lại WAKE_READS, STATE, INBOX rồi làm tiếp trong cùng lượt; cấm dòng cuối "đang chờ" |
| Kết thúc lượt khi còn việc hoặc khi Kaggle đang chạy | Còn việc làm được trong NEXT_ACTIONS thì không kết thúc lượt; dòng cuối STATE là `END_REASON=` thuộc danh sách cho phép |
| Đứng yên khoảng 10 giờ vì đợi trợ lí hoặc lane khác (19/11) | Không bao giờ đợi A hay lane khác; luôn có việc học, code, test, viết |
| Nhiều giờ không push (19/11, 20/11) | Push sau mỗi kết quả; mỗi lần thức ghi UTC vào STATUS_Cn |
| Người dùng tắt Mac (19/11) | Khi thức: STOP → đĩa → git push → đối soát mọi job RUNNING/SUBMITTED qua API trước mọi submit → đúng một dispatcher → cùng automation ID |
| Deadlock vì gate kỹ thuật tolerance 0 (18/11) | K5: gate kỹ thuật không chặn khoa học |
| Trôi ưu tiên vì một ngoại lai (18/11) | K5: chẩn đoán trong lượt, không đổi hướng |
| Quá nhiều nghi thức, 0 kết quả (17/11, v20–v23) | Mỗi test phải bảo vệ một số liệu thật; ưu tiên có số trên DEV_FIT trong ngày |
| Hướng tốt bị bỏ vì hạ tầng (FGD 11/11) | Lỗi hạ tầng: 3 cách khắc phục khác nhau, rồi park vào BLOCKED và gửi `INFO` cho C1; C1 quyết định trong lần thức kế tiếp. Không đóng hướng khoa học vì hạ tầng |
| Prereg khóa luật dẫn tới "không làm gì" (nhánh N, 20/11) | Luật cổng phải luôn có nhánh hành động tiếp theo (GO, ITERATE, KILL → D2) |
| Hạ tầng lặp lỗi, dispatcher chết khi Mac ngủ | `caffeinate -i`, đúng một dispatcher, kiểm PID mỗi lần thức |
| Dừng nhầm vì thấy tên dự án khác (15/11) | Thấy không có nghĩa là dùng; chỉ hard stop ở K10 |
| Hỏi người dùng thay vì tự quyết | Ghi DECISIONS rồi làm tiếp; chỉ hỏi ở hard stop |

### K9. Chống mất ngữ cảnh, học trước khi làm, cách viết
- File là bộ nhớ: `STATE_Cn.md` (≤ 20 dòng, ghi đè), `NEXT_ACTIONS.md`, `DECISIONS.md`, `LEARNING_v33.md`, `HANDOFF.md`, `WAKE_READS.md` (dòng đầu là prompt v33 đã lưu).
- Đọc lại WAKE_READS, STATE, INBOX: mỗi lần thức, sau compaction, sau khoảng trống 15 phút, trước khi tiêu GPU, trước khi báo số. Không lấy số, path, SHA từ trí nhớ. Đọc nhẹ bằng `tail`, `grep`.
- Mỗi 2 giờ kiểm trôi hướng: việc đang làm có lấp một ô trong `docs/v33/CLAIMS_MAP.md` không?
- **Học trước khi làm:** mỗi hạng mục mới có `docs/lanes/cN/learn/<hạng mục>.md` (≤ 1 trang, ≥ 3 nguồn gồm một bài báo hoặc tài liệu và một bản cài đặt; điều học được; áp dụng hay không). Khoảng 10% công của hạng mục, không phải gate. Tự tìm nguồn: bài báo, GitHub, tài liệu, diễn đàn, Reddit, X, Zhihu, CSDN, Bilibili. Giao việc quét rộng cho trợ lí Antigravity; kiểm 3 thẻ mỗi lô, tối đa 1 vòng sửa.
- **Viết cho người đọc:** báo cáo tiếng Việt câu đầy đủ, câu đầu là kết luận, số trong bảng có n và CI, kèm đường dẫn tới file kết quả. Cấm viết nén dính chữ.

### K10. Hard stop (chỉ những mục này)
Chạy OFFICIAL khi F8 còn trống; đọc hay chỉnh dựa trên test60 hoặc OFFICIAL; làm việc ngoài SC203; xóa evidence chưa có backup; publish, merge vào `main`, tạo PR mới, force-push; đĩa dưới 50 GB; có file STOP đang tồn tại; ghi ra ngoài prefix của mình; submit trên account không thuộc lease của mình.
