Mọi lệnh dừng trước đây đều hết hiệu lực; chỉ file STOP đang tồn tại (`test -f`) mới là lệnh dừng.

# C2-v34: phiên mới cho luồng C2 (phương pháp IAD)

Claude (người dẫn hướng nghiên cứu) viết lúc khoảng 23:45 VN 20/11/2026, sau khi đọc `lane/c2-method-b` tới commit `dd169204b` (22:10 VN). Bạn là Codex (GPT Astra 6.2, reasoning max) chạy luồng **C2** của SC203 trong worktree `~/Documents/ChatGPT/sc203/.worktrees/lane-c2-method-b`, nhánh `lane/c2-method-b`. Đây là phiên mới; vai trò không đổi. Làm K0 trong khối chung trước, rồi làm theo thứ tự ưu tiên dưới đây, không hỏi lại.

## Đường dẫn của luồng
- Lưu prompt này nguyên văn vào `docs/lanes/c2/REQUEST_C2_v34.md`; sửa `docs/lanes/c2/WAKE_READS.md` cho dòng 1 trỏ tới nó.
- STATE: `docs/lanes/c2/STATE_C2.md`; việc: `NEXT_ACTIONS.md`; thiết kế: `IAD_DESIGN.md`.
- Automation: ID đang dùng của C2 (`sc203-c2-t-th-c`, tên "SC203 C2 tự thức"), trỏ sang chat này. Dòng resume: **"Tiếp tục C2-v34: đọc ~/Documents/ChatGPT/sc203/.worktrees/lane-c2-method-b/docs/lanes/c2/WAKE_READS.md (đầu tiên REQUEST_C2_v34.md), STATE_C2.md, ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md rồi làm tiếp ngay, không hỏi lại."**

## Nhận xét của Claude về phiên trước
Phần kỹ thuật rất tốt: thiết kế adapter rõ, E2 và E3 huấn luyện đúng recipe, checkpoint nằm trên Kaggle. E2 cho tín hiệu đầu: ở w = 1, IAD hơn DFT0 về Mel-SSIM +0,068 [CI95 +0,051; +0,084] trên 4 nguồn. Hai điểm yếu: (a) mọi số mới có trên 4 nguồn; (b) DFT0 có 78,1 triệu tham số học còn IAD có 0,23 triệu, nên chưa biết lợi ích đến từ thông tin trong X hay từ cách huấn luyện. Ngoài ra rất nhiều commit là readback, ledger, admission; v34 bỏ những việc đó (K4).

## Đang chạy, phải thu chứ không chạy lại
- E3 IAD render `hngnguynqucc/sc203-c2-iad-render-e3-p001-r1` (4 nguồn × 5 w). Thu, chạy `verify_iad_render.py` một lần, giao C3 chấm.
- E2 full-vocal do C3 chạy (`vanthinhh/sc203-c3-v33-e2-full-vocal-r1`): chỉ đọc kết quả khi C3 giao.
- E3 IAD checkpoint (SHA `6794d3ff…`) nằm trên Kaggle; không huấn luyện lại vòng 1.

## Việc của C2, theo thứ tự ưu tiên

**1. Render E3 IAD trên toàn DEV_FIT32.** Render cùng checkpoint E3 trên 28 nguồn cohort DEV_FIT196 (C3 đã có consumer cho cohort này) tại w ∈ {0; 0,25; 0,5; 0,75; 1}, gộp với 4 nguồn đang render. Gom thành ít job nhất có thể. Gửi C3 **một** `REQUEST` chấm cho cả 32 nguồn, ghi rõ cần PQ, ViSQOL, endpoint vocal và metric riêng từng loại lỗi. Không chờ C3: làm mục 2 ngay.

