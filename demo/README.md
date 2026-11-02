# Demo MSR tám nhóm nguồn

Mở `listen.html` tại máy để nghe `input.wav` và `stems/*.wav`. Metadata `stems/run.json` dùng đường dẫn tính từ root repo. Tám WAV và input được sao chép nguyên byte từ pilot CPU.

**Keyboards gần im lặng: RMS −102,3 dBFS, peak 0,0001263. Chất lượng chưa được xác nhận.** Replay CPU đúng denoise → key_mss cho các mẫu PCM giống hệt; không có target keyboards cho cặp demo đã tải nên chưa phân biệt nhạc cụ vắng mặt với lỗi bỏ sót. Không chuẩn hóa gain hay thay file. Xem `docs/KEYBOARDS_AUDIT.md` từ root repo.

Nguồn input: MSRChallenge/2025TestSet, clip `nb_Vocals_054`, revision `03537c31013126c7f6426f2966a4e9edc66c6ecc`. https://huggingface.co/datasets/MSRChallenge/2025TestSet . License: CC BY NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/ . Input đã resample từ 48 kHz về 44,1 kHz; stems là đầu ra ước lượng của mô hình. Đây là sản phẩm dẫn xuất cho nghiên cứu phi thương mại, không có bảo đảm đúng tệp nguồn thô.

Code/trọng số: https://github.com/ModistAndrew/xlance-msr và https://huggingface.co/chenxie95/xlance-msr-ckpt . Các revision và hash được lưu trong configs và results. Không có target cho cả tám nguồn trong demo này; số lượng file không chứng minh chất lượng tám nhóm.
