# Trạng thái SonicMaster v25
Cập nhật: 15/11/2026 21:12 VN; REQUEST v25g nguyên byte.
Trạng thái: IN_PROGRESS; branch research-v5-panel; không root STOP; pull up-to-date.
Disk >130 GB; 5 legacy files backup SHA tại .qa/legacy_uncommitted_20261115T141052Z; giữ nguyên.
Mac chỉ orchestration; Kaggle dùng .qa/v15-remote/bin/python; chỉ 8 account SC203.
Không người nghe; T4 và kit/rater/manual-check bị hủy; không WAITING_FOR_LABELS.
S1–S3/inventory/L0 DONE; không làm lại. T1/T2/T3/T7 DONE.
T0 DONE: parity32/32; EXACT2,755s/item, APPROX0,926s/item.
APPROX−EXACT ViSQOL−0,049[−0,107;−0,005]; EXACT mặc định cho mọi kết quả.
T6 DONE: test1000 530/317/153; train198 119/57/22 vocal/no_vocal/ambiguous.
K0 DONE:20/20item,40/40vùng khớp EXACT; min correlation0,9999999781;5600 là S_on.
Không Reproduction v2; scorer→Table1/F7 UNRESOLVED, tìm kiếm đã đóng.
K1 inference COMPLETE24clip/4arms; chunks remote; kết quả đã commit.
K1 score p0/p1 RUNNING lúc14:11Z; không submit lại.
K1 kits đã gửi ở phiên v25e; nay CANCELLED_BY_USER, không dùng/không gửi lại.
K1 long proxy chưa submit:deg1→deg2→deg3 cùng30s, loại splice30/60s.
A:64clip/62configs khóa; stage gốc/128PCM identity DONE; pilot4×29 QUEUED14:11Z.
A owner-stage r3:7ERROR; cần retry transport/checkpoint/offline wheels; không nới identity.
A budget32 Kaggle quota-hours gồm pilot; GPU-hours bổ sung; quota trước/sau.
W1 sample DONE192nguồn/12cells×16+16repeats; SHA fb708e2b…; audio package đã commit.
W1 audio r1 rejected trước compute vì loại mount; r2 sửa kernel refs/wheels offline, sẵn sàng gửi.
T5:40train vocal khóa; assetsr2 chờ bổ sung demucs wheels offline; CPU wheel job hoàn tất gói.
MACHINE_LISTENING: chưa có learn note/protocol/validation; bắt buộc trước battery/W2.
T8:48/50CPU reference đã thu; bounded fix≤1h; pinned evaluator mặc định.
Ưu tiên: lưu launches→W1/T5→machine-listening learn/protocol/validation→stage repair/A.
Sau đó K1long/report→full battery/W2–W5→R1–R3; không train/tune restoration.
Mỗi run.py+manifest commit trước submit; kết quả commit trong30phút; chỉ add path cụ thể.
Learn note trước output; hypothesis trước test; mọi nhãn tự động, chưa nhãn W2.
