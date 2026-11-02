# Ablation thứ tự phục hồi trên validation

Giao thức bổ sung tại commit20bd693, trước inference mới. Chỉ dùng đúng12
clip validation cũ, không đổi checkpoint, metric hoặc ngưỡng. Cấu hình:
CPU fp32,4threads,5s chunks,50% overlap; D=denoise,R=dereverb có guard10dB,
S=tách vocals. S(R(x)) là stress test vì dereverb được học cho vocals.

| Nhánh | Đồ thị | Nguồn output |
|---|---|---|
| base | S(x) | WAV pilot, metric đối chiếu lại sai khác≤1e-6 |
| pre | S(D(x)) | WAV pilot, không suy luận lại |
| post | R(S(x)) | WAV pilot, không suy luận lại |
| full | R(S(D(x))) | WAV pilot, không suy luận lại |
| denoise_after | D(S(x)) | Suy luận CPU mới |
| dereverb_before | S(R(x)) | Suy luận CPU mới |
| reverse_full | D(S(R(x))) | Suy luận CPU mới |

Không chọn nhánh tốt nhất để công bố. Báo mọi clip và sáu contrast đã định
trong script; ba contrast thứ tự là D(S)−S(D),S(R)−R(S),D(S(R))−R(S(D)).
Dùng bốn nhóm source clip cho mô tả; chưa có song ID nên không coi đây là
thí nghiệm xác nhận hay suy luận cấp bài. Timing là từng stage chạy thực,
không cộng thời gian nhánh chia sẻ.

Lệnh: `python scripts/run_order_validation.py --pilot-root <original-pilot> --config configs/order_validation.json`.
Sau khi run.json completed=true: `python scripts/analyze_order_validation.py`.
CSV điểm mới và reused_hashes.csv trong results/v2/order-validation-20261102;
WAV output mới giữ cục bộ trong audio/, không đưa hàng trăm MB vào Git.
Kết quả đầy đủ sẽ được ghi thêm sau khi tất cả12clip hoàn tất.
