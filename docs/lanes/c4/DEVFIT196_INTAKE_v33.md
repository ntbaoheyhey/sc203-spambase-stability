# DEV_FIT196: đã kiểm consumer và tạo bảy shard baseline

C4 đã kiểm độc lập bản phát hành 196 biến thể của 28 nguồn tiếp theo, canonical offset 28; không trùng bốn nguồn đã dùng cho E2. Bản phát hành khớp trọn bảy shard BLEND/M1 số 2–8 đã lập trước khi có kết quả. Consumer196 đã được kiểm độc lập và input manifests cho BLEND/M1 shards2–8 đã tạo, giữ nguyên membership và cấu hình.

C3 release commit `184597a7614d897a0c3338a99d8159ca05630f5f`, kernel private version 1 `cementtttt/sc203-c3-v33-latent-fit-p001-r2`, result SHA256 `77a04d664e7a197912746f371085d331d967cb5a71396f018cc3e398f124f80a`. C4 đọc lại bằng leased recipient hoangan269, kiểm source/version/privacy và result nguyên bytes; mọi file được khai báo trong 196 record đều có tên trong inventory remote. Đợt intake ban đầu là metadata/tên file; đợt consumer dưới đây bổ sung kiểm nội dung trên Kaggle.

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

Consumer cementtttt/sc203-c3-v33-devfit196-consumer-r1 đã COMPLETE/privatev1/PASS196/196, n28. Result SHA256 8efbce891dd413bcc03f3fb25a78cddadccf82efce5d973854ace202b59dd30d. C4 đọc trực tiếp trạng thái, source/version và result; source immutable ở 5540148c349f32a6e8c93af0087fcb9392b45cd8 dù manifest tại pin còn PREPARED. Không dùng nhãn PREPARED làm bằng chứng runtime.

Receipt kiểm file bytes/hash, C/X/S PCM16 và Cv/S_FLOAT FLOAT, decoded PCM hashes, z_hat/z_x finite float32[2,64,645], starts[0,880640]/valid_samples[1320960,442360]. C4 đối chiếu đủ196 receipt với latent records và canonical order. Bản ghi staged C/X tại cùng pin giữ channels2/frames1323000 và đúng hai file; C/X file+PCM hashes trùng latent mount. Không dùng latent record thay staged record của scorer. Private stage-fit-r3 và latent-fit-p001-r2 đã đọc lại bằng hoangan269.

Input manifests, delivery và scoring references đã tạo dưới outputs/lanes/c4/inputs/v33/devfit_p002…p008; proof outputs/lanes/c4/provenance/devfit196_consumer_intake_v33.json. Bản raw receipt metadata nằm ở inputs/v33/devfit196_consumer_receipt.json. Không tải audio/tensor về Mac; private dataset transport vẫn chưa hoàn tất. Giữ nguyên 11 alpha và M1 40 bước/lr0,05; package/guard/fresh admission là bước tiếp trước save.
