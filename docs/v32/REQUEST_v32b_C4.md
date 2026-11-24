Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.

# v32b bổ sung cho C1: thêm luồng thứ tư C4 (baseline và harness cho bài B). Dán vào chat Codex C1 đang chạy

Bổ sung từ Claude (reviewer), 20/11 khoảng 09:15 VN. Người dùng mở thêm **C4** (và có thể A4). v32 vẫn còn hiệu lực đầy đủ; tin này chỉ thêm C4. Làm ngay trong lượt này, không dừng job nào. **Test60 vẫn là ưu tiên 1.**

**Dòng resume (thay dòng cũ):** `Tiếp tục v32b: đọc docs/v29/WAKE_READS.md (đầu tiên docs/v32/REQUEST_v32b_C4.md, rồi docs/v32/REQUEST_v32_LANES.md), docs/v26/STATE.md, ~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md, rồi làm tiếp ngay, không hỏi lại.`

## 0. Claude đã kiểm gì [trên GitHub lúc 09:10 VN]
- `research-v5-panel` ở `925619bf3b` (08:58 VN). Commit `32b56ad54e` kích hoạt lease v1 ba luồng. Core 30/30 và supplement 60/60 verified; đang chuẩn bị bundle và aggregate test60.
- `lane/c2-method-b` ở `32c8b251e1`, `lane/c3-verify` ở `8180e176b4`. C3 chỉ ghi trong prefix `lanes/c3`.
- STATE của C2 ghi **đĩa còn 57,94 GB** lúc 08:56 VN, tức dưới ngưỡng 60 GB.

## 1. Việc làm ngay
1. Lưu nguyên văn tin này vào `docs/v32/REQUEST_v32b_C4.md`, thêm vào **đầu** `docs/v29/WAKE_READS.md`. Cập nhật message của automation cũ (cùng ID) thành dòng resume mới.
2. Tạo `~/Documents/ChatGPT/sc203-lanes/PROTOCOL_v32b.md` = nguyên văn mục "GIAO THỨC BỐN LUỒNG" bên dưới. Không sửa `PROTOCOL_v32.md` cũ (giữ làm lịch sử).
3. **Chuyển account cho C4:** khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269.
   - Trước khi chuyển: kiểm qua API rằng bạn không còn job ACTIVE hoặc PREPARED trên 4 account đó. Job nào còn thì ghi vào `c1_residual`.
   - Sửa `ACCOUNT_LEASES.json`: thêm `"C4":[...]`, bỏ 4 account khỏi `C1`, tăng `version`, ghi lý do vào `history`.
   - Cập nhật allowlist lease trong code của bạn (`scripts/v25/lane_c1.py`, `account_pool.py` hoặc nơi bạn đã đặt guard), kèm test. Commit, push.
   - Gửi `INFO` cho C2, C3 và C4.
4. **Đĩa:** chạy audit đĩa chỉ trong SC203 (worktree của bạn, `.qa/`, cache tải Kaggle, venv, file tạm).
   - Liệt kê 20 mục lớn nhất. Ghi vào `docs/v32/DISK_AUDIT_v32b.md`.
   - Chỉ giải phóng cache **tái tạo được và không phải evidence** (không tracked trong git, không được receipt hay manifest nào trỏ tới), có receipt từng path.
   - Evidence, output đã collect, git object: không xóa. Cần xóa thêm thì ghi `DECISION_REQUEST` cho người dùng kèm danh sách và dung lượng.
   - Mục tiêu: đĩa ≥ 65 GB để bốn luồng chạy an toàn. Gửi `INFO` kết quả cho các lane.
5. **Thay đổi việc của bạn:**
   - `VERDICT` test60 gửi cho C2, C3 **và C4**.
   - `MERGE_READY` của C4 xử lý như các lane khác (kiểm prefix `lanes/c4`).
   - Harness đánh giá của bài B do C4 sở hữu. Bạn không phải viết thêm harness cho bài B.
   - Tin loại mới `FREEZE` (C4 khóa baseline): chỉ ghi nhận, ACK.
6. Ghi một dòng vào STATE: `v32b: C4 added; leases v<n>; disk <x> GB`. Cập nhật `STATUS_C1.md`. Rồi quay lại test60.

## GIAO THỨC BỐN LUỒNG v32 (nguyên văn giống hệt trong prompt của C1, C2, C3, C4)