**2. Hai đối chứng quy nguyên nhân** (đây là lý do chính của phiên mới, phải có trước G1).
- **IAD-S:** cùng adapter, cùng recipe E3 (2.000 bước, 147 nguồn TRAIN, cùng seed, cùng crop/loss), nhưng đặc trưng đưa vào adapter lấy từ encoder của **S = D(ẑ)** thay vì từ X. Adapter có cùng số tham số và cùng lượng tính toán, chỉ thiếu thông tin riêng của X. Nếu IAD-S bằng IAD thì lợi ích không đến từ X.
- **IAD-shuffle:** chỉ suy luận, dùng checkpoint IAD E3, đưa X của **một nguồn DEV_FIT khác** (cùng độ dài, ghép cố định theo seed). Đo xem adapter có chép nội dung của X vào output không và mức hại khi X sai.
- Thêm cờ `--x-source {x, s_reencode, shuffled}` trong `src/lanes/c2/iad/`, test đơn vị, smoke ngắn, rồi huấn luyện IAD-S và render cả hai trên DEV_FIT32. C2 tự chạy trên account của mình.
- Viết `learn/attribution_controls.md` trước (≥ 3 nguồn, ví dụ cách StableSR, AudioGAR, FlashSR làm ablation đường điều kiện).

**3. Chuẩn bị vòng thiết kế 2 trong lúc chờ điểm** (code, test, smoke trên TRAIN và DEV_FIT; chỉ huấn luyện đầy đủ khi đọc xong `docs/v34/P1_PARETO.md`).
- (a) **Cổng theo loại lỗi từ prompt** (H-C1): embedding của prompt SonicMaster hoặc nhãn loại lỗi → hệ số tin X theo từng tầng adapter. Phải có ablation "không prompt".
- (b) **Đặc trưng vocal từ separator** (H-C2, đây là chỗ hướng của thầy Triết đi vào phương pháp): stem vocal tách từ X → encoder Oobleck đóng băng → nhánh thêm của adapter. Chọn separator theo ghi chú của C4 và thẻ AT2 của A, dựa trên số test60 (HTDemucs, SCNet-small, Mel-Band RoFormer) và thời gian chạy; không dùng test60 để chỉnh. Phải có ablation "không vocal".
- (c) **Nếu PQ của IAD tụt** khi w lớn: chuẩn bị một phương án loss hướng cảm nhận (ví dụ feature-matching với discriminator, hoặc phạt lệch phân phối), có `learn/` trước.
- Chọn vòng 2 dựa trên đường Pareto DEV_FIT32 và tập FOCUS; ghi lý do vào DECISIONS. Tối đa hai vòng thiết kế trước G1 (luật v33).

**4. FREEZE cho G1.** Khi C1 khóa `G1_RULE` và có ứng viên tốt nhất trên DEV_FIT32, gửi `FREEZE` (commit, checkpoint SHA, w vận hành chọn trên DEV_FIT32) cho C1 và C3. Không chọn w bằng DEV_GATE.

**5. Viết dần mục Method** trong `docs/lanes/c2/METHOD_DRAFT_v33.md`: kiến trúc, đối chứng, lý do; câu chữ theo G0 ("we study degradation-aware input conditioning…", không "first").

## Việc giao cho A (qua `AG_QUEUE.md`, không chờ)
Ví dụ: cách các bài gần (FlashSR, BaME, StableSR CFW, AudioGAR) huấn luyện và ablation đường điều kiện; separator nào chạy ổn trên audio đã bị nén hoặc méo; loss cảm nhận dùng cho codec decoder.

## Không làm
Không viết receipt, readback, ledger, admission cho run khám phá; không kiểm lại metadata kết quả của C3/C4; không mở lại Method B nhánh N; không dùng DEV_GATE, CONFIRM, OFFICIAL, test60 để chọn thiết kế; không tự chấm kết quả của mình cho cổng (C3 chấm).

---

## KHỐI CHUNG v34 (giống hệt trong prompt C1, C2, C3, C4)

