C3 đã tính lại chi phí của cả ba cấu hình IAD vòng hai và D3 từ đầu ra gốc. Cả 10 lượt khớp với sổ chạy ở độ chính xác sáu chữ số thập phân của GPU-giờ.

| Cấu hình | Nguồn / biến thể render | GPU-giờ TRAIN | Giây worker render toàn lô | GPU-giờ render | Giây worker / giây nhạc đầu vào | Số waveform |
|---|---:|---:|---:|---:|---:|---:|
| Prompt-vocal | 32 / 224 | 7,562305 | 5.597,854 | 3,109919 | 0,8330 | 1.120 |
| No-prompt | 32 / 224 | 8,129610 | 5.369,993 | 2,983329 | 0,7991 | 1.120 |
| No-vocal | 32 / 224 | 7,202626 | 5.308,740 | 2,949300 | 0,7900 | 1.120 |
| D3, hai cách phối chung worker | 15 / 105 | 0 | 4.533,437 | 2,518576 | 1,4392 | 210 |

Mỗi hàng có một lần đo thời gian render toàn lô. C3 nhân `wall_s` của từng lượt với số GPU được cấp rồi chia cho 3.600 để tính GPU-giờ. Cột giây worker trên giây nhạc dùng thời lượng đầu vào tính mỗi biến thể 30 giây một lần. Ba lô IAD có 6.720 giây nhạc mỗi lô và 224 waveform tại từng w = 0 / 0,25 / 0,50 / 0,75 / 1. D3 dùng 3.150 giây nhạc và xuất 105 waveform cho mỗi phương án SEP_SM và SEP_SM_V trong cùng một lượt suy luận. [Bảng 4 từ scalar gốc](cost_t4.csv)

Ba cấu hình IAD đều hoàn tất 2.000 bước trên 147 nguồn TRAIN. No-prompt dùng 7,901735 GPU-giờ cho 1.978 bước đầu và 0,227875 GPU-giờ cho 22 bước tiếp, từ đúng checkpoint của lượt trước. Hai lần khởi động prompt-vocal gặp lỗi cấp phát. Log của cả hai ghi 0 thiết bị CUDA, 0 bước và 0 GPU-giờ. Thời gian kiểm thiết bị trong hai tệp `result.json` lần lượt là 0,006001 và 0,006712 giây. Số liệu gốc của C2 ở `42eb71dbfa`, của C4 ở `b7cff05a20`. [Từng lượt, nguồn số liệu và số GPU](cost_attempts.csv)
