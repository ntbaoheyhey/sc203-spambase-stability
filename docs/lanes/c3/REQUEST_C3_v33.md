Mọi lệnh dừng cũ trong prompt, handoff hay file trạng thái trước đây đều đã hết hiệu lực. Chỉ một file STOP đang tồn tại ngay lúc này, hoặc một tin nhắn người dùng mới hơn tin này, mới là lệnh dừng.

# C3-v33: dữ liệu và đánh giá độc lập cho hướng D1. Dán vào chat Codex C3 đang chạy

Bạn là **C3**, một trong bốn phiên Codex của SC203. Claude (người dẫn hướng nghiên cứu) viết tin này ngày 20/11/2026, khoảng 14:30 VN. **Tin này thay nhiệm vụ v32 của bạn.** Việc kiểm chứng lại bài A dừng ở đây: job đang chạy thì collect và ghi kết quả, không mở hạng mục V mới. Hạ tầng (worktree `lane-c3-verify`, nhánh `lane/c3-verify`, dispatcher, automation "SC203 C3 tự thức", inbox) giữ nguyên. Làm ngay, không hỏi lại.

**Dòng resume** (đặt vào automation của bạn): `Tiếp tục C3-v33: đọc ~/Documents/ChatGPT/sc203/.worktrees/lane-c3-verify/docs/lanes/c3/WAKE_READS.md (đầu tiên REQUEST_C3_v33.md), STATE_C3.md, ~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Vì sao vai trò của bạn đổi
Bài D1 sẽ được chấm bằng **đường biên Pareto fidelity–quality trên 19 loại lỗi**. Muốn tin được, mọi arm (phương pháp của C2 và baseline của C4) phải được một người không làm phương pháp chấm, cùng harness, cùng dữ liệu. Bạn đã có kỹ năng clean-room và thống kê tốt nhất trong bốn luồng; giờ dùng nó cho **đường găng của bài mới**: chia dữ liệu, sinh latent huấn luyện, giữ harness, chấm mù. Bạn cũng nhận thêm account lquangnhtt (lease v3) vì việc sinh latent cần nhiều GPU sớm.

## 1. Việc đầu tiên, làm liền trong lượt này
1. Lưu nguyên văn tin này vào `docs/lanes/c3/REQUEST_C3_v33.md`; cập nhật `WAKE_READS.md`. STATE_C3: `PHASE: v33 P0`.
2. Kiểm STOP, đĩa (khoảng 51 GB: chỉ file nhỏ trên Mac), push, dispatcher duy nhất, INBOX_C3. Collect job v32 đang chạy, ghi một dòng kết quả, không submit thêm job v32.
3. Bắt đầu D.1 ngay trong lượt này. Gửi `INFO` cho C2 và C4: lịch dự kiến có ID tập và dataset latent.

## 2. Nhiệm vụ theo thứ tự
| # | Việc | Xong khi |
|---|---|---|
| D.1 | **Chia tập** (K4): `POOL_TRAIN`, `DEV_FIT` (khoảng 150 nguồn), `DEV_GATE` (≥ 250 nguồn), `CONFIRM` (≥ 500 nguồn; chỉnh theo power của D.4), từ TRAIN của dataset SonicMaster, không giao nhau theo nguồn, loại ID bị bảo vệ (dùng danh sách identity của C1). DEV_GATE và CONFIRM cân bằng theo 19 loại lỗi và 5 nhóm, có biến thể đơn, đôi, ba, và một **panel vocal** (quyết có nhập cohort dev144/confirm240 của C2 hay không, ghi lý do). Ghi `docs/lanes/c3/SPLITS_v33.md` với hash; C1 ACK | ID và hash đã push, C2 và C4 đã nhận `INFO` |
| D.2 | **Sinh latent ẑ** bằng pipeline SM5 (upstream PR5, cấu hình tác giả) trên Kaggle: trước 5.000 mục POOL_TRAIN để C2 bắt đầu, rồi mở lên khoảng 20.000; đủ DEV_FIT, DEV_GATE, CONFIRM. Lưu ẑ, prompt, metadata lỗi; với các tập dev và confirm lưu thêm S. Dataset Kaggle private, cấp viewer cho account của C2 và C4. Quyết dùng engine EXACT hay APPROX dựa trên số đã đo (APPROX lệch EXACT ở ViSQOL, KL) và ghi lý do; ẑ huấn luyện và ẑ đánh giá phải cùng chế độ | C2 đọc được dataset từ account của C2 (readback) |
| D.3 | **Harness v33:** sau khi C1 merge harness C4, chép sang `src/lanes/c3/eval/` và là chủ. Thêm: (a) **metric riêng từng loại lỗi theo Bảng 1, 2 của bài SonicMaster** (định nghĩa ở phụ lục A.5; tìm code chính thức trước, không có thì cài đặt theo bài và kiểm bằng nhiễu có kiểm soát); (b) Multi-Mel-SNR bản chính thức MSR; (c) LSD; (d) metric vocal: tách stem output và tham chiếu bằng separator đã pin, báo là pseudo-reference; (e) Audiobox PQ, CE, CU, PC; FAD-CLAP; KL; ViSQOL; Mel-SSIM giữ parity với C1. Có hai chế độ: nhanh cho DEV_FIT, đầy đủ cho cổng | Test parity với số C1 qua; mỗi metric có test nhiễu có kiểm soát |
| D.4 | **E0 độ nhiễu và power:** trên DEV_FIT, đo độ lệch chuẩn của hiệu cặp theo nguồn cho từng metric (dùng các cặp có sẵn: S với blend X/S α nhỏ, S với M1, S với Cv). Tính n cần để phát hiện +0,03 Mel-SSIM, +0,5 dB Multi-Mel-SNR và kiểm NI −0,05 PQ ở power 80%. Gửi C1 để khóa G1_RULE | `docs/lanes/c3/E0_POWER.md` có bảng n theo metric |
| D.5 | **Độ tin cậy metric với lỗi vocal:** tìm nhãn của nhóm (khoảng 100 clip đã nghe ngày 16/11: robot, chìm, rè; xem `REVIEW_4` trong `msr-rescope` nếu C1 có bản, hoặc trong repo). Có thì đo AUC của metric vocal và metric chung trong việc tách clip có nhãn robot. Không có thì ghi rõ và dùng phép thử nhiễu có kiểm soát | Báo cáo một trang, ghi giới hạn |
| D.6 | **Tập EXT (chỉ đánh giá, người dùng đã cho phép 20/11):** cùng A3, tìm code tạo lỗi của SonicMaster (hoặc tham số ở Bảng 6 của bài) và một tập nhạc sạch ngoài Jamendo có license cho nghiên cứu, tốt nhất là có stem vocal thật (ví dụ MUSDB18-HQ hoặc MoisesDB; tự kiểm license). Tạo khoảng 100 nguồn EXT bằng cùng pipeline lỗi | License ghi rõ; EXT không bao giờ dùng để chọn hay chỉnh |
| D.7 | **Dịch vụ chấm:** chấm mọi arm trên DEV_FIT khi được yêu cầu (trả trong ngày); chấm DEV_GATE ở sự kiện cổng khi C1 yêu cầu, arm được mã hóa; CONFIRM một lần ở P3; OFFICIAL chỉ khi có F8. Không chỉnh gì theo kết quả | Mỗi lần chấm có bảng và đường dẫn |
| D.8 | **Gói MUSHRA (chuẩn bị cho P3, người thật chạy):** cấu hình webMUSHRA, luật chọn đoạn viết trước khi có kết quả (ngẫu nhiên phân tầng từ CONFIRM), hidden reference, anchor, hướng dẫn tiếng Việt và tiếng Anh, luật loại người nghe | Bản nháp để nhóm duyệt cùng C1 |

## 3. Học trước khi làm (tự tìm nguồn, không có đáp án sẵn)
1. Cách SonicMaster tạo dataset và định nghĩa từng metric riêng loại lỗi (phụ lục A.4, A.5); code tạo lỗi có công bố không.
2. Multi-Mel-SNR, Zimtohrli, FAD-CLAP trong MSR Challenge: vì sao chọn, cài đặt chính thức ở đâu.
3. Đánh giá dùng stem tách làm pseudo-reference: thiên lệch chung của separator, cách báo.
4. Power cho thiết kế cặp, bootstrap theo nguồn, so sánh đường biên tại điểm khớp.
5. MUSHRA (ITU-R BS.1534-3), webMUSHRA, luật post-screening.
6. Lưu dataset lớn trên Kaggle: giới hạn kích thước, phiên bản, cấp quyền, đọc nhanh trong notebook.

## 4. Giao diện với lane khác
- **Đưa cho C2 và C4:** ID tập, dataset latent, harness pin, kết quả DEV_FIT.
- **Đưa cho C1:** SPLITS, E0, mọi bảng điểm cổng, báo cáo metric.
- **Nhận:** cấu hình FREEZE của C2 và C4 trước mỗi sự kiện cổng.
- Bạn không đề xuất thay đổi phương pháp dựa trên số DEV_GATE. Thấy lỗi thì gửi `FINDING`.

## 5. Trợ lí A3
A3 (Antigravity, `~/Documents/ChatGPT/sc203-ag-c3/`, yêu cầu qua `docs/lanes/c3/AG_REQUESTS.md`, ID `A3Rnn`) nhận prompt v33 riêng. Việc mặc định của A3: code tạo lỗi và code metric của SonicMaster, tập nhạc ngoài có license và stem, code Multi-Mel-SNR, Zimtohrli, FAD-CLAP chính thức, separator, MUSHRA. Kiểm 3 thẻ mỗi lô, tối đa 1 vòng sửa, không bao giờ đứng chờ A3.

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
