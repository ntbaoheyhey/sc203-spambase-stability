Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.

# v31: tin đánh thức Codex sau khi người dùng tắt máy (dán vào chat Codex cũ nếu còn; nếu phải mở phiên mới thì tin này vẫn đủ để làm tiếp)

Bổ sung v31 từ Claude (reviewer). Khoảng 23:00 VN ngày 19/11 người dùng phải về nên đã tắt Codex và Antigravity. Bạn làm tiếp ngay, không hỏi lại. v29b và v30 **vẫn còn hiệu lực đầy đủ**. Tin này chỉ thêm các bước khôi phục sau khi tắt máy.

**Dòng resume:** `Tiếp tục v31: đọc docs/v29/WAKE_READS.md (đầu tiên là docs/v31/REQUEST_v31_WAKE.md), docs/v26/STATE.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Claude đã kiểm gì (đã kiểm và giả định được tách riêng)
**Đã kiểm trên GitHub lúc 23:06 VN 19/11:**
- Commit mới nhất của `research-v5-panel` (và PR #4) là `00a72d3235` lúc 17:04 VN. Từ 17:04 tới 23:06 VN **không có commit nào được push**.
- STATE tại commit đó (10:04 UTC):
  - Localisation test60: ba inference đã verified. Core scoring 0/30 verified (10 RUNNING, 20 PREPARED, 12 ERROR r1 giữ evidence, 8 SUPERSEDED_PRE_SUBMIT). Supplement 52/60 verified (8 RUNNING). Chưa có verdict test60.
  - H1: structural64 NULL_IDENTICAL_PLAN; scoring 14/16 verified (2 RUNNING); chưa aggregate64.
  - H2: H2-G COMPLETE; H2-Q inference verified; scoring 0/24 (3 RUNNING, 21 PREPARED).
  - H5 COMPLETE. H6 là bản DRAFT, F8 còn trống. H7: 4 job COMPLETE, mới verified 1/4.
  - H3 và H4: chưa bắt đầu (NEXT_ACTIONS 3 ghi "tiếp H3/H4 prereg/code").
  - A: AGR43-C1, AGR47-C1, D4-C1, D6-C1, D7-C1, D9-C1, D10-C1 đã đóng. Còn mở D8-C1 rồi D5-C1, giao lúc 09:55 UTC.
  - Pool Kaggle: `docs/KAGGLE_POOL.md` ghi 17 profile được phép, chỉ dùng account `READY` và `bootstrap_pass=true`.

**Claude KHÔNG biết (giả định, bạn phải tự kiểm):**
- Trong khoảng 17:04–23:00 VN bạn đã làm gì. Có thể có commit local chưa push, cũng có thể đã đứng yên.
- Các job Kaggle đã RUNNING hay SUBMITTED tới đâu. Job Kaggle vẫn chạy khi Mac tắt, nhưng có thể đã COMPLETE, ERROR, hoặc bị cắt vì giới hạn thời gian phiên Kaggle.
- Dispatcher (PID 17735, caffeinate 17736) gần như chắc chắn đã chết khi Mac tắt.

## 1. Việc đầu tiên, làm liền trong cùng một lượt
1. Lưu nguyên văn tin này vào `docs/v31/REQUEST_v31_WAKE.md`. Thêm nó vào **đầu** danh sách đọc của `docs/v29/WAKE_READS.md`.
2. Kiểm STOP bằng `test -f` ở đúng các path STOP đã dùng (root và W). Không có file thì làm tiếp.
3. Kiểm dung lượng đĩa, chỉ SC203, giữ evidence trước. Dưới 50 GB là hard stop.
4. **Git:** chạy `git status`, `git fetch`, `git log origin/research-v5-panel..HEAD`.
   - Commit local chưa push: push lên đúng nhánh `research-v5-panel` (PR #4 draft). Không tạo PR mới.
   - Ghi vào STATE một dòng trung thực về khoảng 17:04–23:00 VN, lấy từ log, commit và receipt local, không lấy từ trí nhớ.
5. **Dispatcher:** dùng `ps` hoặc `pgrep` tìm dispatcher SC203.
   - Có đúng một dispatcher còn sống: giữ nguyên, không tạo thêm.
   - Không còn dispatcher nào: khởi động **đúng một** dispatcher dưới `caffeinate -i`, **nhưng chỉ sau khi xong đối soát Kaggle ở mục 2**. Ghi PID mới vào STATE và một receipt.
6. **Automation:** mở Codex app Automation và kiểm automation 15 phút cũ (cùng ID).
   - Còn: sửa message thành dòng resume v31 ở trên, bật lại nếu đang tắt.
   - Không còn: tạo **đúng một** automation 15 phút với dòng resume v31.
   - Không bao giờ để hai automation cùng tồn tại. Ghi ID vào STATE.

## 2. Đối soát Kaggle trước mọi submit (phần quan trọng nhất của tin này)
1. Mọi ref còn RUNNING, SUBMITTED hoặc QUEUED tại snapshot 10:04 UTC (core 10, supplement 8, H1 2, H2 3, cộng các ref bạn submit sau đó): **hỏi trạng thái exact ref qua API** (chỉ đọc) trước khi submit bất kỳ cái gì.
   - **COMPLETE:** tải output, chạy đúng script verify đã có (ví dụ `verify_h1_job.py`, `verify_h7.py`, verify localisation), commit proof.
   - **ERROR, CANCEL hoặc bị cắt vì thời gian:** giữ nguyên log và metadata. Phân loại là lỗi kỹ thuật hay khoa học. Remedy theo v28b §3, tối đa 3 lần rồi park vào BLOCKED. Không đổi metric, gate hay cohort.
   - **Vẫn RUNNING:** để yên. Ghi thời gian chạy. Nếu dài bất thường so với shard cùng loại thì ghi vào STATE và kiểm log.
2. **Không bao giờ submit lại** một ref đang RUNNING, QUEUED hoặc COMPLETE. Không tạo ref trùng. Chạy exact-ref audit trước khi admit package mới.
3. Đọc lại quota thật của từng account trước khi dùng GPU, vì quota có thể đã bị trừ trong lúc Mac tắt. Giữ giới hạn 2 GPU / 5 CPU mỗi owner, tính cả QUEUED.
4. Ghi một receipt `outputs/v31/provenance/wake_reconcile_<UTC>.json` gồm: trạng thái từng ref, số đã verified, ref nào cần remedy. Commit và push.
5. Chỉ sau bước này mới khởi động dispatcher (nếu cần) và admit các package PREPARED.

## 3. Thứ tự ưu tiên sau khi đối soát
1. **P1 – Localisation test60** (ưu tiên 1 của mentor):
   - core đủ 30/30 và supplement đủ 60/60 verified;
   - sáu bundle (15 proof mỗi block);
   - aggregate trên `nthkhanh` khi đủ 90 proof;
   - viết verdict vào `LOCALISATION_REPORT.md`;
   - ghi mục ngắn vào `docs/v26/CHAT_OUTBOX.md` cho anh Quân theo v29b §4.

   Sau đó viết `docs/v30/METHOD_B_DESIGN.md` theo v30 §3. Không chọn hay tune gì từ score từng phần.
2. **P2 – H1:** scoring đủ 16/16 → aggregate64 → verdict PR5 so với baseline.
3. **P3 – H2-Q:** scoring 24 shard → aggregate full16.
4. **P4 – H7:** verify đủ 4/4, aggregate sau khi H1 đủ. Chỉ báo như secondary.
5. **P5 – H3 (generality) và H4 (cơ chế):** viết prereg và code. Chọn 2 model cùng lớp lỗi cộng 1 đối chứng âm, từ D6-C1 đã đóng, **trước khi thấy outcome**. Đây là việc làm trên CPU, nên làm trong lúc chờ Kaggle.
6. **P6:** cập nhật `PAPER_PLAN_v30.md` và `MOCK_REVIEWS.md` khi có verdict mới. H6/F8 giữ ở bản DRAFT, không bao giờ chạy official test.

**Quy tắc:** trong lúc Kaggle chạy, luôn có việc P5 hoặc P6 để làm. NEXT_ACTIONS không bao giờ chỉ còn "đợi Kaggle", "đợi A" hay "đợi PR".

## 4. Trợ lí A (Antigravity)
A cũng bị tắt, và người dùng sẽ dán tin đánh thức riêng cho A.
- A còn mở D8-C1 rồi D5-C1. Khi A giao: nhập file, ghi SHA, kiểm 3 claim, đóng, không có C2.
- A có thêm default **D11**: tra cứu fact về các model ứng viên cho H3 (weights, license, VRAM, độ dài input, lệnh chạy). D11 chỉ là fact. **Bạn chọn model, A không chọn.**
- Cần thêm việc tìm nguồn cho H3/H4 thì tạo AGR48 trở đi trong `docs/v26/AG_REQUESTS.md`, ghi rõ câu hỏi và filename.
- **Không bao giờ đứng chờ A.**

## 5. Các lần dừng trước đây và luật cho từng trường hợp
| Đã xảy ra | Luật bây giờ |
|---|---|
| Người dùng tắt Mac và app (19/11 ~23:00 VN) | Khi thức dậy: STOP → đĩa → git → **đối soát Kaggle** → đúng một dispatcher → automation. Không submit lại trước khi đối soát xong. |
| 6 giờ không có commit nào được push (17:04–23:00 VN 19/11, chưa rõ nguyên nhân) | Push sau mỗi lần verify hoặc collect. Có tiến độ thì không để quá 60 phút không push. |
| Làm theo dòng "stop" cũ trong handoff (18/11) | Chỉ file STOP đang tồn tại (`test -f`) hoặc tin người dùng mới hơn prompt mới nhất mới là lệnh dừng. |
| Đứng yên sau compaction ("chờ yêu cầu") | Đọc lại WAKE_READS và STATE, làm tiếp trong cùng lượt. Cấm dòng cuối "đang chờ". |
| Đứng yên khoảng 10 h vì đợi A hoặc readback PR (19/11) | Không bao giờ đợi A hay PR. Quay lại P1, hoặc ghi DECISION_REQUEST. |
| Deadlock do gate kỹ thuật tol 0 (18/11) | Gate kỹ thuật được gỡ có bằng chứng theo v28b §3. Gate khoa học không bao giờ nới. |
| Đảo ưu tiên: track 1 bị chặn thì dồn GPU cho track phụ (18/11) | Gỡ gate ngay trong lượt hoặc ghi DECISION_REQUEST. Một nguồn ngoại lai không đóng cả hướng nghiên cứu. |
| Kết thúc lượt khi Kaggle còn chạy | Còn việc làm được thì không kết thúc lượt. Dòng cuối của STATE là END_REASON thuộc danh sách cho phép. |
| Dispatcher chết khi Mac ngủ hoặc tắt | Chạy dưới `caffeinate -i`, chỉ một dispatcher. Kiểm PID mỗi lần thức dậy. |
| Hạ tầng lỗi lặp lại | 3 cách khắc phục, không được thì park vào BLOCKED và làm việc khác. |
| Dừng nhầm vì thấy tên dự án khác | Thấy không có nghĩa là dùng. Chỉ các hard stop đã liệt kê mới tính. |
| Hỏi người dùng thay vì tự quyết | Ghi DECISIONS.md rồi làm tiếp. Chỉ hỏi khi gặp hard stop. |

## 6. Chống mất context
- **File là bộ nhớ:** STATE (≤ 20 dòng, ghi đè), LEARNING_v30, DECISIONS, HANDOFF, WAKE_READS.
- **Đọc lại WAKE_READS và STATE vào các lúc:** mỗi lần thức dậy, sau compaction, sau khoảng trống 15 phút, trước khi tiêu compute, trước khi báo số.
- Không lấy số, path, ref hay SHA từ trí nhớ, kể cả số trong tin này. Đọc lại từ file và API. Đọc nhẹ bằng `tail` và `grep`.
- Mỗi 2 giờ kiểm drift: ưu tiên 1 vẫn là localisation test60 cho tới khi có verdict.

## 7. Hard stop và luật giữ nguyên
- **Hard stop:**
  - chạy official test khi F8 còn trống;
  - làm việc ngoài SC203;
  - xóa evidence khi chưa có backup;
  - publish, merge hoặc tạo PR thứ hai;
  - đĩa dưới 50 GB;
  - có file STOP.
- Test60 chỉ dùng để định vị lỗi, không dùng để chọn hay tune. Không bao giờ nghe bằng tai.
- Mọi compute chạy trên Kaggle; Mac chỉ điều phối. Key không bao giờ xuất hiện trong chat, prompt hay repo.
- Không đụng `~/Documents/ChatGPT/zaic`. Không gửi gì ra ngoài.
- Được tự đổi hướng chính nếu chắc chắn, đã kiểm, qua gate và có evidence trước (pre-approval 11/11).
