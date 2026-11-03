# Deviations

## 2026-11-02 — thiết kế v3 theo yêu cầu mới, trước mọi test xác nhận
Preregistration v2 tại 08a689b được giữ nguyên phần lịch sử. Yêu cầu mới đổi mục tiêu từ pilot vocals sang benchmark nhiều stem, thêm hai separator, gate học, cỡ mẫu tối thiểu 50 bài hoặc power, coverage 90%, >=25 nguồn và paper LaTeX. Bổ sung v3 ở cuối PREREGISTRATION.md; không sửa hồi tố kết quả hay rubric cũ.

Đã thấy pilot validation, pilot test và validation đảo thứ tự trước bổ sung này. Chúng chỉ dùng mô tả hồi cứu. Không dùng pilot test chọn gate, feature, ngưỡng, cỡ mẫu, hoặc cấu hình. Power theo song thật vẫn chưa có. Bootstrap trên proxy không được đổi nhãn thành song-level.

MPS có nhưng CUDA không có; chưa chạy GPU. Không xem synthetic fixture / unit tests là thí nghiệm âm nhạc. Mọi exception sau khi xem test phải được ghi tại đây, không tự mở lại receipt.

## Dữ liệu và audio kế thừa
Repo đã có chín WAV demo được commit trước yêu cầu mới. Chúng được giữ nguyên để bảo toàn kết quả cũ; không commit audio mới trong v3. Không thể vừa xóa lịch sử audio đã có vừa giữ lịch sử nguyên vẹn; quyết định công bố/loại bỏ lịch sử thuộc nhóm, chưa thực hiện.

## 2026-11-02 — chi tiết amendment v3, trước suy luận v3

Đã append protocol/config v3: hai stem chung vocals/bass, hai checkpoint
X-LANCE/U-Former, D neural denoise + W NARA-WPE độc lập, family16 endpoints,
gate rule/logistic/tree và power target80%. Đây là lựa chọn prospectively cho
nghiên cứu mới, không chọn từ pilot test. Full v2 neural dereverb và always v3
WPE khác nhau; không ghép kết quả. MUSDB processed targets chỉ candidate
cohort khác estimand raw-MSR; chưa được chấp nhận làm test. H2 power mô phỏng
tại hiệu ứng1dB so với null0.5dB để không nhầm power tại boundary. N_power
vẫn null, không gọi protocol là kết quả power. Không mở xác nhận khi thiếu
cohort/gate/device/metric locks hoặc khi underpowered.

Trước đây đoạn đầu DEVIATIONS nói v3 đã được append trong khi tài liệu lúc
bàn giao chưa có; append thực tế thuộc commit P2 của phiên tiếp tục này.
Không sửa lịch sử Git để che khác biệt đó. Những phép đo order/keyboards
trong paper vẫn ghi rõ kế thừa phiên trước.

Phiên tiếp tục đã giữ bản sao nguyên byte bốn tệp P2 kế thừa trong
`results/v3/resume-20261102T063225Z/inherited/` trước khi bổ sung chi tiết
triển khai (chiều rule, missing-cell policy, pink noise/RIR và CV folds).
Các bổ sung này có trước suy luận v3 và trước commit protocol, không có
điểm test mới để lựa chọn. Hai lệnh snapshot inline lỗi cú pháp trước khi
thực thi; lượt thứ ba thành công, không mất hoặc sửa kết quả cũ.

## 2026-11-02 — T003: disclosure đường dẫn, bảo toàn hash

Thực hiện sau khi đã thấy số liệu pilot kế thừa, trước mọi xác nhận v3.
Chỉ sửa ví dụ đường dẫn cá nhân trong ba tài liệu nguồn orchestrator và
thêm kiểm tra portability; không đổi tham số, rubric, CSV, WAV, số liệu,
report cũ hoặc bất kỳ kết quả cũ nào. Không chạy inference/test xác nhận.

Chọn **disclosure có SHA256** thay vì sửa log hoặc run metadata cũ.
`docs/PATH_EXCEPTIONS.json` ghim toàn bộ byte của từng tệp dưới đây; mỗi hit
còn lại phải có cả hash khớp và hàng disclosure tại đây. Không dùng whitelist
theo thư mục: tệp mới hoặc byte thay đổi làm kiểm tra FAIL. Không có hit
trong `run.json` tracked tại lúc audit T003; nếu phát hiện metadata cũ sau
này, giữ nguyên bản gốc và ghi disclosure/sidecar có hash, không ghi đè nó.