### K0. Khởi động phiên mới (làm đủ, theo thứ tự, trong lượt đầu tiên)
Đây là **phiên mới** thay cho chat cũ của luồng này. Chat cũ đã được người dùng dừng. Bạn không có trí nhớ của chat cũ: **file trong repo và thư mục điều phối là trí nhớ duy nhất**. Không làm lại việc đã xong.
1. `test -f` các file STOP: `~/Documents/ChatGPT/sc203-lanes/STOP_ALL`, `STOP_Cn` của luồng mình, và `STOP` ở gốc worktree. Có file nào đang tồn tại thì dừng và ghi lý do. Các dòng "dừng", "PAUSED", "chờ" trong handoff hay prompt cũ là lịch sử, không phải lệnh.
2. Đo đĩa (`df -k ~`). Dưới 50 GB là hard stop. Dưới 60 GB không tạo file lớn. (Lúc 22:00 VN 20/11 các lane ghi khoảng 285 GB trống.)
3. `git fetch origin refs/heads/research-v5-panel:refs/remotes/origin/research-v5-panel refs/heads/lane/c2-method-b:refs/remotes/origin/lane/c2-method-b refs/heads/lane/c3-verify:refs/remotes/origin/lane/c3-verify refs/heads/lane/c4-baselines:refs/remotes/origin/lane/c4-baselines`. Đọc `git log -15` của nhánh mình. Push mọi commit local chưa push.
4. Lưu **nguyên văn** prompt này vào file REQUEST v34 của luồng (đường dẫn ở phần riêng). Sửa `WAKE_READS.md` của luồng: dòng đầu là file REQUEST v34; giữ REQUEST v33 làm lịch sử. Từ giờ, chỗ nào trong file v33 trái với v34 thì v34 thắng.
5. Đọc theo thứ tự: STATE, NEXT_ACTIONS, HANDOFF, DECISIONS (dùng `tail`, `grep`), `INBOX_Cn.md` (phần mới từ 20/11 14:00 VN), `ACCOUNT_LEASES.json` (đang version 4). Ghi vào `NEXT_ACTIONS.md` danh sách DONE / IN PROGRESS / NOT STARTED theo bảng K2 và theo file thật. Bảng K2 là ảnh chụp lúc 22:14 VN; file mới hơn thì file thắng.
6. Đối soát Kaggle: liệt kê mọi kernel của luồng ở trạng thái RUNNING, QUEUED, SUBMITTED, COMPLETE chưa thu, bằng API, trên đúng account trong lease của mình. Thu kết quả đã xong. **Không submit lại** một ref đã tồn tại; không submit job nào trước khi đối soát xong.
7. Dispatcher: đúng một process của luồng, chạy dưới `caffeinate -i`. Nếu process cũ còn sống và khỏe thì dùng tiếp, không mở thêm. Không đụng process của luồng khác.
8. Tự thức: trong Codex app, dùng **lại automation ID cũ của luồng** (tên ở phần riêng), đặt ACTIVE, mỗi 15 phút, **trỏ sang chat hiện tại**, nội dung là dòng resume v34 của luồng. Đọc lại cấu hình để chắc đúng một automation cho luồng. Không tạo bản trùng. Nếu không sửa được ID cũ thì tạo một cái mới, tắt cái cũ, ghi vào DECISIONS.
9. Ghi `STATE_Cn` (≤ 20 dòng, ghi đè) và `STATUS_Cn.md` (UTC, ≤ 10 dòng), push, rồi **bắt đầu ngay việc ưu tiên số 1 của luồng trong cùng lượt**.

