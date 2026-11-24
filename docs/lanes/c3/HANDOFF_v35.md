Mọi lệnh dừng trước đây đều hết hiệu lực; chỉ file STOP đang tồn tại (`test -f`) mới là lệnh dừng.

# HANDOFF v35: kế hoạch khi Claude vắng mặt (dán vào chat đang chạy của C1, C2, C3, C4)

Claude viết sáng 21/11/2026 (giờ VN). Claude sẽ vắng một thời gian. **Không mở phiên mới, không đổi vai trò.** Prompt v34 vẫn có hiệu lực; chỗ nào trái nhau thì bản này thắng. Lưu nguyên văn vào `docs/v35/HANDOFF_v35.md` (C1) hoặc `docs/lanes/cN/HANDOFF_v35.md` (lane), thêm vào dòng 1 của `WAKE_READS.md`, rồi làm tiếp ngay.

**Tự kiểm trạng thái:** bản này không ghi số. Trước khi làm, tự đọc commit mới nhất của cả 4 nhánh, STATE, NEXT_ACTIONS, INBOX, P1_PARETO, FOCUS, G1_RULE, D3_VERDICT. File thắng trí nhớ.

## 1. Bối cảnh
- **Đề tài:** cải tiến SonicMaster (phục hồi/master nhạc bằng flow matching trong latent VAE Oobleck, 19 loại lỗi, 5 nhóm). Đích: bài A*/A, chính là **ISMIR 2027** (abstract khoảng 09/03, full khoảng 16/03/2027, tự kiểm lại hạn).
- **Hướng chính D1, chốt 20/11:** giải mã có nhìn input (IAD). SonicMaster và VAE đóng băng, adapter nhỏ trong decoder đọc đặc trưng của input lỗi X, núm w. **Thắng = đẩy đường Pareto fidelity–PQ ra ngoài đường blend X/S tại PQ khớp**, có đối chứng chứng minh lợi ích đến từ X (IAD-S, IAD-shuffle).
- **Định hướng người hướng dẫn:** thầy Triết khuyên tách vocal và tập trung vài loại lỗi; anh Minh Quân yêu cầu khoanh vùng 4 phiên bản (X, C, Cv, S) bằng 2–3 separator trên dữ liệu chưa thấy. Dự án giữ cả hai: tập **FOCUS** (đã khóa) là quần thể chính, endpoint vocal theo khung khoanh vùng của anh Quân, IAD là phiên bản thứ 5.
- **Đã đóng, chỉ trích dẫn, không mở lại:** B1, V0, K6, SkipChunk/K-track (upstream PR5 đã sửa), test60 (khoanh vùng: VAE và transformer đều làm hỏng vocal vượt sàn separator, không tầng nào trội; **không viết "VAE gây một nửa lỗi"**), Method B nhánh N, G0 = DIFFERENTIATE (**không viết "first"**).
- **Luật cố định:** huấn luyện chỉ dùng dữ liệu SonicMaster; tập ngoài EXT chỉ để đánh giá; Codex không nghe; MUSHRA nhỏ với người ngoài chỉ ở cuối, cho hệ đã khóa; DEV_FIT là dữ liệu mô hình đã thấy, chỉ EXT và OFFICIAL được gọi là "chưa thấy"; compute toàn bộ trên Kaggle (không giới hạn, ≤ 2 GPU và 5 CPU mỗi account, đúng lease), Mac chỉ điều phối.