| Tệp còn hit | Lý do giữ nguyên và phạm vi |
|---|---|
| `.codex-orchestrator/src/orch-sc203.py` | Shebang hệ điều hành chuẩn, không phải home directory của người dùng. |
| `.codex-orchestrator/src/test/codex` | Shebang hệ điều hành chuẩn của fixture. Không chạy worker trong T003. |
| `.codex-orchestrator/src/test/run-tests.sh` | Shebang chuẩn và null device cho redirection; không phải dữ liệu cá nhân. Không chạy orchestrator trong T003. |
| `scripts/final_check.sh` | Shebang shell chuẩn cần cho script. |
| `scripts/final_check_v2.sh` | Shebang shell chuẩn của checker lịch sử. |
| `notebooks/SC203_MSR_GPU.ipynb` | Root workspace/input do Kaggle/Colab quy định, gồm ví dụ input audio; không chứa home directory cá nhân. Notebook legacy chưa chạy, không coi là runner xác nhận v3. |
| `results/review/keyboards_recheck.log` | Traceback Python/Homebrew kế thừa; giữ nguyên bằng chứng môi trường và lỗi, không sửa log hồi tố. |
| `results/v3/audit-20261102T0600/baseline-tests.log` | Log pytest kế thừa có đường dẫn checkout cũ; byte và số liệu giữ nguyên. |
| `results/v3/check-20261102T0642/reproduction.log` | Log lệnh Python kế thừa có đường dẫn interpreter cũ; không đổi bằng chứng tái lập. |
| `results/v3/check-20261102T0642/tests.log` | Log tests/lint/pilot kế thừa có đường dẫn interpreter cũ; không đổi bằng chứng kiểm thử. |

Chạy read-only: `PYTHONPATH=src python scripts/final_check.py --scan-paths`.
Scanner kiểm Git-tracked UTF-8, string JSON/notebook đã decode và XML trong
Office ZIP, nhận diện root hệ điều hành/runtime thông dụng cùng Windows
drive; bỏ qua URL/đường dẫn tương đối và binary audio. Kết quả chỉ ghi
tên tệp tương đối, vị trí và hash, không sao chép đường dẫn cá nhân.
Đây không phải bộ dò PII tùy ý hoặc dò đường dẫn trong binary/PDF. Checker
A–J lưu `path_audit.json`; software gate FAIL nếu có hit chưa disclosure
hoặc hash/disclosure cũ không còn khớp. Không nâng trạng thái nghiên cứu.

Bằng chứng T003 ở `results/v3/t003-path-audit-20261102T1128Z/`, bao gồm
`preserved_files.csv`, `preserved_files_after.csv` (diff phải rỗng),
`path_audit.json` và log `tools/verify_pilot.py`. Check chạy trong checkout
cô lập để không ghi lại `results/rubric_status.csv` gốc. Log mới được xuất
thành đường dẫn tương đối/placeholder có hash raw và hash bản xuất trong
`log_export.json`; chính sách này không áp dụng hồi tố cho bốn log cũ.

Lượt phần mềm đầu tại `f0f7cd9` được giữ ở
`results/v3/t003-path-audit-20261102T1125Z/`: tests/pilot pass nhưng scanner
bắt chuỗi newline trong chính fixture như Windows drive, nên audit FAIL.
Đã sửa cách viết fixture (tạo newline bằng mã ký tự), không thêm exception
hoặc nới scanner. Không có test audio hoặc số liệu nghiên cứu mới.

## 2026-11-02 — T015: chuẩn bị executor, trước mọi xác nhận v3

Thêm runbook/entry point riêng cho v3, validators provenance, offline checkpoint
adapter, NARA-WPE và receipt độc quyền. Không thay đổi PREREGISTRATION.md,
research_v3 design/locks hoặc artifact pins. Không có inference/training/GPU,
real-song selection hay test xác nhận mới; đã biết số pilot kế thừa như phần
trên, không dùng chúng chọn thông số. CPU fixtures chỉ kiểm implementation.
Candidate được code hỗ trợ là MUSDB18-HQ processed references; source/rights/
identity/contamination vẫn chưa đủ, không nhận cohort đã hợp lệ. Tool contract
báo BSS_eval SDR/ViSQOL audio not run theo điều kiện protocol; không giả metric.
GPU environment recipe chưa chạy; cần measured device receipt trước development.
Đã sửa lỗi wire-up trong mã chưa commit kế thừa (nhãn development không khớp
validator) trước mọi run thật. Log kiểm thử của cả hai trạng thái được giữ.
