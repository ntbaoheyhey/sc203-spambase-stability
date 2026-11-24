# WS4 — một lần sửa cấp phát bộ nhớ, khóa trước chạy

## Verified

Lượt GPU đầu đã chạy thật, nhưng CUDA OOM trước output nguồn đầu tiên. Archive input và checkpoint khớp SHA256. Log ghi 8,30 GiB đang cấp phát, 3,22 GiB cache chưa dùng và yêu cầu thêm 3,66 GiB trên T4 có 14,56 GiB. Không có metric Apollo GPU để chọn cấu hình. Receipt: `second-model/gpu-attempt-a1/collected-hostfix/` trong output v15.

Đã mở [PyTorch 2.11 CUDA memory management](https://docs.pytorch.org/docs/2.11/notes/cuda.html): `expandable_segments` thay cách cấp phát vùng nhớ, có thể giảm phân mảnh; không chứng minh lượt này sẽ thành công. Đã mở lại [mã Apollo chính thức](https://github.com/JusperLee/Apollo) và [checkpoint card](https://huggingface.co/JusperLee/Apollo). Không thay mô hình, checkpoint hoặc tác vụ sau khi xem điểm.

Khóa duy nhất `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` trước import torch. Giữ toàn bộ input, thứ tự, full stereo prefix, kiến trúc, seed, float32, TF32 off, inference_mode và CPU metrics. Không chunk, không đổi batch hay dtype, không chuyển kênh. Chỉ thêm trường allocator vào runtime receipt. Toàn bộ source cũ, output lỗi và intent cũ được giữ.

Sửa giới hạn thực thi trong `WS4_EXECUTION_ROUTE_GPU.md`: cho phép đúng một intent mới, phiên bản thứ hai của **cùng kernel private**, sau fresh quota/gate; không tạo thêm dataset. Đây là sửa runtime trong quyền WS4 GPU tối đa 2 T4-giờ của prompt, không dùng quyền recovery shard R2 hay hai trường chưa AGREED. Chi phí lượt đầu cộng dự toán có margin của lượt hai phải <=2; trần chung58 và cap mỗi account vẫn áp dụng. Timeout lượt hai2700giây, reserve180giây export như driver; không lượt thứ ba. HTTP403/429/hash mismatch hoặc OOM tiếp thì dừng nhánh. Không phát lại intent đã gửi.

## Assumed

Chưa biết allocator mới có đủ bộ nhớ hay không. Không gọi CUDA COMPLETE là inference hoàn tất nếu worker lỗi. Chỉ nhận hàng Apollo khi đủ64 waveform/hash và CPU scoring theo protocol đã khóa. Nếu vẫn lỗi, giữ neural64 BLOCKED, báo DSP độc lập và không thay khóa để đạt tiêu chí.
