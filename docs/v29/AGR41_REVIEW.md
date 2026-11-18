# AGR41 — chưa nhận claim tài nguyên

Đã nhập đúng SHA `7a9a3102a11422aba2375c448b8698983b799691fcca19cb69c4bf2006cde0e6`. Seed bằng SHA file, random sample chọn3/4/5. Claim3 issue112 và claim5 issue98 trả404; claim4 không có URL, tác giả hoặc revision để mở. Ngoài mẫu, issue45 là “Contribute: Gradio app”, mở14/02/2024, không đúng claim OOM ngày12/05. Không nhận bất kỳ cost/memory/attention recommendation nào từ file.

Đây là thiếu bằng chứng, không suy rằng AudioSR không OOM hoặc FP16 không giảm memory. Giữ FP32/50steps của hướng đang thẩm định; không đổi settings theo các số không có nguồn. Chuyển đúng một correction1/1, rồi drop claim chưa kiểm được. [Receipt](../../outputs/v29/provenance/agr41_review.json).

## Correction1/1 đã đóng

Đã nhập SHA `0bc37d37849813182931a2e1d17e41c60c5091a863df0d87d66f2a37269cee90`; sample theo SHA chọn2/5/6. Ba mục đều giữ UNKNOWN: kiểm lại GitHub cho #112/#98 trả404, #45 là Gradio; file không đưa measurement runtime/VRAM hoặc nguồn optimization. UNKNOWN chỉ mô tả bằng chứng hiện có, không khẳng định không có báo cáo nào trên toàn bộ tài liệu. Không nhận số hay khuyến nghị resource.

Ngoài mẫu, claim1 “torch>=2.6” sai: [requirements.txt tại revision ghim](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/requirements.txt) dùng torch2.0.1; [setup.py](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/setup.py) dùng torch>=1.13.0. Loại claim này. Kế hoạch môi trường của Codex đã dùng dependency list từ setup.py và pins tương thích riêng, không lấy danh sách của A. Đóng correction1/1, không vòng2. [Receipt cuối](../../outputs/v29/provenance/agr41_final_review.json).
