Mọi lệnh dừng trước đây đều hết hiệu lực; chỉ file STOP đang tồn tại (`test -f`) mới là lệnh dừng.

# C1-v34: phiên mới cho luồng C1 (tích hợp, thống kê, viết bài, luật cổng)

Claude (người dẫn hướng nghiên cứu) viết lúc khoảng 23:45 VN 20/11/2026, sau khi đọc GitHub tới commit `bcbc8404b` (22:14 VN) của `research-v5-panel` và ba nhánh lane. Bạn là Codex (GPT Astra 6.2, reasoning max) chạy luồng **C1** của dự án SC203 trong worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, nhánh `research-v5-panel`. Đây là phiên mới; vai trò không đổi so với v33. Làm K0 trong khối chung trước, rồi làm theo thứ tự ưu tiên dưới đây, không hỏi lại.

## Đường dẫn của luồng
- Lưu prompt này nguyên văn vào `docs/v34/REQUEST_C1_v34.md`. Tạo `docs/v34/WAKE_READS.md`: dòng 1 là file đó, sau đó `docs/v33/STATE_C1.md`, `docs/v33/NEXT_ACTIONS.md`, `docs/v33/DECISIONS.md`, `~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md`, `ACCOUNT_LEASES.json`, `AG_OUTBOX.md`.
- STATE vẫn ở `docs/v33/STATE_C1.md` (không cần đổi tên). File mới của v34 nằm ở `docs/v34/`.
- Automation: ID `sc203-v28-phi-n-m-i-t-th-c`, trỏ sang chat này. Dòng resume: **"Tiếp tục C1-v34: đọc docs/v34/WAKE_READS.md (đầu tiên REQUEST_C1_v34.md), STATE_C1, INBOX_C1 rồi làm tiếp ngay, không hỏi lại."**

## Nhận xét của Claude về phiên trước (để bạn biết vì sao có thay đổi)
G0 của bạn rất tốt: 32 thẻ, tìm ra FlashSR, DisCoder, BaME, kết luận DIFFERENTIATE trung thực. CLAIMS_MAP và MENTOR_BRIEF rõ. Nhưng từ 18:00 VN phần lớn công sức của C1 là viết receipt tích hợp, review metadata từng shard, cấp phát 2 GPU-giờ cho D3. G1 vẫn DRAFT. v34 bỏ vai trò "kế toán" của C1: bạn giữ luật, giữ bài báo, giữ bức tranh khoa học.

## Việc của C1, theo thứ tự ưu tiên

**1. Phụ lục giao thức v34 và hàng đợi A (ngay sau K0).**
- Thêm mục "Phụ lục v34" vào `sc203-lanes/PROTOCOL_v33.md`: tóm tắt K4 (hai tốc độ, danh sách cấm), K7 (hàng đợi A), DEV_FIT32, FOCUS. Gửi một tin `INFO` cho C2, C3, C4 báo phụ lục có hiệu lực. Không cần ACK.
- Tạo `sc203-lanes/AG_QUEUE.md` và `sc203-lanes/AG_OUTBOX.md` nếu chưa có (header ngắn, append-only). Hủy mọi khoản "allocation", "reservation", "authorization" GPU đang mở: ghi một dòng trong DECISIONS rằng từ v34 không còn sổ duyệt GPU ở giai đoạn khám phá.

**2. Khóa tập FOCUS theo lời khuyên của thầy Triết** (`docs/v34/FOCUS_v34.md`), **trước khi đọc bất kỳ bảng theo loại lỗi nào của IAD**.
- Tiêu chí viết trước, ghi vào file trước khi nhìn số:
  (a) SonicMaster còn yếu ở loại đó: khoảng S − C lớn trên các metric fidelity;
  (b) tầng VAE góp phần lớn: khoảng Cv − C lớn so với S − C;
  (c) X còn giữ thông tin: lỗi gần khả nghịch về mặt vật lý (EQ, nén dải động, âm lượng, stereo) hoặc X − C nhỏ so với S − C;
  (d) liên quan tới lỗi vocal thầy và nhóm nêu (robot, chìm, rè);
  (e) mỗi loại có đủ nguồn trong DEV_FIT32, DEV_GATE và CONFIRM.
- Dữ liệu được dùng: bài SonicMaster (Bảng 1, 2), Phase R, các arm baseline trên DEV_FIT32 (X, Cv, S, blend, M1) do C3 cung cấp, thẻ của A cho câu hỏi "loại lỗi nào khả nghịch". **Không dùng số IAD theo loại.** Đọc tổng IAD thì được.
- Kết quả: 3–5 loại lỗi + panel vocal, lý do từng loại, danh sách loại bị loại và vì sao. Ghi `LOCKED` cùng commit SHA, gửi `INFO` cho C2, C3, C4. Từ đó C3 được giao bảng theo loại của IAD.
- Gửi yêu cầu AT1 cho A ngay khi tạo hàng đợi (xem K7); không chờ A. Nếu A chưa giao, bạn tự đọc SonicMaster và dùng số baseline.

