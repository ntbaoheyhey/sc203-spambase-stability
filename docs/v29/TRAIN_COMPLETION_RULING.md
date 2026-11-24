# Ruling kỹ thuật — worker Mel hoàn tất, platform cancellation giữ nguyên

Lập 18/11/2026 sau collection và trước package/submit selection aggregate. Exact ref `lquangnhtt/sc203-v29-train-melband-kj-r1` có platform status `CANCEL_ACKNOWLEDGED`. Không sửa manifest thành COMPLETE, không submit lại hoặc chạy lại model.

Đã kiểm [receipt](../../outputs/v29/provenance/melband_kj_screen_verified.json): 31 output metadata hashes, result `COMPLETE_V29_TRAIN_SCREEN`, đủ 24 source records × 5 input operations, cohort/prereg/stage/source hashes và hai environments cùng T4/FP32. Result SHA256 `3ea742da5db25f573fa6dc8f7c1b7112f8ee0a9d12ffdfff42884184e09980c3`. Worker ghi 968,491871 s; session timeout yêu cầu 994 s theo quota thật. Log còn có bước xuất notebook sau worker. Quota sau là 0,002609498611111111 h. Gần hết quota là giải thích khả dĩ cho platform cancellation; chưa gọi đó là nguyên nhân được API xác nhận.

Helper chung yêu cầu platform COMPLETE sẽ bỏ một worker đã hoàn tất. Chỉ preparer v29 selection được nhận ngoại lệ exact ref này khi receipt đã commit, mọi output hash và 24 records khớp, worker status COMPLETE và settings giữ nguyên. Đây là sửa gate hạ tầng, không nới gate khoa học. Giữ nguyên gate, calibration và kết quả FAIL của hai native separators. Mel có residual accompaniment; native_resum là NOT_APPLICABLE_IDENTITY, không bằng chứng stem quality.

Selection thử mount đúng owner trước, chỉ đọc metadata và ghi quyết định, không model/metric/bootstrap mới. Không có test package hoặc đổi admission guard. Nếu mount nguồn terminal này bị từ chối, giữ rejection evidence trước khi thiết kế một remedy metadata; không recompute DONE hoặc dựng kênh truyền audio/embedding.

## Remedy sau rejection cùng owner

Lần submit selection r1 lúc 06:05 UTC bị server từ chối; manifest giữ `SUBMISSION_REJECTED`, `invalid_kernels` chỉ đúng Mel r1, không invalid dataset. Không có selection runtime hoặc metric của r1. Hai COMPLETE screens vẫn có thể mount đúng owner.

R2 giữ hai mounts COMPLETE; ba file metadata Mel (result và hai environments) được đóng nguyên bytes vào chính code package private dùng sẵn, hash đối chiếu với collection và commit. Không có audio, weights hoặc CLAP embedding trong ba file; không dataset mới, không đổi sharing, không job transport hoặc tài khoản khác. Đây là chuyển lại metadata qua đường package hiện có sau khi mount cùng owner đã thất bại. Không chạy lại bất kỳ separator hoặc metric nào. Worker vẫn kiểm result/cohort/prereg/settings/hash trước cùng luật chọn tối thiểu hai. Chỉ một remedy này; không đổi kết quả TRAIN hoặc mở test.
