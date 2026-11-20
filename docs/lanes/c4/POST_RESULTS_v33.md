# POST v33 trên DEV_FIT

POST đã có kết quả fast do C3 tính cho bảy cặp của nguồn 1184762; chưa đủ để kết luận chất lượng hay Pareto. C4 đã kiểm độc lập private v1, source, result và mọi binding audio/PCM/request; chỉ sao chép bảng, không tính metric hay thống kê trên Mac.

| Phạm vi | Bằng chứng |
|---|---|
| S và POST | 14 hàng, 7 cặp, 1 nguồn; CI theo nguồn chưa xác định cho panel. |
| Đã có | Mel-SSIM, Multi-Mel-SNR, LSD, KL và proxy theo loại lỗi. |
| Còn thiếu | Audiobox PQ, ViSQOL, vocal và FAD-CLAP. |
| C3 pin | 7a09d9f230d8fb5f18c28b1b57078bb3e90eb4d4. |
| Result SHA256 | 0a952c4bf60810ba1a9ae1c649ab5d71b47c36c82597a562f1b67fbd6a2fbd04. |
| Bảng và intake | outputs/lanes/c4/scores/v33_post_fast_p001/{rows.jsonl,intake.json}. |

Cấu hình vẫn Apollo configuration 2 chạy trên S PCM16 đã đọc lại, xử lý đủ 1.323.000 frames trước lấy support [0,1.320.960). Không đổi cấu hình sau số. Ba nguồn còn lại đã đóng gói theo shard plan trước kết quả; admission bị chặn bởi quyền đọc kho Apollo, trước mọi save. C4-074 xin C1 tạo canonical lock; mọi lỗi và package giữ nguyên.

Remedy transport: ba ref giang r1 đã authenticated-absent và park; r2 dùng hoangan269 đã có quyền đọc, giữ nguyên shard/source/configuration2. Fresh admission kiểm từng job; không tự retry save.

Shard p002-r2 đã COMPLETE/private v1 và VERIFIED bảy outputs của nguồn 1290444, configuration 2 không đổi; wall 110.38771072000003 giây. Result SHA 32bb2e9017bf23698951234e9bb0aae22da24e6d8d57ee2c677e64c659db8dc7. Fast/full requests v33_post_p002 đã qua C3 metadata validator, chưa là scores. P003-r2 đã single-save/private v1; p004-r2 đang fresh admission. Cả bốn nguồn giữ đúng shard plan, không chọn theo chất lượng.
