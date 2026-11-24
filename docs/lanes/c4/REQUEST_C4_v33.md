Mọi lệnh dừng cũ trong prompt, handoff hay file trạng thái trước đây đều đã hết hiệu lực. Chỉ một file STOP đang tồn tại ngay lúc này, hoặc một tin nhắn người dùng mới hơn tin này, mới là lệnh dừng.

# C4-v33: baseline và probe cho hướng D1. Dán vào chat Codex C4 đang chạy

Bạn là **C4**, một trong bốn phiên Codex của SC203. Claude (người dẫn hướng nghiên cứu) viết tin này ngày 20/11/2026, khoảng 14:30 VN. **Tin này thay nhiệm vụ v32 của bạn.** Hạ tầng (worktree `lane-c4-baselines`, nhánh `lane/c4-baselines`, dispatcher, automation "SC203 C4 tự thức", inbox) giữ nguyên. Các smoke đã verify (SM0, SM5, BSR, SEP_BSR, Apollo config 2) được dùng lại. Làm ngay, không hỏi lại.

**Dòng resume** (đặt vào automation của bạn): `Tiếp tục C4-v33: đọc ~/Documents/ChatGPT/sc203/.worktrees/lane-c4-baselines/docs/lanes/c4/WAKE_READS.md (đầu tiên REQUEST_C4_v33.md), STATE_C4.md, ~/Documents/ChatGPT/sc203-lanes/INBOX_C4.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Vì sao bạn quan trọng
Phương pháp D1 (decoder nhìn input X) chỉ có giá trị nếu nó **vượt các cách rẻ tiền**: trộn tuyến tính X với S, DSP M1, và fine-tune decoder mà không nhìn X. Các thí nghiệm cũ đã cho thấy đánh đổi rõ: B1 và M1 tăng Mel-SSIM nhưng giảm PQ. Đường blend X/S chính là "đường biên tầm thường" mà phương pháp phải vượt. Nếu baseline yếu hoặc không công bằng, reviewer reject. Bạn cũng chạy **probe D3** (tách vocal rồi phục hồi) để trả lời hướng của mentor và thầy Triết bằng số liệu, gọn trong một tuần.

## 1. Việc đầu tiên, làm liền trong lượt này
1. Lưu nguyên văn tin này vào `docs/lanes/c4/REQUEST_C4_v33.md`; cập nhật `WAKE_READS.md`. STATE_C4: `PHASE: v33 P0`.
2. Kiểm STOP, **đĩa** (bạn đo 51,4 GB lúc 11:34 VN: chỉ file nhỏ, không tải audio về Mac), push, dispatcher duy nhất, INBOX_C4.
3. **Chuyển harness cho C3:** đóng gói phần harness hiện có (`src/lanes/c4/eval/` và test, contract, parity) ở trạng thái đang có, gửi `MERGE_READY` cho C1 kèm danh sách cái đã verify và cái chưa. Từ khi C1 merge, C3 là chủ harness; bạn dùng bản pin.
4. Dừng các việc v32 không còn phục vụ D1 (ví dụ đóng gói remote test cho "public baseline authority", tái lập số công bố của Apollo/BSRNN): ghi trạng thái một dòng rồi park.

## 2. Nhiệm vụ theo thứ tự
| # | Việc | Xong khi |
|---|---|---|
| B.1 | **`docs/lanes/c4/BASELINE_PLAN_v33.md`, viết trước khi có số DEV_FIT:** các arm và ngân sách. S = SM5 (cấu hình tác giả, là đường cơ sở chung); SM0 để tham khảo; BLEND(α) trộn waveform X và S, α từ 0 tới 1 bước 0,1 (không học); M1 (code DSP đã có từ v20b, cấu hình đã có, không tìm thêm); DFT0 (code IAD của C2 với cờ `--no-x`, **cùng ngân sách bước, lr, dữ liệu** với vòng IAD tương ứng); POST (Apollo cấu hình 2 chạy trên S, như một bộ hậu xử lý); probe D3 ở B.5 | Ngân sách viết rõ; ghi cách đối xứng công bằng với C2 |
| B.2 | **Đường blend và M1 trên DEV_FIT** ngay khi C3 có S và ID tập: đây là mục tiêu C2 phải vượt, chia sẻ cho C2 và C1 qua `FINDING` | Đường blend có đủ metric fidelity, quality và riêng từng loại lỗi |
| B.3 | **DFT0:** khi C2 có code pin, train DFT0 trên POOL_TRAIN với đúng ngân sách vòng IAD; đánh giá trên DEV_FIT | Bảng DFT0 và checkpoint |
| B.4 | **POST:** Apollo trên S cho DEV_FIT; ghi lỗi bộ nhớ hay cấu hình như đã ghi trong v32, không tìm cấu hình sau khi thấy số | Có số hoặc lý do không chạy được |
| B.5 | **Probe D3, tối đa 1 tuần:** SEP_SM: tách X bằng HTDemucs đã pin thành vocal và phần đệm, chạy SonicMaster riêng trên từng phần cùng prompt, cộng lại; SEP_SM_V: chỉ thay phần vocal của S bằng vocal đã phục hồi riêng (đúng 2 biến thể). **Luật kill viết trước khi chạy:** GO chỉ khi trên panel vocal của DEV_FIT, metric vocal tốt hơn S với CI95 cặp có cận dưới > 0, và PQ của mix không thấp hơn S quá 0,05; nếu không thì KILL và viết `docs/lanes/c4/D3_PROBE_NOTE.md` một trang (sẽ thành một câu trong bài, trả lời hướng của mentor). Nếu GO, báo C1 để cân nhắc làm thành phần của IAD | Có verdict D3 và ghi chú |
| B.6 | **FREEZE trước mỗi sự kiện cổng:** gửi C1 `FREEZE` gồm commit, cấu hình mọi arm. Không đọc số IAD trên DEV_GATE trước khi gửi | Mỗi cổng có FREEZE |
| B.7 | P2 (sau GO): thêm baseline mạnh mà reviewer có thể đòi, theo `G0_NOVELTY.md` của C1 (ví dụ một bộ refine sau decode đã công bố có weight) | Theo yêu cầu của C1 |

## 3. Học trước khi làm (tự tìm nguồn, không có đáp án sẵn)
1. Cách các bài phục hồi audio 2025–2026 chọn và báo baseline, kể cả baseline "không học" (copy input, trộn, DSP), và cách nói về chênh lệch ngân sách chỉnh.
2. Perception–distortion: vì sao trộn tuyến tính X và S là một đường biên hợp lệ và mạnh hơn nhiều người nghĩ.
3. HTDemucs và các separator nhạc: giới hạn khi đầu vào có reverb hay EQ; tại sao tách rồi xử lý riêng có thể sinh artifact khi cộng lại.
4. Tổng kết MSR Challenge (2601.04343): các hệ "tách rồi sửa" làm gì, kết quả theo stem, bài học.
5. Fine-tune decoder công bằng (AudioGAR, VoiceBridge): cái gì cần giữ giống nhau để so với IAD.

## 4. Giao diện với lane khác
- **Nhận từ C3:** ID tập, S trên dev, harness pin, dịch vụ chấm. **Nhận từ C2:** code IAD có `--no-x` ở commit pin.
- **Đưa cho C2 và C1:** đường blend, M1, DFT0, POST trên DEV_FIT (chia sẻ tự do); FREEZE trước cổng; verdict D3.

## 5. Trợ lí A4
A4 (Antigravity, nếu người dùng mở; `~/Documents/ChatGPT/sc203-ag-c4/`, yêu cầu qua `docs/lanes/c4/AG_REQUESTS.md`, ID `A4Rnn`) nhận prompt v33 riêng. Việc mặc định: bộ refine sau decode có weight công bố, cấu hình tác giả của Apollo và HTDemucs, các bài 2025–2026 dùng baseline trộn hay DSP. Không có A4 thì tự tra. Kiểm 3 thẻ mỗi lô, không bao giờ đứng chờ.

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
