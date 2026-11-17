# K7b — đối chứng cùng lưới cho fusion latent

Khóa trước cohort và outcome K7, ngày 17/11/2026. Đây là addendum cho K7.md, không thay arms/gates K7a. C1–C9 và learn/K7.md đã đọc; MultiDiffusion là prior art về hợp nhất các paths, không phải bằng chứng rằng fusion cải thiện audio. Mọi phép tính tensor, model, waveform và fixture chạy trên Kaggle. Mac chỉ viết, AST, package và hash.

## Câu hỏi và controls

Contrast duy nhất là L_grid − W_grid. Cả hai dùng cùng các chunk nằm trên lưới hop 2048, cùng latent khởi tạo, prompt, zero audio reference, duration token 30, Euler 10 bước/constant dt FP32 của upstream, FP32/TF32, VAE mode và checkpoint. W_grid chạy độc lập các paths rồi decode/stitch waveform. L_grid hợp nhất latent proposals sau mỗi Euler update, crop lại về mỗi path rồi tiếp tục; sau bước cuối cũng hợp nhất trước decode. Không thêm NFE hoặc gradient perceptual. Không gọi nhánh này là SyncDiffusion.

Các anchors O/L10/N10 từ K7a chỉ mô tả. Khác biệt L_grid với L10 bao gồm lưới, encode và carry, nên không được dùng làm causal contrast fusion. Không đổi mesh, overlap, carry hoặc primary theo kết quả K7a.

## Geometry, initialization và support

Window gồm 645 latent frames, overlap danh nghĩa 215, stride 430; waveform tương ứng là số nguyên bội hop. Input proxy dài 3.969.000 samples được zero-pad phải đến 1.938 latent frames (3.969.024 samples), rồi trim cuối về độ dài input. Starts là [0, 430, 860, 1293] latent frames: cửa sổ cuối neo vào cuối padded support, thay start 1290 gần trùng. Overlap cuối 212 frames được ghi riêng; không gọi toàn bộ strides là đồng nhất. Không dịch time origin, không resample.

Mỗi cửa sổ waveform được encode riêng, posterior mode. Trước flow, lấy trung bình có trọng số các latent local trong overlap, chuẩn hóa tổng weights và crop canonical latent về từng cửa sổ. **Cả W_grid và L_grid đều dùng initialization này**; vì vậy chỉ bật/tắt fusion trong flow là khác nhau. Không gọi initialization này tương đương encoder toàn bài. Native local latents và canonical initialization phải giữ hashes/shape trong GPU trace.

Weights latent là linear fades trên overlap thực, nhân fade-in/fade-out nếu có giao; chuẩn hóa theo tổng weights, giữ endpoints ngoài cùng. Waveform stitch dùng true sample starts và normalized linear weights của engine ghim; cùng luật cho hai arms, clamp từng decoded chunk như K7a. Không gain-fit hoặc clamp lại final mix. Dù matched arms có support dài hơn K7a, scoring so sánh chính vẫn dùng common support 3.966.960 của K7a, cùng chín target windows, splice exclusions, raw/aligned và whole recipe đã khóa. Báo vùng cuối bổ sung riêng nếu có, không thay primary support.

## Cohort, gate và attribution

Dùng đúng K7 TRAIN64 đã khóa khi prerequisite K1+ pilot/long diagnostic mở; không lấy cohort V hoặc test. Pilot16 giữ first8/second8 như K7a nhưng nhánh latent không chọn variant: L_grid được cố định ngay ở đây. Second8 nếu cả delta target primary ≤0 thì KILL; thiếu primary thì INCONCLUSIVE_TECHNICAL; thuận lợi mới scale48, giữ nguyên contrast. All16/all64 là mô tả; confirmatory56 loại first8. WIN chỉ trong proxy, cần primary raw source CI95 >0 và mọi whole NI CI theo K7.md, runtime đầy đủ. K7a và K7b là hai hypotheses riêng; không gọi CI riêng lẻ là family-wise và chưa tuyên bố họ K7 WIN tổng hợp khi chưa có hiệu chỉnh family đã khóa trước confirmatory analysis.

## Identity và execution gate

Adapter lấy nguyên thân inference_flow từ source ghim, chỉ biến dòng Euler update thành yield/send. Không gọi callback không đối số để giả vờ nhận latent. Chạy các generators dưới inference_mode; không sửa model/transformer method toàn cục. No-fusion phải khớp nguyên method trên cùng initial tensors ở từng GPU; log NFE = số chunks × 10 cho mỗi arm. Cùng initial tensors, no-fusion phải giữ roundoff constant dt của upstream; không dùng dt được tính lại theo từng interval.

Fixture CPU Kaggle kiểm plan không tạo chunk dư ngắn, coverage/constant identity, weighted consensus, nonfinite rejection, no-fusion so độc lập, projection sau từng bước và bước cuối, single-window identity, generator close khi lỗi. Không dùng fixture thay GPU identity. Chỉ tạo inference package sau K1+ prerequisites, K7 staging và fixtures hash PASS; chỉ score sau GPU identity cả hai workers PASS. Nếu identity/support không được giải quyết sau ba remedies, park latent và tiếp K7a. Addendum này chưa là kết quả chạy.
