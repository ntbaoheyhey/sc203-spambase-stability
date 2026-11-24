# Phương án loss nếu PQ giảm khi tăng w

C2 đã chuẩn bị feature matching trên waveform như một phương án khi PQ giảm ở w lớn. Ba cấu hình vòng hai đã khóa dùng cùng loss tái tạo E3 gồm L1 waveform và MR-STFT. C3 đo Audiobox PQ độc lập. [Quyết định vòng hai](../DECISIONS.md) · [Thẻ AT7 đã đối chiếu nguồn](../ag_import/AT7_feature_matching.md)

HiFi-GAN cộng L1 trung bình giữa các feature map cùng tầng của waveform sạch và waveform sinh. EnCodec dùng discriminator phổ nhiều độ phân giải. [HiFi-GAN, phương trình (4)](https://arxiv.org/pdf/2010.05646) · [Hàm feature_loss của tác giả](https://github.com/jik876/hifi-gan/blob/4769534d45265d52a904b850da5a622601885777/models.py#L251-L257) · [EnCodec](https://arxiv.org/abs/2210.13438)

Động cơ ban đầu là PQ của E2 oracle trên bốn nguồn giảm từ 7,378 ở w=0 xuống 7,146 ở w=1. C3-v34-031 cũng ghi nhận PQ giảm ở w=1 trên 32 nguồn. Prototype C2 fit critic ba tỷ lệ bằng hinge loss trên C và S của TRAIN, rồi khóa critic khi tính L1 đặc trưng giữa IAD và C trên cùng crop, gain và support. Gradient đi về adapter. Thiết kế dự phòng dự kiến chọn trọng số bằng độ lớn gradient trên TRAIN và dùng trọng số 0 cho đối chứng cùng khởi tạo, crop và số bước. [Đường Pareto của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e8dce31f361dc2c00c3766c6585f701452f86f7d/docs/v34/P1_PARETO.md)

Smoke native đã hoàn tất trên hai nguồn TRAIN và hai nguồn DEV_FIT. Critic có 132.915 tham số, nhận hai cập nhật từ TRAIN rồi đóng băng cho hai cập nhật adapter. Nhánh feature matching nạp trọng số critic theo SHA và manifest TRAIN. Worker CPU chạy 125,94 giây. Các cửa sổ DEV_FIT chỉ kiểm kích thước và tính hữu hạn. [Kết quả smoke](../../../../outputs/lanes/c2/jobs/c2-v34-feature-smoke-r1/collected/iad-feature-smoke/result.json)

**Trước phép thử đảo cực tính.** Với x và −x có cùng phổ biên độ, L1 đặc trưng có phân biệt được hai waveform này không? Dùng cặp x/x làm mốc 0.

**Sau phép thử đảo cực tính.** Trên CPU với PyTorch 2.8.0, seed 203, critic C2 vừa khởi tạo nhận 8.192 mẫu stereo tổng hợp. Kênh trái là sin 80 chu kỳ, kênh phải có biên độ 0,7 và lệch pha +0,3 radian. Hai phổ biên độ FFT trùng nhau. L1 đặc trưng bằng 0 cho x/x và 0,142744 cho x/(−x). Vì vậy C2 giữ cùng cực tính khi ghép waveform. [Critic và phép tính feature matching](../../../../src/lanes/c2/iad/feature_matching.py)
