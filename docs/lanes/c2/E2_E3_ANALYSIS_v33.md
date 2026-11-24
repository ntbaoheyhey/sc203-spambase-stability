# Cách đọc kết quả E2 và E3 trên DEV_FIT

Mục tiêu là biết X giúp lấy lại độ trung thực ở đâu và có làm chất lượng cảm nhận hoặc lỗi đầu vào xấu đi không. Tài liệu này hướng dẫn bảng thăm dò; không thay luật G1 của C1, không mở DEV_GATE và không chọn cấu hình từ một điểm số riêng lẻ.

## Các đối chiếu cần trả về

| Thí nghiệm | Đối chiếu cùng nguồn và biến thể | Ý nghĩa và giới hạn |
|---|---|---|
| E2 | Từng mức IAD w = 0,25; 0,5; 0,75; 1 so với C_ORACLE_ROUNDTRIP | Thay đổi khi thêm adapter và thông tin X vào decoder dùng latent sạch. |
| E2 | DFT0_ORACLE so với C_ORACLE_ROUNDTRIP | Thay đổi khi fine-tune decoder không nhìn X. |
| E2 | Từng mức IAD so với DFT0_ORACLE | So hai chiến lược thích nghi cùng dữ liệu, bước và loss. IAD có 229.856 tham số học; DFT0 có 78.122.626, nên chưa cô lập tác dụng của X ở cùng capacity. |
| E3 | Từng mức IAD so với IAD_SONIC_w0000 | Lợi ích so với decoder gốc trên cùng latent dự đoán và cùng đường render FLOAT. |
| E3 | IAD, DFT0 thực tế, 11 điểm blend X/S và M1 | So toàn bộ tập ứng viên ở fidelity và quality tương đương. Cần đủ điểm full trước khi nhận xét đường biên. |

Giữ đối chiếu reference với chính nó làm kiểm tra hiệu bằng 0. Giữ mọi mức w đã khai báo, kể cả điểm xấu. C_ORACLE_ROUNDTRIP là D(E(C)); Cv_FLOAT là D(E(X)); IAD_SONIC_w0000 là D(z_hat). Ba tên này không thay thế nhau. S là bản xuất PCM16 của tác giả; khác biệt với FLOAT phải được báo riêng, không sửa waveform để ép trùng.

## Đơn vị và độ bất định

Pilot hiện có 4 nguồn, 28 cặp. Theo metadata đã khóa trong `outputs/lanes/c2/devfit4_coverage_v33.json`:

| Nhóm | Số nguồn | Số cặp |
|---|---:|---:|
| EQ | 4 | 14 |
| Dynamics | 3 | 6 |
| Reverb | 3 | 6 |
| Amplitude | 4 | 14 |
| Stereo | 2 | 4 |

Các nhóm chồng lấp; không cộng các hàng để tăng cỡ mẫu. Có 15 loại lỗi hiện diện, còn 4 loại không có quan sát trong pilot. Bảng 19 loại giữ rõ các ô thiếu. Hai nguồn có vocal và hai nguồn instrumental theo nhãn C3; không dùng nhãn nghe do Codex tự gán.

C3 tính trung bình các cặp hợp lệ trong mỗi nguồn rồi trung bình đều nguồn, giữ cùng cặp cho candidate và reference. Bảng ghi số nguồn, số cặp, mean, paired delta và CI95 bootstrap theo nguồn. Dùng chung draw cho các endpoint có cùng membership theo chính sách C3 hiện hành; chỉ một nguồn thì báo điểm mô tả và CI thiếu. Đây là thăm dò cỡ mẫu nhỏ; CI từng ô không phải dải tin cậy đồng thời của cả đường biên.

## Ghép provenance và coverage

Fast IAD và DFT0 được chấm từ hai request khác nhau. Mỗi arm giữ nguyên request hash, result hash, source hashes và audio pins của nó. Ghép theo row_id, source_id, split lock, C/X/reference hashes và cùng support; không sửa request hash để làm chúng bằng nhau. Không lấy hiệu giữa hai mean có membership khác nhau. C3 thực hiện mọi metric, hiệu, bootstrap và FAD trên Kaggle; Mac chỉ kiểm binding và định dạng lại số đã có.

Fast gồm Mel-SSIM, Multi-Mel-SNR, LSD, KL và proxy riêng từng loại lỗi. Thiếu PQ, ViSQOL, vocal hoặc FAD thì ghi thiếu; không suy chúng từ fast. Main và vocal phải được ghép có kiểm tra trước khi coi một hàng là đầy đủ. FAD là phép tính trên tập embedding, không phải trung bình một trường FAD theo clip.

Chẩn đoán lag, độ dài và RMS/gain dùng waveform thô; không align hoặc fit gain theo bản sạch để nâng điểm. Các lỗi đồng xuất hiện chỉ cho phép mô tả theo nhóm, chưa cho phép diễn giải như can thiệp nhân quả trên một lỗi đơn. Không nội suy để tạo điểm matched-PQ giả, không đưa ra Pareto hoặc G1 verdict khi coverage chưa đủ.
