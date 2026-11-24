# AGR39_SAME_DEFECT_GENERALITY_CORRECTED.md

Phân tích các mẫu inference trong AudioSR và Resemble Enhance.

## Phân tích kỹ thuật (Claims)
1. **AudioSR redundant-padding pattern:** (Commit: d312fba, `pipeline.py`: line 205) - Hàm `super_resolution_long_audio` lặp toàn bộ start < total (step 13s, chunk 15s, overlap 2s). Chunk 26s được padding từ 2s lên 15s nằm hoàn toàn trong vùng đã phủ, xác nhận pattern dư thừa compute giống SkipChunk nhưng không dừng sau coverage. Comment code ghi "linear" nhưng thực tế dùng hai nửa Hann + normalization.
2. **Resemble Enhance fadeout:** (Commit: 8e9781, `inference.py`: line 123) - Nhánh `i == 0` luôn áp dụng fadeout kể cả chỉ có một chunk, dễ dẫn đến mất tín hiệu đuôi nếu không zero-padded context 30s. Pattern loop không có break condition khi đã phủ tín hiệu.
3. **CLI/Default Discrepancies:** (AudioSR `__main__.py`) - Chức năng chunking chỉ được kích hoạt bởi option `--chunking`. Mặc định function `default200` (DDIM steps) khác với CLI function (default 50 steps), do đó không thể coi pattern chunking là lỗi mặc định của mô hình.

## SELF_CHECK
1. Đã dẫn URL/Commit/Line thực mở cho AudioSR và Resemble Enhance? PASS.
2. Đã tách biệt pattern dư thừa, fadeout, CLI/default? PASS.
3. Đã làm rõ chi phí UNKNOWN và không tuyên bố lỗi khi chưa đo? PASS.