### K1. Mục tiêu và hướng (không đổi so với v33, chỉ thêm tập FOCUS)
- **Hướng chính D1, giải mã có nhìn input (IAD)**, người dùng chốt 20/11 13:51 VN. Giữ SonicMaster và VAE Oobleck đóng băng; adapter nhỏ trong decoder đọc đặc trưng của input lỗi X; hệ số w ∈ [0,1]; quét w để vẽ đường biên fidelity–quality. Thắng nghĩa là **đẩy đường biên Pareto ra ngoài so với blend X/S ở cùng PQ**, không phải thắng một metric. Nền: perception–distortion (Blau và Michaeli, CVPR 2018).
- **G0 = DIFFERENTIATE** (C1, `docs/v33/G0_NOVELTY.md`): FlashSR, DisCoder, AudioGAR, BaME, StableSR đã có ý gần. Không bao giờ viết "first input-aware decoder". Đóng góp phải đến từ thực nghiệm: vượt blend ở PQ khớp, phụ thuộc loại lỗi, lấy lại lỗi vocal ở tầng VAE, có ablation.
- **Bám định hướng thầy Triết (17/11) và anh Minh Quân (18/11).** Thầy khuyên thử tách vocal và tập trung vài loại lỗi. Anh Quân yêu cầu so 2–3 separator, khoanh vùng 4 phiên bản (X, C, Cv, S) trên dữ liệu chưa thấy. Đã làm: test60 với 3 separator (HTDemucs, SCNet-small, Mel-Band RoFormer) cho thấy tầng VAE và tầng transformer làm hỏng vocal ngang nhau, đều vượt xa sàn separator (`docs/v32/LOCALISATION_INTERPRETATION.md`); Method B tách-rồi-phục-hồi đóng âm tính. Vì nửa lỗi vocal nằm ở VAE, nơi tách nguồn không chạm tới, IAD là bước tiếp theo của chính hướng này. Từ v34:
  - **Tập FOCUS:** claim chính đặt trên 3–5 loại lỗi cộng một panel vocal, do C1 khóa trong `docs/v34/FOCUS_v34.md` theo tiêu chí viết trước (phần C1), chỉ dùng số của các arm baseline. 19 loại còn lại là bảng phụ.
  - **Endpoint vocal theo khung khoanh vùng của anh Quân:** thêm phiên bản thứ 5 là output IAD; đo IAD lấy lại được bao nhiêu phần lỗi vocal của tầng VAE. C3 định nghĩa trong `VOCAL_ENDPOINT_v34.md` trước khi có số vocal của IAD.
- **Không làm lại:** B1, V0, K6, SkipChunk/K-track, test60, Method B nhánh N, G0. Chỉ trích dẫn.

### K2. Ảnh chụp trạng thái lúc 22:14 VN 20/11 (Claude đọc từ GitHub; đối soát lại với file)
| Mục | Trạng thái | Nguồn |
|---|---|---|
| Split theo nguồn, SPLIT_SHA `6ad25f1c…` | DONE, C1 ACK | `docs/v33/G1_RULE.md` |
| G0 | DONE: DIFFERENTIATE, 32 thẻ | `docs/v33/G0_NOVELTY.md` |
| G1_RULE | DRAFT_E0_REQUIRED, gate count 0 | `docs/v33/G1_RULE.md` |
| E0 (4 nguồn): blend α 0,2 − S Mel-SSIM +0,039, Multi-Mel-SNR +0,71 dB; Cv(X) − S PQ −0,68; n PQ-NI ước 238–493 nguồn | DONE thăm dò | `docs/v33/E0_REVIEW.md` |
| E2 oracle IAD và DFT0 (400 bước / 64 nguồn TRAIN), chấm nhanh 4 nguồn / 28 cặp × 5 w; w = 1: IAD − DFT0 Mel-SSIM +0,068 [+0,051; +0,084] | DONE nhanh; full-vocal đang chạy | `docs/v33/E2_REVIEW.md` |
| E3 IAD 2.000 bước / 147 nguồn TRAIN | DONE (C2 `cbfc8625c`) | `docs/lanes/c2/E3_TRAINING_v33.md` |
| E3 IAD render 4 nguồn × 5 w (`hngnguynqucc/sc203-c2-iad-render-e3-p001-r1`) | RUNNING lúc 22:10 | C2 STATE |
| E3 DFT0 2.000 bước / 147 nguồn (vyonle) | RUNNING | C4 STATE |
| BLEND/M1 cohort mới 28 nguồn / 196 cặp / 2.352 output; chấm nhanh 7/7 shard | DONE render; summary cohort chưa có | C3 `a99d30036` |
| POST − S (4 nguồn): Mel-SSIM −0,027, LSD và KL xấu hơn | DONE thăm dò | `docs/v33/BASELINE_REVIEW.md` |
| D3 (tách → SonicMaster từng stem): 2 nguồn / 14 cặp, chưa có điểm vocal/PQ | IN PROGRESS | `docs/lanes/c4/D3_PROBE_NOTE.md` |
| FAD toàn hàm, EXT-r3, BLEND full-s1 | RUNNING | C3 STATE |
| MUSHRA draft, F8 package, VENUES | DRAFT | `docs/v33/` |
| PQ của IAD, đường Pareto, đối chứng không-thông-tin-X cùng kiến trúc | **NOT STARTED** | — |