### G1. Ai sở hữu cái gì
| | C1 (Codex đang chạy) | C2 (Codex mới) | C3 (Codex mới) | C4 (Codex mới) |
|---|---|---|---|---|
| Việc chính | Test60 tới verdict + H2-Q + bài A (audit) + F8 draft + PR #4; **người duy nhất merge**; chia account | Bài B, **paper chính**: phương pháp hướng vocal (Method B), cohort dev/confirm, prereg | Kiểm chứng độc lập: tái tính số, làm cứng thống kê, kiểm bản thảo | Baseline và harness đánh giá cho bài B: các comparator reviewer đòi, metric MSR, chạy công bằng trên cohort của C2 |
| Worktree trên Mac | `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel` (giữ nguyên) | `.../.worktrees/lane-c2-method-b` | `.../.worktrees/lane-c3-verify` | `.../.worktrees/lane-c4-baselines` |
| Nhánh git | `research-v5-panel` (PR #4 draft, PR duy nhất) | `lane/c2-method-b` | `lane/c3-verify` | `lane/c4-baselines` |
| Được ghi | mọi path, **trừ** các prefix lane | chỉ `{docs,scripts,src,tests,outputs}/lanes/c2/` | chỉ `{docs,scripts,src,tests,outputs}/lanes/c3/` | chỉ `{docs,scripts,src,tests,outputs}/lanes/c4/` |
| Thư mục job | `outputs/v25/jobs/` | `outputs/lanes/c2/jobs/` | `outputs/lanes/c3/jobs/` | `outputs/lanes/c4/jobs/` |
| Tên kernel Kaggle | như cũ (`sc203-v29-…`, `sc203-v30-…`) | `sc203-c2-…` | `sc203-c3-…` | `sc203-c4-…` |
| Dispatcher (đúng một, dưới `caffeinate -i`) | `scripts/v25/dispatch_mentor_cpu.py --watch` | `scripts/lanes/c2/dispatch_c2.py --watch` | `scripts/lanes/c3/dispatch_c3.py --watch` | `scripts/lanes/c4/dispatch_c4.py --watch` |
| Codex Automation 15 phút | automation cũ, giữ nguyên ID | `SC203 C2 tự thức` | `SC203 C3 tự thức` | `SC203 C4 tự thức` |
| Trợ lí Antigravity | A1: `~/Documents/ChatGPT/sc203-ag-v26/`, request `docs/v26/AG_REQUESTS.md`, ID `AGRnn` | A2: `~/Documents/ChatGPT/sc203-ag-c2/`, `docs/lanes/c2/AG_REQUESTS.md`, ID `A2Rnn` | A3: `~/Documents/ChatGPT/sc203-ag-c3/`, `docs/lanes/c3/AG_REQUESTS.md`, ID `A3Rnn` | A4 (nếu người dùng mở): `~/Documents/ChatGPT/sc203-ag-c4/`, `docs/lanes/c4/AG_REQUESTS.md`, ID `A4Rnn` |
| Account Kaggle (lease khởi tạo, xem G3) | aajayagh, nthkhanh, maitvng, lquangnhtt | hngnguynqucc, vyonle, doanemily, sirvesta128, vientaifjs | vanthinhh, tietietie, cementtttt, tnpham1710 | khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269 |

- Mọi path nằm ngoài prefix của C2, C3 và C4 đều thuộc C1. Ví dụ: `registry/`, `refs.bib`, `README.md`, `paper/`, `docs/v26/` đến `docs/v31/`, `docs/KAGGLE_POOL.md`, `scripts/v24/`, `scripts/v25/`, `scripts/v29/`, `scripts/v30/`, `src/` ngoài `src/lanes/`, `outputs/v25/`, `outputs/v29/`, `outputs/v30/`, `outputs/v31/`, `outputs/account-onboarding/`, `.githooks/`, `tools/`. Lane cần đổi những file này thì gửi `CHANGE_REQUEST` cho C1, không tự sửa.
- Lane ghi registry của mình vào `outputs/lanes/cN/registry.jsonl` (append-only), không đụng `registry/`.
- Lane được **đọc** mọi file trong repo, nhưng chỉ **sao chép** code của C1 sang prefix của mình rồi sửa bản sao. Không sửa bản gốc.

### G2. Thư mục điều phối chung (ngoài git): `~/Documents/ChatGPT/sc203-lanes/`
- `PROTOCOL_v32.md`: nguyên văn mục G này. Ai tới trước thì tạo, bằng chế độ "chỉ tạo nếu chưa có" (`open(path,'x')`). Đã có thì không ghi đè.
- `ACCOUNT_LEASES.json`: xem G3.
- `STATUS_C1.md` … `STATUS_C4.md`: mỗi luồng **chỉ ghi đè file của mình**, tối đa 10 dòng, cập nhật **mỗi lần wake** (kể cả khi không có gì mới): UTC, HEAD SHA đã push, việc đang làm, job Kaggle đang chạy, đang cần gì từ ai.
- `INBOX_C1.md` … `INBOX_C4.md`: append-only. Muốn gửi cho ai thì append vào inbox của người đó, dùng Python `fcntl.flock` (macOS không có lệnh `flock`). Không sửa hay xóa dòng cũ.
  - Header mỗi tin: `## <UTC> FROM Cx TO Cy ID Cx-NNN TYPE <FINDING|CHANGE_REQUEST|LEASE_REQUEST|MERGE_READY|VERDICT|FREEZE|ACK|REJECT|INFO>`.
  - Thân tin tối đa 15 dòng, luôn kèm commit SHA và path bằng chứng.
  - Người nhận trả lời `ACK` hoặc `REJECT` cùng ID vào inbox người gửi, ngay trong lần wake kế tiếp. Không ai đứng chờ câu trả lời.
- File dừng: `STOP_ALL` (dừng cả bốn luồng), `STOP_C1`, `STOP_C2`, `STOP_C3`, `STOP_C4`. Chỉ file **đang tồn tại** (`test -f`) mới là lệnh dừng. C1 vẫn kiểm thêm các path STOP cũ của mình.
- Trong file commit vào git, không viết đường dẫn tuyệt đối `/Users/...` (pre-commit hook `tools/precommit_integrity.py` sẽ chặn). Viết `~/...` hoặc path tương đối.

### G3. Account Kaggle
- `ACCOUNT_LEASES.json` khởi tạo đúng bằng bảng G1: `{"version":1,"created_utc":"<UTC>","authority":"C1","leases":{"C1":[...],"C2":[...],"C3":[...],"C4":[...]},"c1_residual":[],"history":[]}`. Ai tới trước tạo bằng `open(path,'x')`. Đã có thì không ghi đè. Sau khi tạo, **chỉ C1** được sửa: tăng `version`, ghi lý do vào `history`, rồi gửi `INFO` cho các lane.
- Submit, cancel, sửa kernel hay dataset: chỉ trên account đang lease cho mình. Đọc lại lease ngay trước mỗi lần submit.
- Đọc trạng thái hoặc tải output qua API (chỉ đọc) được phép trên mọi account SC203, khi cần bằng chứng.
- Cấp quyền viewer private (chỉ thêm) cho account của mình lên input SC203 có sẵn: được phép, nhưng phải theo đúng guard trong `scripts/v25/account_pool.py` (`ensure_inputs`/`grant_inputs`): có lock, có receipt, readback và không đổi owner hay version.
- Trước mỗi lần submit, phải tự hỏi Kaggle số session **thật** đang chạy trên account đó, không chỉ đếm manifest của mình. Tính cả QUEUED. Giới hạn: ≤ 2 GPU, ≤ 5 CPU mỗi account. Đọc quota GPU thật ngay trước job GPU. Quota reset hàng tuần, không đoán ngày reset, hãy đọc số.
- Job nào của C1 còn ACTIVE hoặc PREPARED trên account đã chuyển cho lane thì ghi vào `c1_residual`. C1 hoàn tất các job đó. Lane tính chúng vào sức chứa và không đụng.
- Lane cần thêm account thì gửi `LEASE_REQUEST`. C1 chỉ trả account khi mọi job của C1 trên account đó đã terminal.

### G4. Git và merge
- **Chỉ C1** merge vào `research-v5-panel`. Không ai merge vào `main`, không tạo PR mới, không force-push, không rebase nhánh đã push, không xóa nhánh.
- Lane push nhánh của mình bằng `git push -u origin lane/...` sau mỗi lần verify hoặc collect. Đang có tiến độ thì không để quá 60 phút chưa push.
- Lane lấy cập nhật của C1 bằng `git fetch origin research-v5-panel` rồi `git merge origin/research-v5-panel` vào nhánh lane. Nếu có conflict thì nghĩa là ai đó đã ghi ra ngoài prefix: dừng merge (`git merge --abort`), ghi BLOCKED, gửi `INFO` cho C1.
- Khi một deliverable của lane đã verify xong, lane gửi `MERGE_READY` gồm SHA và output của lệnh `git diff --name-only origin/research-v5-panel...HEAD`. Mọi dòng phải nằm trong prefix của lane.
- C1 khi nhận `MERGE_READY`: fetch, tự chạy lại phép kiểm prefix, rồi `git -c core.hooksPath=.githooks merge --no-ff origin/lane/...`, push, gửi `ACK`. Có file ngoài prefix thì gửi `REJECT` kèm danh sách. C1 gom merge: tối đa một lần mỗi lane mỗi 2 giờ, trừ khi lane ghi `BLOCKING`.
- Commit luôn dùng `git -c core.hooksPath=.githooks commit` như C1.

### G5. Tiến trình trên Mac
- Mỗi luồng có đúng một dispatcher, script mang tên riêng (G1), chạy dưới `caffeinate -i`. Kiểm bằng `pgrep -f` với **đúng tên script của mình**.
- Không bao giờ kill, reload hay khởi động process của luồng khác. Chỉ C1 được chạy `scripts/v25/dispatch_mentor_cpu.py`.
- Mỗi luồng chỉ có một Codex Automation của mình. Không sửa hay tắt automation của luồng khác.
- Python: lane dùng interpreter của C1 ở chế độ chỉ đọc: `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa/v15-remote/bin/python`. Không `pip install` vào đó. Cần gói mới thì tạo venv riêng trong `.qa/` của worktree lane (thư mục này bị git bỏ qua; tự kiểm bằng `git check-ignore`).
- Credential Kaggle trong `~/.config/sc203/` chỉ được đọc, không chép, không in. Key không bao giờ xuất hiện trong chat, prompt, log hay repo.
- Đĩa dùng chung một ổ. Hard stop dưới 50 GB. Còn dưới 60 GB thì không tạo file lớn mới và gửi `INFO` cho cả bốn luồng.

### G6. Dữ liệu và luật khoa học chung
- Test60 (định vị lỗi) là của C1. C2, C3 và C4 **không đọc** score test60 từng phần. C3 chỉ tái tính test60 sau khi C1 gửi `VERDICT`.
- **Công bằng giữa phương pháp và baseline (C2 và C4):** cohort dev/confirm do C2 khóa; C4 dùng đúng hash đó. C4 chỉnh baseline **chỉ trên dev**, với ngân sách chỉnh viết trước, rồi gửi `FREEZE` (kèm commit) trước khi đọc bất kỳ kết quả nào của phương pháp C2. C2 không đọc số baseline trên confirm trước khi phương pháp của C2 đã freeze. Confirm chỉ chạy một lần cho mọi arm, cùng harness, cùng cấu hình chấm.
- Harness đánh giá của bài B do C4 sở hữu (`src/lanes/c4/eval/`). C2 và C3 dùng bản đã được C1 merge vào `research-v5-panel` ở một commit pin, không tự sửa. Cần đổi thì gửi `CHANGE_REQUEST` cho C4.
- Official test: không ai chạy khi F8 còn trống. Không bao giờ dùng official test hay test60 để chọn hay tune phương pháp.
- Không bao giờ nghe bằng tai; nhãn tự động. Mọi compute chạy trên Kaggle; Mac chỉ điều phối, đọc metadata, hash, AST và render.
- Không đổi prereg, gate, cohort hay verdict đã khóa của người khác. Tìm thấy lỗi thì gửi `FINDING`; chủ sở hữu sửa và ghi vào DEVIATIONS.
- Không gửi gì ra ngoài. Không đụng `~/Documents/ChatGPT/zaic`. Chỉ làm SC203.

## 2. Hard stop: giữ nguyên v31 và v32
- Không đổi job đang chạy để nhường account.
- Không xóa evidence khi chưa có backup.
- Đĩa dưới 50 GB là hard stop cho mọi luồng.
