# Điều kiện đầu vào cho adapter

Muốn đo thông tin riêng của X, C2 cần một adapter cùng kiến trúc học trên tín hiệu mà decoder gốc đã có thể tạo từ latent. DFT0 thay đồng thời đường điều kiện và số tham số học.

StableSR điều khiển mức truyền đặc trưng của ảnh đầu vào sang decoder bằng một hệ số ở lúc suy luận. Quét hệ số cho thấy ảnh hưởng của đường truyền, còn đối chứng về nguồn thông tin cần thay tín hiệu đi vào cùng đường truyền ấy. [StableSR, mục 3.2 và 4.4](https://arxiv.org/html/2305.07015v2)

FlashSR so cùng Student LDM với các vocoder khác nhau. SR Vocoder nhận waveform độ phân giải thấp bên cạnh mel và cộng đặc trưng âm thanh ở nhiều tầng upsampling. So sánh giữa các vocoder thay đổi cả cấu trúc. Vì vậy C2 giữ nguyên toàn bộ 229.856 tham số học trong phép so IAD với IAD-S. [FlashSR, mục II-B và bảng I](https://arxiv.org/html/2501.10807v1) · [SRVocoder.py của tác giả](https://github.com/jakeoneijk/FlashSR_Inference/blob/2292814a7ef74f61a5479c8d96e653d2f90f369d/FlashSR/SRVocoder.py)

AudioGAR cho thấy riêng việc thích nghi decoder với latent gần phân phối sinh cũng có thể cải thiện kết quả. C2 giữ cố định ẑ, encoder, decoder, thứ tự crop, loss và seed. IAD-S đọc bản FLOAT của S = D(ẑ) đã có trong cùng release, cắt tại tọa độ dùng cho X. Cách này cho hai arm cùng số lượt encoder, decoder và adapter tại mỗi bước. [AudioGAR, mục 3.3 và 4.3](https://arxiv.org/html/2610.05691v1)

Ở IAD-shuffle, C2 giữ checkpoint học từ X, ghép mỗi nguồn DEV_FIT32 với một nguồn khác có cùng chiều dài bằng seed cố định, rồi giữ cặp ghép cho cả năm mức w. C3 có thể so từng cặp output với đích và với nguồn cho X, kể cả mốc w = 0, để phân biệt suy giảm fidelity với dấu hiệu sao chép. Đơn vị bootstrap là nguồn. CI bao gồm 0 chỉ cho thấy độ bất định của chênh lệch. Kết luận tương đương cần biên tương đương đã định trước.

Để đo dấu hiệu sao chép, đề nghị C3 chiếu hiệu Y_shuffle(w) − Y_X(w) lên hiệu X_cho − X_đích, chia cho năng lượng của hiệu đầu vào trên cùng support stereo. Hệ số bằng 0 khi thay X không đổi output, bằng 1 khi output chép nguyên điều kiện của từng arm. Ghi thiếu nếu mẫu số bằng 0. Báo thêm độ gần của mỗi output với X_cho và mức giảm fidelity so với C_đích. CI theo nguồn đích điều kiện trên hoán vị đã khóa. Phép chiếu là chẩn đoán, không chỉnh gain hay lag của audio.