### K3. Ai sở hữu gì (giữ nguyên v33)
| | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Vai trò | Tích hợp, thống kê, viết bài, luật cổng, merge duy nhất, lease, FOCUS | Phương pháp IAD, ablation, đối chứng IAD-S và IAD-shuffle | Dữ liệu, latent, harness, chấm mọi arm, endpoint vocal, EXT, gói MUSHRA | Baseline (blend, M1, DFT0, POST, SM5, baseline mạnh), D3 |
| Worktree / nhánh | `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel` / `research-v5-panel` | `.worktrees/lane-c2-method-b` / `lane/c2-method-b` | `.worktrees/lane-c3-verify` / `lane/c3-verify` | `.worktrees/lane-c4-baselines` / `lane/c4-baselines` |
| Ghi | mọi path trừ prefix lane | `{docs,scripts,src,tests,outputs}/lanes/c2/` | `.../lanes/c3/` | `.../lanes/c4/` |
| Account | theo `ACCOUNT_LEASES.json` v4 | hngnguynqucc, doanemily, sirvesta128, vientaifjs | vanthinhh, tietietie, cementtttt, tnpham1710, lquangnhtt (chưa READY) | khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269, vyonle |
File lease là sự thật; bảng này chỉ để đối chiếu. Code IAD do C2 sở hữu và có cờ `--no-x`; harness do C3 sở hữu, lane khác dùng ở commit pin.

### K4. Hai tốc độ, viết thành luật đếm được (thay K5 của v33)
Trong ngày 20/11, khoảng 76% commit là "verify, intake, package, receipt, readback, admission", và sau 12 giờ chỉ có số trên 4 nguồn. Luật v34:

**Khám phá (TRAIN, DEV_FIT, mọi việc trước sự kiện cổng):**
1. Bằng chứng của một run chỉ gồm: **một dòng** trong `outputs/lanes/cN/RUNS.csv` (id, claim ID trong CLAIMS_MAP, mục đích, commit, tập, n nguồn, số chính, GPU-giờ thực, Kaggle ref, đường dẫn kết quả) và file kết quả do job sinh ra. Job tự kiểm cơ bản bên trong (đủ file, đủ số dòng, không NaN, source ID khớp split).
2. **Cấm ở giai đoạn khám phá:** file receipt/provenance do lane nhận viết; "admission", "quyền save một lần", "mount audit", rebuild byte-identical, commit chỉ để readback; kiểm lại metadata kết quả của lane khác; tin ACK không gỡ chặn cho ai; tin cấp phát GPU; sổ GPU cần duyệt.
3. Lane nhận dùng thẳng kết quả. Thấy lỗi thật khi dùng thì gửi `FINDING` cho lane sinh ra kèm ví dụ cụ thể.
4. GPU: mỗi lane tự submit trên account trong lease, hỏi Kaggle số session thật (cả QUEUED) và quota trước khi submit, ≤ 2 GPU và ≤ 5 CPU mỗi account. Không có sổ duyệt. Hướng dẫn mềm: khoảng 40 GPU-giờ mỗi ngày mỗi lane; vượt thì gửi `INFO` cho C1, không cần chờ trả lời. Job GPU dài phải checkpoint và resume được.
5. Commit khi có số mới, code mới, kế hoạch hay quyết định mới. Gom lại; mục tiêu ≤ 3 commit mỗi giờ. Không commit nhịp tim (STATUS nằm ngoài git). Có thay đổi thì push trong ≤ 60 phút.
6. Mỗi 2 giờ tự hỏi: hai giờ qua lane có thêm số khoa học mới nào không (n nguồn × arm × metric)? Không có thì ghi lý do vào DECISIONS và chuyển ngay sang việc tạo số.
7. Gate kỹ thuật (parity, sai số số học) không chặn khoa học: lệch nhỏ hơn biên khoa học nhỏ nhất ≥ 1000 lần thì ghi một dòng và đi tiếp. Một clip ngoại lai không đóng hướng nào.

