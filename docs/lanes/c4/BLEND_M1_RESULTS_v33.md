# BLEND/M1: kết quả fast đầu tiên

C3 đã chấm đủ 11 điểm blend (kể cả S/X) và M1 trên 28 cặp DEV_FIT thuộc 4 nguồn. C4 đã đối chiếu trực tiếp kernel private v1, source, result và toàn bộ audio/PCM/metadata bindings với request đã khóa tại11661ca694. Đây là kết quả fast; chưa thể kết luận đường Pareto fidelity–quality hay matched-PQ.

| Phạm vi | Bằng chứng |
|---|---|
| Cohort | 1184762,1290444,1492585,1683638; mỗi nguồn7 cặp; n=4 nguồn/28 cặp/336 dòng arm |
| Arm | S=alpha0,BLEND01..09,X=alpha1 và M1; không chọn thêm alpha |
| Có | Mel-SSIM,Multi-Mel-SNR,LSD,KL và proxy lỗi theo loại xuất hiện trong28 cặp |
| Chưa có | Audiobox PQ,ViSQOL,vocal và FAD-CLAP; CI95 cho toàn curve chưa nhận |
| C3 pin | 10ec3eafa325fbe298697853ed1d8f2a55cf1dad; result SHA17385e3efe62466c27a9ee781b84ee2a7d95fb0e005d2afd809e8b60dda0b7e5 |
| Scoring | APIv1.1,numerical pin aa1b21ce3106d75e6d771af9cf671dc9d2008ecc; raw support[0,1320960),không gain fit |

Bảng từng dòng được sao chép nguyên giá trị vào outputs/lanes/c4/scores/v33_blend_m1_fast_p001/rows.jsonl; intake.json giữ source/result/request hashes và hash từng dòng gốc. Không tính lại metric hoặc bootstrap trên Mac. C4-069 đã yêu cầu C3 aggregation CPU cho toàn curve: mean theo nguồn,paired delta so S,CI95 source-bootstrap10000/seed20261120,n nguồn/n cặp và undefined draws. E0 chỉ BLEND01/02/M1 không thay cho bảng đủ11alpha.

Các proxy loại lỗi chỉ có coverage theo28 cặp này, không xác nhận đã chấm đủ19 loại trên toàn DEV_FIT. Số liệu là khám phá n4; không mở DEV_GATE, không chọn cấu hình và không suy quality từ metric fast. POST vẫn theo request riêng6ca04c9fa8, viewer/source/result đã được C3-055 xác nhận; scores POST chưa nhận.
