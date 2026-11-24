# AudioSR — cost probe một chunk, khóa trước GPU

Khóa 2026-11-18T08:43:29.845727+00:00, sau `audiosr_environment_verified.json` PASS_CPU_IMPORT_ONLY. Không có AudioSR model run hoặc quality outcome trước quyết định này. Đây là feasibility của model thứ hai sau K1+/K5 WIN, không mở test60, separator search hoặc thay gate K.

## Dữ liệu và cấu hình

Dùng đúng nguồn TRAIN `1430325_deg3` / source `1430325`, phần tử đầu theo thứ tự cohort K1+ đã khóa, không chọn theo score. Revision dataset `04cc0dd51ff748b41373308d9ee152796c840233`, global_index52467. Tải lại input FLAC qua đường revision-pinned Hugging Face đã dùng ở fresh_stage_worker; phải khớp SHA256 `491387fe579d11dbf3420a9b7da17272db702ccd28cf9afa621153c2cff8b009` từ stage pilot trước mọi model call. Không đổi cohort K hoặc gọi nguồn này là fresh confirmation. Input stereo44,1kHz được resample48kHz và mean thành mono theo AudioSR; lấy đúng first15s cho một chunk. Không thêm degradation, gain-match hoặc chọn vùng theo outcome.

Source AudioSR `d312fbab9f0e94087d9f2802d03cf184353cc805`, basic checkpoint revision `74a47f49061a1e788e968cc43ad45c0b6243f37d`, SHA256 `8a3506b9619ed32435ce2c115604750c7bddb5ad8502be7b1a3131bde878aa01`. Giữ source, model config và `make_batch_for_super_resolution`/`generate_batch` nguyên. Ràng buộc downloader của build_model vào checkpoint đã kiểm hash, ghi missing/unexpected state keys và yêu cầu cả hai rỗng; không cho tham số ckpt_path bị source ghi đè thành download không revision. Tokenizer/config offline như environment job; không model fallback.

Một GPU T4 (`cuda:0`), batch1, FP32, no autocast, DDIM50steps/guidance3,5/seed42, eta1, n_gen1 như defaults đã đọc; không PLMS/compile/FP16/Sage. Giữ seed_everything upstream (cudnn deterministic=True/benchmark=True), khóa TF32 off và float32 matmul highest. Ghi actual flags/torch/CUDA/device và dtype; không suy bitwise reproducibility. Dùng PyTorch/torchaudio2.1.2+cu118 trong archive cùng owner mnhcutephoomaique đã CPU-import PASS; kiểm lại archive SHA/size, source hashes và lock trước load model. Không thay môi trường metric.

## Đo và gate chi phí

Chỉ một `generate_batch` cho15s; feature path tự pad tới15,36s như upstream. Giữ crop15s, peak rescale và final clamp của single chunk. Không chạy nguyên long-audio loop trên15s vì loop đó tự tạo chunk dư; probe không là so sánh fix/baseline hoặc runtime end-to-end của28s. Không CLAP/PQ/ViSQOL/FAD/CI hoặc nghe bằng tai. Output audio giữ private Kaggle; Mac chỉ receipt/hash/code.

Đo riêng download/archive setup, model construction/load và first chunk (feature extraction + generation + crop/peak/clamp/export, sync GPU). Không warmup hoặc lặp để chọn lần nhanh. Ghi CUDA peak allocated/reserved và GPU total memory. Gate mở thiết kế generality riêng chỉ khi output float32 hữu hạn/đủ720000 samples, state keys đầy đủ, first-chunk wall≤180s và peak reserved≤14GiB. Các ngưỡng là định nghĩa vận hành “rẻ” khóa trước outcome; không phải độ chính xác hay ước lượng performance distribution. Với model call15s,28s sẽ có3 calls baseline và2 calls corrected theo geometry; chưa đo tổng runtime ấy và không suy quality gain.

OOM hoặc cost vượt gate: ghi NOT_CHEAP_AT_LOCKED_SETTINGS và park AudioSR quality experiment; không hạ precision/steps/chunk hoặc chuyển model theo outcome. Lỗi network/mount/package/loader: giữ failure, tối đa3 remedies hạ tầng, không đổi scientific settings. Không auto-launch pilot từ PASS; phải prereg pilot riêng trước khi chấm.

## Admission

Một job GPU private, same-owner mount duy nhất environment COMPLETE. Không CPU dispatcher nhận GPU. Đọc quota thực/exact ref ngay trước submit, tối đa2 GPU sessions/account kể cả QUEUED; commit package trước save. Đã đọc quota lúc08:39 UTC còn khoảng3,96 session-hours, launch phải đọc lại. Input/weights chỉ tải trên Kaggle qua nguồn đã pin; không audio/embedding transport hoặc sharing mới. Timeout runner30 phút là guard của một probe, không cắt50steps để tạo thành công; giữ logs/result nếu timeout. K2/K3/K7 CPU tiếp tục độc lập.
