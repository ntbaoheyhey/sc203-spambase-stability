# Bổ sung prospective: s1 và R2-alt sau quyền mới

## Verified - quyền mới, chưa có output theo bổ sung này

Người dùng trả lời trực tiếp trong chat: **AGREED cho cả S1_CREATE_ONE_MORE_ATTEMPT và MPS_FLOAT32_POSITIONAL_EMBEDDING**. Receipt `outputs/v15_20261107T234821Z/r2-authorization/user-approval.json` giữ nguyên câu trả lời và liên kết run-gate ban đầu. Bổ sung này thay trạng thái chưa cho phép của đúng hai trường kể từ câu trả lời mới; không sửa run-gate, PREREG_v15 hay lịch sử các nhánh bị chặn.

S1 đã có owner listing hoàn chỉnh không thấy dataset `aajayagh/sc203-v14-inputs-s1-20261107`; TypeError được tái hiện offline do kiểu UploadFile cũ không tương thích ApiDatasetNewFile. Wrapper mới đã kiểm bằng mock. Traceback gốc vẫn thiếu. S2 verify đã trả 403 và tiếp tục bị chặn, không thử lại request đó.

## S1: tối đa một create bổ sung

Trước mutation: đọc lại danh mục của đúng aajayagh, phân trang đến hết; chỉ xem ref s1 đã ghi trong intent v14. Nếu tồn tại thì không upload/create, chỉ xác minh. Nếu chưa có, dùng lại chính ref này, private, cùng archive s1 SHA256 `fb4c688cf4bb6529e24a812081083abfaaa8bf72c89fe6ff1097c1053b6e1840`, 3151064995 byte. Không tạo thêm một tên dataset khác.

Blob token của lần trước chỉ tồn tại trong bộ nhớ tiến trình đã kết thúc; script v14 không lưu token hoặc URL. Không tìm trong thông tin tài khoản khác. Vì không có token để dùng lại, cho phép đúng một fresh upload theo ngoại lệ WS1, rồi một create attempt 2/2 bằng ApiDatasetNewFile. Intent riêng trước upload và create; có intent là đã tiêu thụ lượt tương ứng. Response mơ hồ/lỗi không phát lại; 403/429/hash mismatch dừng nhánh. Không chạy GPU khi thiếu remote SHA256.

Kaggle driver, shard, checkpoint và metric giữ nguyên; quota mới và ngân sách được kiểm sau khi xác minh input/model assets. Chỉ tài khoản được phép; lệnh đặt KAGGLE_CONFIG_DIR rõ ràng. Không gọi lại remote ref cũ đã 403.

## R2-alt MPS: thay đổi đúng một hàm positional embedding

Điểm sửa: `diffusers.models.transformers.transformer_flux.rope`, diffusers 0.30.0. Bản gốc tạo `torch.arange(..., dtype=torch.float64, device=pos.device)` rồi omega, einsum, cos/sin và trả float32. Trên MPS, wrapper trong tiến trình dùng arange và pos float32, tính riêng rope trong `torch.autocast('mps', enabled=False)`, giữ nguyên theta, phép chia, lũy thừa, einsum, thứ tự stack, shape và output float32. CPU/CUDA delegate nguyên hàm gốc. Không sửa file package/vendor, checkpoint, solver, steps, seed, adapter hoặc precision ở phần còn lại.

Torch 2.8.0, diffusers 0.30.0, Transformers 4.44.0, NumPy 1.26.4; môi trường v14-device đã pin. Transformer autocast float16; VAE/text float32; không bật MPS fallback. Căn cứ đã mở: PyTorch Numerical accuracy và Reproducibility trong fulltext receipts v15; nguồn này không bảo đảm tương đương, kiểm dưới đây mới quyết định. Bản sửa chỉ áp dụng R2-alt có nhãn **DEVICE DEVIATION**.

## Kiểm 8/8 và quyết định shard

Giữ nguyên 8 nguồn đầu theo SHA256(source_id + "v13-device-audit") trên spec validation v5, đúng thứ tự/ID đã ghi trong selection của v14. Không dùng nguồn test hay chọn lại mẫu. Checkpoint, prompt, seed0, steps10, Euler, guidance1, input stereo44100/30giây và common output1320960 mẫu giữ nguyên. Hai nguồn đầu là pilot, giới hạn pilot1800giây wall gồm setup; nếu lỗi runtime hoặc hết hạn thì giữ receipt và dừng. Không đổi precision tiếp để cứu kết quả.

Từng nguồn so metric waveform Mac với waveform T4 trên cùng target: |delta mel-SSIM| <= 0.005, |delta MR-STFT| <= 0.01, |delta LSD| <= 0.10. Đây là đúng tolerance v14. Nếu output hợp lệ nhưng có mẫu không đạt, vẫn hoàn tất batch8 đã đăng ký nếu trong thời hạn; không bỏ outlier. Gate chỉ PASS khi đủ8 và mọi ngưỡng đạt. Ghi hash input/output/T4, versions, setup/inference/scoring time, peak RAM và dtype. Không nới tolerance theo kết quả.

Dự toán shard = setup + 1.25 * 237 * max(thời gian inference + scoring một nguồn trong8). Chỉ chạy một shard nguyên vẹn khi <=10giờ wall, còn đủ thời gian trước 2026-11-09 00:00Z, đủ RAM/đĩa, cắm điện và caffeinate. R2-alt giữ cả2heavyCPU slot, không chạy inference khác cùng lúc. Ưu tiên s2 vì có receipt verify403; s1 chỉ xét sau khi nhánh Kaggle s1 có blocker. Nếu cần cả hai thì chạy tuần tự, kiểm lại thời gian sau shard đầu. Resume chỉ bỏ qua output đã kiểm hash; intent dở phải đối soát, không replay.

Kết quả R2-alt có cột thiết bị riêng, không thay Kaggle R2. Chưa có shard output theo bổ sung này; không hứa gate sẽ đạt. Không score test83 trước FROZEN_SELECTION đã commit; mọi phép so8 ở đây dùng validation v5 đã xem. Không thay PREREG_v11/v12, cohort, split, practical thresholds hoặc gói thứ Hai đã giao.

## Assumed

Private dataset mới có thể vẫn lỗi truy cập; MPS có thể còn unsupported operator hoặc không đạt tolerance. Quyền mới cho phép thử trong giới hạn, không phải bằng chứng thành công. Bản thảo paper và báo cáo trước bổ sung này phản ánh trạng thái tại thời điểm tạo; cập nhật bằng phiên bản mới khi có receipt.
