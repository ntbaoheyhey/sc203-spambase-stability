# C4 v33 — hành động tiếp

1. Stage8-r2 đã VERIFIED16/16 file/PCM/geometry trên Kaggle, tám nguồn POOL_TRAIN. Giữ r1 ADMISSION_BLOCKED404; không có GPU train hay metric trong stage8.
2. Review và checkpoint wrapper DFT0. Training-controls-r2 đã VERIFIED 11/11; dùng proof mới, giữ r1 9/9 lịch sử.
3. Official C2 delivery6c632823c02d8d8ed967e76b40751445189f17d2/code c2e18eb14ba516ceff9942aa42082f7cf0e971a7: giữ200 bước/8 nguồn/lr1e-4/seed20333/FP32/accum4/frames96/halo16; chỉ thêm no-X/output. Server7200s/trainer7020s, charge4GPU-h trong E2a10. Delivery JSON đã push 486fcef433 và mechanics đã readback độc lập. Wheel viewer cần canonical lock C1 theo C4-042 trước GPU save.
4. Hoàn thiện resume C4 từ checkpoint chính DFT0 có hash trước dài hạn; không resume checkpoint IAD. Full E2/E3 step budget chưa được C2 khóa.
5. C3 API v1.1 aa1b21ce31 đã ACK candidate common support, numerical prefix smoke còn mở. Adapter renderer phải giữ reference_record, canonical identity, file/PCM hash và full clip. Khi C3 release X/S PCM16/Cv FLOAT bốn nguồn đầu/all28, chạy11 BLEND+M1 rồi chuyển request chấm C3.
6. POST config2 và đúng hai D3 xử lý full clip trước crop. Cần scorer/vocal-extractor pin; seed bootstrap20261120. Chưa có score/verdict.
7. Diagnostic matched-PQ tối đa1 actual point/vòng,2 tổng; C3 ACK ngân sách, cần ACK run pin. Main uncertainty vẫn whole-functional bootstrap.
8. Mỗi kết quả cập nhật RUNS/STATE/STATUS rồi push. Gửi C1 MERGE_READY immutable khi cần tích hợp. Giữ automation PAUSED thực đọc, một dispatcher collect-only dưới caffeinate. A4 không khả dụng; tự nghiên cứu.