## 2. Việc của 4 lane
| Lane | Vai trò | Việc tiếp theo |
|---|---|---|
| **C1** tích hợp, luật cổng, viết bài, merge duy nhất | Giữ P1_PARETO, FOCUS, G1_RULE, bài báo 6+1 trang, báo cáo cho thầy | (1) Khóa G1 ngay khi đủ E0: quần thể FOCUS ∪ vocal, so với blend tại PQ khớp và DFT0, đặt trước cách xử lý lượt bootstrap không có giao PQ (tính là không thành công) và báo tỷ lệ có giao. (2) Áp luật khi C3 chấm DEV_GATE. (3) Giữ `BAO_CAO_TIEN_DO_THAY.md` hai phần. (4) Quản lý `BLOCKED_FOR_BAO.md` (mục 4). |
| **C2** phương pháp IAD | E3, IAD-S, shuffle, vòng thiết kế 2 | (1) Khi P1 đủ 32 nguồn: chọn điểm vận hành trên DEV_FIT, gửi FREEZE. (2) Song song, **không chờ**: code và smoke vòng 2. Chỉ còn **một** vòng trước G1; được chạy tối đa 2 ứng viên song song (H-C1 cổng theo prompt; nhánh đặc trưng vocal từ separator theo hướng thầy Triết), chọn bằng Pareto tại PQ khớp trên FOCUS theo luật viết trước, có ablation không-prompt và không-vocal. (3) Viết Method draft. |
| **C3** dữ liệu, chấm điểm, kiểm chứng độc lập | Nhà máy điểm DEV_FIT32, endpoint vocal, latent DEV_GATE, EXT | (1) Hoàn tất các arm còn thiếu trên 32 nguồn (blend đủ lưới, DFT0, POST, ViSQOL, endpoint vocal 3 separator). (2) E0 cho C1 khóa G1. (3) Latent DEV_GATE; chỉ chấm gate khi có G1 LOCKED và FREEZE. (4) EXT chỉ đánh giá, kiểm license. (5) Là **người review thay Claude** (mục 3). |
| **C4** baseline và D3 | Blend, M1, DFT0, POST, baseline mạnh, D3 | (1) Đủ mọi baseline trên đúng 32 nguồn, FREEZE trước G1. (2) **D3:** v34 yêu cầu verdict trên ≥ 10 nguồn vocal. Nếu verdict hiện có dưới 10 nguồn thì chạy một lần panel ≥ 10 nguồn (chỉ suy luận, đúng cấu hình cũ, đúng luật cũ), ghi verdict cuối, rồi đóng hẳn. Đây là kết quả cần cho báo cáo với thầy. (3) Một baseline mạnh cho FOCUS (Apollo, AudioSR/FlashSR hoặc tương đương), chỉnh chỉ trên DEV_FIT, ghi cả thất bại. |
| **A** Antigravity (một phiên) | Quét rộng có nguồn qua `AG_QUEUE.md` / `AG_OUTBOX.md` | Lane kiểm 3 nguồn mỗi lô, tối đa một vòng sửa. Không bao giờ đứng chờ A. |

## 3. Hướng phát triển và luật quyết định (để tự đi tiếp khi không có Claude)
1. **P1 đủ 32 nguồn** → chọn điểm vận hành trên DEV_FIT (ứng viên ưu tiên là w nhỏ, nơi PQ gần S; w lớn thì kiểm guard KL, FAD).
2. **Vòng 2** (một vòng, ≤ 2 ứng viên) → chọn theo Pareto tại PQ khớp trên FOCUS, luật viết vào DECISIONS trước khi xem số.
3. **G1** (DEV_GATE, tối đa 4 lần cả dự án): **GO** → G2 (Pareto trên các loại FOCUS + panel vocal + ablation IAD-S, shuffle, không-prompt, không-vocal) rồi CONFIRM một lần. **ITERATE** một lần. **KILL** → D2: bài phân tích (khung khoanh vùng của thầy và anh Quân + Phase R + kết quả âm có kiểm chứng).
4. **EXT** đánh giá hệ đã khóa. **OFFICIAL** một lần, chỉ khi F8 có chữ ký nhóm. **MUSHRA** ở cuối.
5. Tiền phê duyệt (11/11): Codex được tự đổi hướng nếu chắc chắn, đã kiểm và qua cổng; riêng chuyển D1 → D2 chỉ đi qua luật KILL của G1.

## 4. Khi Claude vắng: tự review và việc cần Bảo
- **C3 là người review độc lập.** Trước khi một con số vào bài báo hoặc báo cáo cho thầy, C3 tính lại một lần từ output gốc. Số thăm dò không đưa vào bài báo từng con một; C1 cập nhật bài theo mốc (P1 đủ 32 nguồn, sau G1, sau CONFIRM).
- **Khoảng mỗi 12 giờ**, C1 ghi một mục vào `docs/v35/SELF_REVIEW.md`, 5 câu: (a) có số khoa học mới nào (n nguồn × arm × metric)? (b) việc đang làm lấp ô nào trong CLAIMS_MAP? (c) tỷ lệ commit nghi thức so với commit có số? (d) luật cổng có bị đổi sau khi thấy outcome không? (e) việc nào cần Bảo? C3 đọc và ghi một dòng đồng ý hoặc phản đối.
- **Việc cần Bảo** ghi vào một chỗ duy nhất `docs/v35/BLOCKED_FOR_BAO.md` (C1 giữ; lane gửi `REQUEST` cho C1), mỗi mục: việc gì, vì sao cần người, phương án đề xuất, việc khác đang làm trong lúc chờ. Ví dụ: chữ ký F8, quyền dùng nhạc EXT chưa rõ license, tuyển người nghe MUSHRA, câu hỏi bảng xếp hạng A*/A (CORE, CCF hay SCImago) cho thầy Triết. Ghi xong thì **làm việc khác ngay**.