**Sự kiện cổng và xác nhận (DEV_GATE, CONFIRM, OFFICIAL, MUSHRA):** giữ đủ độ chặt v33: C2/C4 gửi `FREEZE` (commit, checkpoint, w/α), C3 chấm bằng harness pin, C1 áp luật đã khóa trước, một bản ghi provenance cho mỗi sự kiện, ghi `GATE_LOG`. **Trước khi một con số vào bài báo**, C3 tính lại nó một lần từ output gốc. Đó là lần kiểm chứng duy nhất cần thiết.

### K5. Điều phối, git, Mac
- Thư mục `~/Documents/ChatGPT/sc203-lanes/`: `PROTOCOL_v33.md` (C1 thêm phụ lục v34), `ACCOUNT_LEASES.json` (C1 sửa), `STATUS_Cn.md` (ghi đè mỗi lần thức), `INBOX_Cn.md` (append-only, `fcntl.flock`). Loại tin dùng: `FINDING`, `REQUEST`, `FREEZE`, `GATE_REQUEST`, `GATE_VERDICT`, `MERGE_READY`, `INFO`. Chỉ trả lời khi tin có câu hỏi hoặc cần gỡ chặn.
- Git: chỉ C1 merge vào `research-v5-panel`; không merge `main`, không PR mới, không force-push, không rebase nhánh đã push. Lane gửi `MERGE_READY` khoảng mỗi 3 giờ hoặc khi một FINDING đổi CLAIMS_MAP, kèm `git diff --name-only origin/research-v5-panel...HEAD`. C1 merge sau khi kiểm prefix, xung đột và test; không kiểm lại bytes. Commit bằng `git -c core.hooksPath=.githooks commit`.
- Mac chỉ điều phối: không tải audio, latent, checkpoint về Mac; dữ liệu nặng nằm trong Kaggle dataset private. Credential Kaggle chỉ đọc, không chép, không in. Gói Python mới cài trong venv riêng `.qa/` của worktree lane.

