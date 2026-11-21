# Perception–distortion và đường biên

Kết luận: w tạo tập ứng viên; không bảo đảm metric đơn điệu hoặc tạo đúng biên lý thuyết.

Nguồn: [Blau–Michaeli CVPR 2018](https://arxiv.org/abs/1711.06077), [StableSR](https://arxiv.org/html/2305.07015v2#S3.SS2), [implementation residual w](https://github.com/IceClear/StableSR/blob/master/ldm/modules/diffusionmodules/model.py).

Perception trong lý thuyết đo khác biệt phân bố output và dữ liệu thật; distortion đo sai lệch có reference. Điểm PQ chỉ là một proxy, không đồng nhất khoảng cách phân bố. Không suy định lý thành bảo đảm cho một đường quét hữu hạn.

Áp dụng: w∈{0,0.25,0.5,0.75,1}; giữ một checkpoint, latent và support. So với blend X/S và M1 trên cùng nguồn DEV_FIT, báo n và CI theo nguồn, theo năm nhóm lỗi C3. Giữ toàn bộ điểm, kể cả điểm bị lấn át; đường bao Pareto chỉ là phần mô tả bổ sung. C1 khóa luật G1 trước DEV_GATE.

w=0 là D(z) nguyên bản kể cả adapter đã train. Gain fidelity ở PQ thấp hơn chưa chứng minh đẩy biên. Decoder nhìn X có thể sao chép distortion, nên phải có metric theo từng lỗi, kiểm lag/support/gain và báo nhóm xấu đi.

Đối chiếu STATS_PLAN của C1 tại research-v5-panel 5959d6980c: matched-PQ cho phép nội suy giữa các điểm kề nhau theo thứ tự alpha trong đoạn đã chọn trên DEV_FIT; phải dựng lại phép ghép trong từng source-bootstrap draw. Không sắp xếp lại theo fidelity, ngoại suy ngoài support hoặc âm thầm bỏ draw không xác định. Cách ghép này là một functional ước lượng có độ bất định, không phải một waveform mới đã được chấm trực tiếp. Hiện chưa có đủ E3/full quality để chọn đoạn, w hoặc báo thắng frontier.

Khi các nội điểm blend đã có fidelity trên đủ nguồn nhưng còn thiếu PQ, có thể xác định các α tại đó E3 cao hơn blend trên cả Mel-SSIM và Multi-Mel-SNR. Trên từng đoạn giữa hai α kề nhau, lấy giao của hai bất đẳng thức tuyến tính theo đúng phép nội suy của P1. Khi đủ PQ, để cả hai hiệu tại PQ khớp dương thì phải có giao điểm PQ và mọi giao điểm phải nằm trong các khoảng α này, vì mỗi endpoint được so với giá trị cao nhất của blend tại mọi giao điểm. Giữ các khoảng rời nhau nếu có và ghi rõ điểm hòa. Đây là cách đọc lưới fidelity trong lúc hoàn tất PQ. [Quy tắc giao điểm của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e105622782d83f53b0ead17b771ff96a15a3bb25/docs/v33/G1_RULE.md) · [Lưới blend và phép nội suy của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/src/lanes/c3/matched_power_v34.py)
