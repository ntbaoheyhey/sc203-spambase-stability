# DEV_FIT196: metadata đúng thứ tự, còn bước kiểm dữ liệu trên Kaggle

C4 đã kiểm độc lập bản phát hành 196 biến thể của 28 nguồn tiếp theo, canonical offset 28; không trùng bốn nguồn đã dùng cho E2. Bản phát hành khớp trọn bảy shard BLEND/M1 số 2–8 đã lập trước khi có kết quả. Chưa tạo input manifest cho baseline vì còn thiếu consumer receipts trên Kaggle.

C3 release commit `184597a7614d897a0c3338a99d8159ca05630f5f`, kernel private version 1 `cementtttt/sc203-c3-v33-latent-fit-p001-r2`, result SHA256 `77a04d664e7a197912746f371085d331d967cb5a71396f018cc3e398f124f80a`. C4 đọc lại bằng leased recipient hoangan269, kiểm source/version/privacy và result nguyên bytes; mọi file được khai báo trong 196 record đều có tên trong inventory remote. Đây là kiểm metadata/tên file, không thay kiểm nội dung tensor/PCM.

Script: `scripts/lanes/c4/intake_v33_devfit196_release.py`. Proof: `outputs/lanes/c4/provenance/devfit196_release_intake_v33.json`. Toàn 196 record hashes, canonical identities, split lock, geometry, author PCM16/internal FLOAT và source pins tại submission đều khớp. Một file author CLI reference chỉ có ở sample kiểm parity; không giả định mọi item đều có file này.

| Shard BLEND/M1 | Nguồn | n nguồn / cặp |
|---|---|---:|
| 2 | 1810489, 1857976, 1883104, 1909008 | 4 / 28 |
| 3 | 1995123, 2060997, 2061686, 2139474 | 4 / 28 |
| 4 | 2153555, 694009, 934870, 1235226 | 4 / 28 |
| 5 | 1352918, 1433631, 1452823, 1487921 | 4 / 28 |
| 6 | 1514378, 1559044, 1614269, 1649615 | 4 / 28 |
| 7 | 1656490, 1662115, 170274, 1707899 | 4 / 28 |
| 8 | 1766847, 2235925, 1085262, 1111265 | 4 / 28 |

Trước khi prepare/run, C3 consumer phải giao hash file và PCM đã đọc thật, subtype của C/X/S/Cv, S/Cv FLOAT32 PCM hashes và kiểm tensor finite/shape/dtype/chunk geometry. C4-090 đã gửi yêu cầu. Không suy numerical proof từ record hash, không tải audio/tensor về Mac; private dataset transport cũng chưa hoàn tất. Giữ nguyên 11 alpha và M1 40 bước/lr0,05; không thay thứ tự cohort hoặc chọn nguồn theo điểm.
