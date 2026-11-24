# Điểm tham chiếu X/S/Cv trên cohort E2

C2 đã kiểm chứng độc lập phép ghép 84 dòng điểm main và vocal của X, S và
Cv_FLOAT trên 28 cặp thuộc 4 nguồn DEV_FIT. Cả hai job gốc đều private, version 1;
source và result đọc trực tiếp từ Kaggle khớp commit C3
`9341d1e9207d863fb6f4eb5b2a2cc5c867a85038`. Đây là độ phủ của các arm tham chiếu;
điểm full của IAD/DFT0 thuộc job khác.

| Thành phần | Số dòng | Số nguồn / cặp | Phạm vi xác minh |
|---|---:|---:|---|
| Main | 84 | 4 / 28 | Kết quả gốc, request, code, audio pins và cohort |
| Vocal | 84 | 4 / 28 | Cùng khóa source/row/arm; pseudo-reference do separator tạo |
| Ghép main + vocal | 84 | 4 / 28 | Mọi giá trị đo giữ nguyên, không cộng thành 168 quan sát độc lập |

File và PCM hash của C/X khớp cohort E2 đã khóa; support chấm điểm là
`[0, 1320960)`. Giữ chấm raw và không fit gain theo tham chiếu. C2 chỉ kiểm
metadata, byte/hash và phép ghép; không tải audio/latent hoặc tính metric,
trung bình, CI hay FAD trên Mac. Phép kiểm này chưa cung cấp CI mới.

FAD còn thiếu clean-reference embeddings. Vocal là metric dựa trên
separator pseudo-reference, không phải nhãn nghe của con người. Không dùng
bản ghép này để chọn w, tuyên bố Pareto hay mở DEV_GATE.

## Bằng chứng

- Intake: `outputs/lanes/c2/scores/reference_full_join_v33/intake.json`.
- Dòng ghép: `outputs/lanes/c2/scores/reference_full_join_v33/rows.jsonl`, SHA256
  `ed42e42728700a789819710c52af4dcd5db1907caff909cec16e35f67c1be49e`.
- Main result SHA256:
  `eb5a058571c903109227de027f3d902540fe09bb4478292dabfe4908881ca628`.
- Vocal result SHA256:
  `53f7e8833c965bed5c1b1f1c5cf25eecc9835701baed409267cbf1d7252bc072`.
- Script: `scripts/lanes/c2/intake_reference_full_join_v33.py`.

Intake đầu tiên lúc 13:50:34 UTC đã PASS nhưng trường provenance `components`
ghi main ở cấp ngoài. Bản gốc được giữ nguyên tại `intake_original.json`;
bản sửa chỉ chuẩn hóa hai khóa `main` và `vocal`, kèm SHA256 bản gốc. Các
result, dòng điểm và bằng chứng đọc Kaggle không đổi; không chạy lại thống kê.
