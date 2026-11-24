# Diagnostics waveform theo C2-075

Báo độ dài native, support, peak, tỷ lệ mẫu chạm/vượt full scale, RMS candidate/C và lag ước lượng trong sidecar CPU trên Kaggle. Không đổi waveform đưa vào scorer, không align hoặc rescale và không dùng để chọn cấu hình từ protected splits.

Nguồn: [SciPy correlate](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.correlate.html), [correlation_lags](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.correlation_lags.html), [resample_poly và source implementation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.resample_poly.html). Correlate(candidate, reference) cho lag dương khi candidate trễ; kiểm lại bằng synthetic delay trên Kaggle. Dùng polyphase low-pass Kaiser5, downsample8, cộng correlation từng kênh sau trừ mean từng kênh; không gộp mono vì có thể triệt tiêu hai kênh. Chuẩn hóa bằng năng lượng đúng vùng overlap tại mỗi lag; tìm peak trị tuyệt đối trong ±250ms. Giữ cả dấu correlation, nhãn peak ở biên và peak dưới0,1. Đây là quy tắc mô tả đặt trước outcome IAD, không phải test ý nghĩa thống kê.

Raw RMS/peak tính trên float64 của support44100Hz [0,1320960); native length được ghi trước crop. abs>=1 là chạm full scale, abs>1 là vượt full scale; không tự suy méo clipping chỉ từ hai tỷ lệ này. Reference im lặng, candidate im lặng hoặc tín hiệu hằng sau trừ mean có trạng thái undefined; không điền lag0 giả. Độ phân giải lag là8 sample native, không báo là căn chỉnh sample chính xác. Nhạc tuần hoàn và phục hồi sinh có thể cho peak sai; kết quả chỉ phục vụ chẩn đoán.

Controls trên Kaggle: identity, gain2, delay+32 và-32samples, polarity inversion, silence. Mac chỉ AST/metadata; không chạy âm thanh hoặc thống kê.