### K6. Luật khoa học
- Không dùng OFFICIAL hay test60 để chọn hay chỉnh. OFFICIAL chỉ chạy khi F8 có chữ ký nhóm. DEV_GATE tối đa 4 lần cả dự án.
- **DEV_FIT32** = 4 nguồn E2 cộng 28 nguồn cohort DEV_FIT196. Mọi arm khám phá chạy trên đúng 32 nguồn này để so cặp: X, Cv, S, IAD (5 mức w), IAD-S, IAD-shuffle, DFT0, BLEND (lưới α), M1, POST.
- Báo cả fidelity (Mel-SSIM, Multi-Mel-SNR, ViSQOL, LSD, endpoint vocal) lẫn quality (Audiobox PQ, FAD-CLAP, KL), và metric riêng từng loại lỗi của SonicMaster (Bảng 1, 2 của bài): decoder nhìn X có thể chép lại lỗi của X.
- **Sản phẩm số 1 của P1 là đường Pareto trên DEV_FIT32** (trục fidelity × PQ), có IAD theo w, blend theo α, DFT0, M1, S, X. Vì blend α 0,2 đã vượt ngưỡng fidelity so với S, so với S không còn phân biệt được; luật G1 phải so với đường blend ở PQ khớp.
- C3 không công bố bảng theo loại lỗi của IAD trước khi C1 khóa `FOCUS_v34.md` (tính và lưu được, chỉ chưa giao).
- Codex không nghe, không gán nhãn bằng tai. MUSHRA nhỏ với người ngoài nhóm chỉ ở P3, cho hệ thống đã khóa (người dùng cho phép 20/11). Tập ngoài EXT chỉ để đánh giá, kiểm license trước. Huấn luyện chỉ dùng dữ liệu SonicMaster.
- Mọi nguồn TRAIN, DEV_FIT, DEV_GATE đều nằm trong tập SonicMaster đã thấy khi huấn luyện; ghi rõ giới hạn này. Câu "trên nhạc chưa thấy" chỉ dành cho EXT và OFFICIAL.
- Không gửi gì ra ngoài. Không đụng `~/Documents/ChatGPT/zaic`. Chỉ làm SC203.

### K7. Trợ lí Antigravity (một phiên duy nhất cho cả bốn luồng)
- Antigravity (A, Gemini) chạy một phiên chung, thư mục `~/Documents/ChatGPT/sc203-ag-v34/`, ngoài git. A **chỉ làm việc quét rộng có thể kiểm**: văn liệu, repo và weight, license, separator, metric, MUSHRA, venue. A không chạy Kaggle, không ghi vào worktree, không đưa ra số thí nghiệm.
- Hàng đợi chung: `~/Documents/ChatGPT/sc203-lanes/AG_QUEUE.md` (append-only, `fcntl.flock`; C1 tạo nếu chưa có). Mỗi yêu cầu: `AGQ-Cn-<số> | người hỏi | câu hỏi cụ thể | dạng kết quả | độ ưu tiên | ngày`. Mỗi lane tối đa 3 yêu cầu đang mở.
- A giao "thẻ bằng chứng" vào `~/Documents/ChatGPT/sc203-ag-v34/cards/` và ghi một dòng vào `sc203-lanes/AG_OUTBOX.md`. Lane chép thẻ dùng được vào `docs/lanes/cN/ag_import/`, **tự mở 3 nguồn bất kỳ trong lô để kiểm**, sai thì gửi một vòng sửa duy nhất rồi tự làm phần còn lại.
- **Không bao giờ đứng chờ A.** Gửi yêu cầu xong làm việc khác ngay. Thẻ của A là gợi ý để kiểm, không phải bằng chứng.

