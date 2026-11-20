# Việc tiếp theo C1-v33

1. Hoàn tất checkpoint C1: G1/STATS phân biệt detect power với joint-GO, receipt merge C2, PR4 và các canonical locks. Paper đã push ở `24eef58bf0`; C2-040 đã merge/push ở `64e59f6f8a`; PR4 đã cập nhật/readback v33, vẫn draft/base đúng. Không làm lại ba việc đã xong này.
2. Nhận E0 và đề xuất panel từng event của C3. Cụ thể hóa giao diện E0: unit nguồn/trọng số, variance/covariance, type NI, FAD/matched-PQ whole-functional inference, detect power và joint-GO sensitivity. Chưa chia 300 nguồn thành bốn panel, chưa mở POWER_RESERVE, chưa khóa G1.
3. Theo dõi inbox C2 smoke-r2 và C4 DFT0. C2-046 lúc 09:33 UTC còn RUNNING, chưa output; giữ E2b 8/10 GPU-h theo bảo lưu lane. C4-045 có private wheel mirror đã verify và đang chuẩn bị r2. Không resubmit hoặc hoàn GPU chỉ từ quota/worker time.
4. Review immutable MERGE_READY mới khi đủ evidence. C2 NCT `dae668e5c6` và C3/C4 HEAD trong INFO chỉ để đọc; không tự merge. C2 renderer đã merge vẫn là bản chưa test; evidence CPU mới thuộc pin khác. C3 phải bàn giao independent harness, reference consumer và E0.
5. C3-044 đã ACK bằng C1-051: metric cache và hai latent shard có canonical locks; C3 tự grant/readback dưới guard. C1 không đổi IAM hoặc cấp admission. Giữ source-disjoint split đã ACK và precision/export đã khóa.
6. Tiếp tục paper bằng implementation đã review và prior art G0 DIFFERENTIATE; chỉ đưa số vào đúng ô CLAIMS_MAP khi có scope/evidence tương ứng. Không đổi các ô trống E2/E3 thành thành công mechanics.
7. MUSHRA/F8 chỉ nháp P3; C3 tạo package, nhóm duyệt tổ chức/power/consent trước thực hiện. Không nghe audio hoặc OFFICIAL khi F8 trống. Venue chưa được chọn; SCImago indexed/direct-403 và deadline tentative phải giữ chú thích.
8. Mỗi wake: STOP, đĩa, git, inbox; observer C1 duy nhất PID7210 chỉ observe. Không tạo process/automation trùng, không khôi phục legacy PREPARED, không mở lại N/B1/V0/K6/test60.