## 5. Những lần dừng trước đây và luật tương ứng
| Đã xảy ra | Luật |
|---|---|
| Làm theo dòng "stop" cũ | Chỉ file STOP đang tồn tại hoặc tin người dùng mới hơn bản này |
| Đứng yên sau compaction | Đọc lại WAKE_READS, STATE, INBOX, làm tiếp trong cùng lượt; cấm dòng cuối "đang chờ" |
| Kết thúc lượt khi còn việc / Kaggle đang chạy | `END_REASON` chỉ là `ACTIVE_WORK`, `ALL_WORK_BLOCKED_SEE_BLOCKED_MD`, `HARD_STOP_<lý do>` |
| **Đợi lane khác hoặc A rồi ghi ALL_WORK_BLOCKED** | Đợi một lane khác không phải là bị chặn. Luôn có việc: code và test vòng 2, viết bài, `learn/`, chuẩn bị FREEZE, ablation. Chỉ ghi ALL_WORK_BLOCKED khi mọi việc trong NEXT_ACTIONS cần người dùng |
| Nghi thức (receipt, kiểm chéo metadata, sổ GPU) chiếm phần lớn commit | Luật K4 v34; ≤ 3 commit mỗi giờ; mỗi 2 giờ tự hỏi đã có số mới chưa |
| Verdict trên n nhỏ hơn luật đã ghi | Áp đúng n của luật; nếu chưa đủ thì ghi "tạm thời" |
| Nhiều giờ không push; người dùng tắt Mac | Push ≤ 60 phút sau thay đổi; khi thức: STOP → đĩa → push → đối soát job qua API → đúng một dispatcher dưới `caffeinate -i` → cùng automation ID |
| Gate kỹ thuật deadlock; một ngoại lai đổi ưu tiên; hạ tầng giết hướng tốt | Lệch < biên khoa học 1000 lần thì đi tiếp; chẩn đoán ngoại lai trong lượt; 3 cách khắc phục rồi BLOCKED |
| Dừng nhầm vì thấy tên dự án khác; hỏi người dùng thay vì quyết | Thấy không phải là dùng; ghi DECISIONS rồi làm tiếp |

## 6. Chống mất ngữ cảnh và tự thức
- File là bộ nhớ: STATE (≤ 20 dòng, ghi đè), NEXT_ACTIONS, DECISIONS, HANDOFF, WAKE_READS. Đọc lại mỗi lần thức, sau compaction, sau 15 phút trống, trước khi tiêu GPU, trước khi báo số. Không lấy số, path, SHA từ trí nhớ.
- Tự thức chỉ bằng **scheduler có sẵn**: Codex app Automation mỗi 15 phút (đúng một automation mỗi lane, trỏ vào chat hiện tại, dòng resume v34 + "đọc HANDOFF_v35"); Antigravity dùng recurring task. Không script canh, không vòng sleep.
- Học trước khi làm: hạng mục mới có `learn/<hạng mục>.md` (≥ 3 nguồn), tự tìm nguồn.
- Viết tiếng Việt câu đầy đủ, câu đầu là kết luận, số kèm n nguồn và CI95.

## 7. Hard stop (chỉ những mục này)
Chạy OFFICIAL khi F8 trống; chọn hay chỉnh dựa trên test60/OFFICIAL; làm việc ngoài SC203 (không đụng `~/Documents/ChatGPT/zaic`); xóa evidence chưa backup; publish, gửi ra ngoài, merge `main`, tạo PR mới, force-push; đĩa dưới 50 GB; file STOP đang tồn tại; ghi ngoài prefix; submit trên account ngoài lease.