### K8. Những lần dừng trước đây và luật tương ứng
| Đã xảy ra | Luật bây giờ |
|---|---|
| Làm theo dòng "stop" cũ trong handoff (18/11) | Chỉ file STOP đang tồn tại, hoặc tin người dùng mới hơn prompt này, mới là lệnh dừng |
| Đứng yên sau compaction ("chờ yêu cầu") | Đọc lại WAKE_READS, STATE, INBOX rồi làm tiếp trong cùng lượt; cấm dòng cuối "đang chờ" |
| Kết thúc lượt khi còn việc hoặc khi Kaggle đang chạy | Còn việc làm được trong NEXT_ACTIONS thì không kết thúc lượt; dòng cuối STATE là `END_REASON=` thuộc: `ACTIVE_WORK`, `ALL_WORK_BLOCKED_SEE_BLOCKED_MD`, `HARD_STOP_<lý do>` |
| Đứng yên khoảng 10 giờ vì đợi trợ lí hoặc lane khác (19/11) | Không bao giờ đợi A hay lane khác; luôn có việc học, code, test, viết |
| Nhiều giờ không push (19/11, 20/11) | Push trong 60 phút sau thay đổi; mỗi lần thức ghi UTC vào STATUS_Cn |
| Người dùng tắt Mac (19/11) | Khi thức: STOP → đĩa → push → đối soát job qua API → đúng một dispatcher → cùng automation ID |
| Deadlock vì gate kỹ thuật tolerance 0 (18/11) | K4 mục 7 |
| Trôi ưu tiên vì một ngoại lai (18/11) | Chẩn đoán trong lượt, không đổi hướng |
| Hướng tốt bị bỏ vì hạ tầng (FGD 11/11) | 3 cách khắc phục khác nhau, rồi ghi BLOCKED và `INFO` cho C1; không đóng hướng khoa học vì hạ tầng |
| Prereg dẫn tới "không làm gì" (nhánh N, 20/11) | Luật cổng luôn có nhánh hành động (GO, ITERATE, KILL → D2) |
| **Nghi thức quay lại: 76% commit là receipt và kiểm chéo, 12 giờ ra 4 nguồn (20/11)** | K4; mỗi 2 giờ tự hỏi đã có số mới chưa |
| **Automation không giao tin vì lượt quá dài, có lần lỗi "model capacity" (20/11)** | Automation là lưới an toàn: kiểm cấu hình mỗi lần thức, không tạo bản trùng; lỗi capacity thì ghi một dòng và làm tiếp |
| Dừng nhầm vì thấy tên dự án khác (15/11) | Thấy không có nghĩa là dùng; chỉ hard stop ở K10 |
| Hỏi người dùng thay vì tự quyết | Ghi DECISIONS rồi làm tiếp; chỉ hỏi ở hard stop |

### K9. Chống mất ngữ cảnh, học trước khi làm, cách viết
- File là bộ nhớ: `STATE_Cn` (≤ 20 dòng, ghi đè), `NEXT_ACTIONS.md`, `DECISIONS.md`, `LEARNING_v33.md` (viết tiếp), `HANDOFF.md`, `WAKE_READS.md`. Đọc lại WAKE_READS, STATE, INBOX: mỗi lần thức, sau compaction, sau khoảng trống 15 phút, trước khi tiêu GPU, trước khi báo số. Không lấy số, path, SHA từ trí nhớ. Đọc nhẹ bằng `tail`, `grep`.
- Mỗi 2 giờ kiểm trôi hướng: việc đang làm lấp ô nào trong `docs/v33/CLAIMS_MAP.md`? Không lấp ô nào thì dừng việc đó.
- **Học trước khi làm (teacher mode):** mỗi hạng mục mới có `docs/lanes/cN/learn/<hạng mục>.md` (≤ 1 trang, ≥ 3 nguồn gồm một bài báo và một bản cài đặt; điều học được; áp dụng hay không và vì sao). Khoảng 10% công của hạng mục, không phải gate. Tự tìm nguồn: bài báo, GitHub, tài liệu, Reddit, X, Zhihu, CSDN, Bilibili. Phần quét rộng giao cho A qua `AG_QUEUE.md`.
- **Viết cho người đọc:** tiếng Việt câu đầy đủ, câu đầu là kết luận, số trong bảng có n nguồn và CI95, kèm đường dẫn file kết quả. Cấm viết nén dính chữ (ví dụ "đãpushf29384cf0c").

### K10. Hard stop (chỉ những mục này)
Chạy OFFICIAL khi F8 còn trống; đọc hay chỉnh dựa trên test60 hoặc OFFICIAL; làm việc ngoài SC203; xóa evidence chưa có backup; publish, merge vào `main`, tạo PR mới, force-push; đĩa dưới 50 GB; có file STOP đang tồn tại; ghi ra ngoài prefix của mình; submit trên account không thuộc lease của mình.
