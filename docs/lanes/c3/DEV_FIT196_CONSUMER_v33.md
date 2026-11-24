# Kiểm tra dữ liệu DEV_FIT196

Kaggle đã kiểm độc lập đủ 196 mục thuộc 28 nguồn DEV_FIT, ở vị trí canonical bắt đầu từ 28. Tất cả kiểm tra tính toàn vẹn và hình học đều qua; đây chưa phải bằng chứng tái sinh mô hình hoặc tương đương metric.

| Kiểm tra | Kết quả |
|---|---|
| Tệp được đối chiếu SHA256 | 1.177 |
| Waveform được giải mã, đối chiếu PCM và subtype | 981 |
| Tensor được kiểm shape, dtype, hữu hạn và hash | 392 |
| Lời gọi mô hình / metric / GPU | 0 / 0 / 0 |

Tensor z_hat và z_x đều có shape NCT [2,64,645], FP32; chunk starts [0,880640], valid samples [1320960,442360]. Waveform có 1.323.000 frame stereo, 44.100 Hz; miền chấm [0,1320960). C/X/S dùng PCM16; S_FLOAT và Cv_FLOAT dùng FLOAT. Tệp S_author_reference.wav bổ sung ở mục đầu tiên được giữ và kiểm riêng.

Gói private `cementtttt/sc203-c3-v33-devfit196-consumer-r1`, version 1; result SHA256 `8efbce891dd413bcc03f3fb25a78cddadccf82efce5d973854ace202b59dd30d`. Input latent result `77a04d664e7a197912746f371085d331d967cb5a71396f018cc3e398f124f80a`. Receipt: `outputs/lanes/c3/provenance/c3-v33-devfit196-consumer-r1_verified.json`. Bản ghi C/X staging và receipt nằm trong `outputs/lanes/c3/releases/dev_fit196_reference_records_v33.json`. Máy Mac chỉ kiểm metadata/hash, không mở audio hoặc tensor. Kết quả hỗ trợ C4 đọc đúng các shard BLEND/M1 2–8 đã khóa; không đổi cohort E2 bốn nguồn hay E3 147 nguồn.
