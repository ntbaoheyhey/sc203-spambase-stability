# Scope V khóa trước thí nghiệm

## Quyết định và quy tắc chọn

Chỉ hai group danh nghĩa của official TRAIN: **EQ** và **Reverb**, mỗi item chỉ có đúng một group. Quy tắc dựa trên cơ chế: chọn một họ biến đổi phổ và một họ kéo dài đáp ứng thời gian để kiểm codec trên mix so với trên stems. Loại các group có thêm mục tiêu chủ đạo dynamics/amplitude/spatial và loại Combined để giữ câu hỏi hẹp. Không xếp hạng group bằng outcome.

Đã kiểm metadata và code có các group này; nguồn là `outputs/v26/cohorts/train_pool_extension_b2.json` (revision ghim trong file), `docs/v25/W5_REPLICATION.md`, `docs/v22/PHASE_R_FINAL.md` phần TRAIN, và `outputs/v26/provenance/ag_sources/SonicMaster/dataset_scripts/degrade_final_chunks.py`. W5 mới có domain/input evidence, không được gọi là đã có detector replication. Phase R chỉ cung cấp rationale phải kiểm codec; tỷ phần Mel-SSIM không là tỷ lệ vocal damage. Không dùng bảng test ở cuối báo cáo Phase R hoặc panel192 để quyết định.

EQ gồm các specifics theo metadata; không chọn riêng band có kết quả tốt. Reverb giữ cả small/big/mix/real nếu thỏa điều kiện source. Script có hidden clipping và normalization phụ; ghi `hidden_clipping`/tracking từ raw metadata khi staging, kể cả khi reduced frame thiếu field. Không loại sau metric, không gọi mẫu là “pure reverb”. Chỉ mô tả subgroup hidden-clipping; không chọn lại arm hay scope bằng subgroup.

## Nguồn và tuyển mẫu

Chỉ source vocal theo T6 frozen rule/checkpoint, trước mọi restoration metric. Nhãn này là detector domain, không nhãn robotic hoặc human annotation. Khóa từ sampling frame TRAIN đã có và các C-only recruitment receipts; loại tất cả nguồn có mặt trong cohort/registry trước đó, ngoại trừ đúng T6 C-only recruitment đã ghim để biết domain. Không thay label thresholds.

Thiết kế dự kiến: diagnostic8 nguồn (4 EQ/4 Reverb), pilot16 nguồn khác (8/8), phần xác nhận scale48 nguồn khác nếu qua gate. Đây là cỡ mẫu thiết kế, chưa nói đủ nguồn hoặc đã khóa. Mỗi source chỉ một degradation; ranking SHA256 với seed20261117, quota từng group và không trùng source. Nếu frame thiếu, báo metadata feasibility trước khi thay sampling plan, không xem outcome để thay nhóm.

## Phạm vi kết luận

K giữ scope và prereg cũ; V không làm thay đổi các gate K. V kết luận fidelity trên mix và metric có pseudo-reference trên vocal; chưa được gọi “chữa robotic voice”. Không có true stems/human validation nên không xác định chắc nguyên nhân cảm nhận. Separation-only và codec-only là bắt buộc. Nếu diagnostic không còn headroom, KILL V là kết quả hợp lệ.

Khóa scope trước bất kỳ inference/scoring V nào; receipt `outputs/v28/provenance/v_scope_lock.json`. Các chi tiết arms và gate được khóa trong prereg riêng trước launch.