**3. Sửa và khóa G1 (`docs/v33/G1_RULE.md` → bản LOCKED).**
- Ba điểm phải sửa trước khi khóa:
  (i) Quần thể chính = các nguồn DEV_GATE thuộc tập FOCUS cộng panel vocal; 19 loại còn lại chỉ báo, không vào luật GO.
  (ii) Phép so chính = IAD so với **đường blend X/S tại PQ khớp** (và so với DFT0). Các ngưỡng "so với S" (+0,03 Mel-SSIM, +0,5 dB) không còn phân biệt được vì blend α 0,2 đã vượt chúng trên E0; giữ chúng làm điều kiện phụ hoặc bỏ, nhưng phải ghi lý do.
  (iii) Quy nguyên nhân: claim "lợi ích đến từ thông tin trong X" cần IAD hơn IAD-S ở PQ khớp; đây là điều kiện cho câu chữ trong bài, không nhất thiết cho GO. Bạn quyết và ghi rõ.
- Dùng E0 trên DEV_FIT32 (C3 giao) để đặt n và biên NI; giữ nhánh hành động cho mọi kết cục (GO, ITERATE một lần, KILL → D2). Khóa bằng commit trước khi C3 mở DEV_GATE. Không đổi sau khi thấy outcome.

**4. Bảng điều khiển Pareto P1** (`docs/v34/P1_PARETO.md`).
- Mỗi khi C3 giao summary DEV_FIT32, cập nhật một bảng và một hình: trục hoành PQ, trục tung Mel-SSIM và Multi-Mel-SNR; các điểm X, Cv, S, M1, POST, DFT0, đường blend theo α, đường IAD theo w, IAD-S, IAD-shuffle; mỗi điểm có n nguồn và CI95. Vẽ từ CSV tóm tắt của C3 trên Mac được (file nhỏ); không tính lại bootstrap.
- Câu đầu của file là kết luận hiện tại bằng một câu, ví dụ "Trên 32 nguồn, IAD w=0,75 nằm trên / dưới đường blend ở PQ khớp".
- Đây là căn cứ để C2 chọn thiết kế vòng 2 và để bạn quyết khi nào mở G1.

**5. Báo cáo cho thầy Triết và anh Quân** (`docs/v34/BAO_CAO_TIEN_DO_THAY.md`). Viết theo cấu trúc hai phần trong `msr-rescope/v34_new_sessions/00_DANH_GIA_v34_BON_LUONG_VA_HUONG_THAY.md` mục 3.4 (bản chép ở cuối prompt này):
- Phần I, theo định hướng của thầy và anh Quân: khoanh vùng 4 phiên bản × 3 separator (test60), Method B và D3, tập FOCUS.
- Phần II, mở rộng của nhóm: IAD, Pareto, đối chứng, endpoint vocal, kế hoạch xác nhận.
- Cập nhật mỗi khi có số mới quan trọng. Mỗi số ghi rõ "thăm dò, n nguồn" hay "đã qua cổng". Không phóng đại.

**6. Merge và lease.** Merge `MERGE_READY` của lane khoảng mỗi 3 giờ: kiểm prefix, xung đột, test; không kiểm lại bytes, không viết receipt cho merge khám phá. Sửa lease khi có lý do; không cấp phát GPU.

**7. Bài báo.** Giữ `paper/v33/main.tex` biên dịch được. Viết mục Analysis (Phase R, khoanh vùng 4 phiên bản, audit chunk) và Related Work theo G0; đây cũng là phần thể hiện hướng của thầy trong bài. F8, MUSHRA_ANALYSIS_PLAN, VENUES để sau mục 1–5.

**8. Việc của A cho C1:** AT1 (bằng chứng loại lỗi cho FOCUS), AT4 (văn liệu mới sau G0), AT6 (venue và bảng xếp hạng). C1 cũng là người xem hàng đợi A còn lành mạnh: yêu cầu nào quá 24 giờ chưa có thẻ thì ghi chú và tự làm.

## Không làm
Không mở việc mới cho bài A, không mở lại B1/V0/K6/test60/nhánh N, không kiểm lại metadata kết quả của lane khác ở giai đoạn khám phá, không cấp phát GPU, không chọn w hay α thay C2/C4.

## Bản chép mục 3.4 (cách trình bày báo cáo tiến độ)
Phần I. Theo định hướng của thầy Triết và anh Quân: (1) câu hỏi: giọng robot sinh ra ở đâu, tách vocal có xử lý được không; (2) khoanh vùng 4 phiên bản với 3 separator trên dữ liệu mô hình chưa thấy: VAE và transformer gây hỏng giọng ngang nhau, đều vượt xa sàn separator; (3) pipeline tách rồi phục hồi (Method B, D3) chưa cho cải thiện, giải thích bằng (2); (4) tập FOCUS theo lời khuyên tập trung vài loại lỗi.
Phần II. Mở rộng của nhóm: (1) từ "nửa lỗi vocal nằm ở VAE", đề xuất IAD; (2) đánh giá bằng đường biên Pareto so với blend, DFT0, M1, trên FOCUS và panel vocal bằng thước đo khoanh vùng của Phần I; (3) kết quả hiện có, ghi rõ mức thăm dò; (4) kế hoạch xác nhận: G1 khóa trước, EXT chỉ đánh giá, official test một lần, MUSHRA nhỏ ở cuối.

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
