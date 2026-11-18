# K7 — định tuyến trước cohort và trước số

Quyết định 2026-11-18T06:43:50.046263+00:00. K1+ scale đã có verdict và long-proxy đã chấm; helper `k7_prerequisites.py` ghim result64 và receipt đã kiểm vào allocator/stage/inference, không chỉ dựa vào pilot cũ. K7 vẫn giữ nguyên prereg, gates, arms, source seed, waveform/latent contracts; đây là thay đổi điều phối.

Đã kiểm: receipt `outputs/v29/provenance/k7_owner_quota_readback.json` ghi lquangnhtt còn 0.002609498611111111 quota-hour; aajayagh còn 14.3843580875 ở thời điểm đọc. Read-only API của aajayagh không đọc được private clean-stage của lquangnhtt (HTTPError); chưa có lần submit hoặc mount thất bại, không suy mã HTTP hoặc permission nguyên nhân từ tên exception.

Chọn tietietie cho K7 pilot. Aajayagh đang đủ năm CPU sessions K2/K3, còn tietietie có 8.532927155 quota-hour tại receipt và không có active session đã biết. Cohort vẫn tuyển từ batch2/lquangnhtt, giữ nguyên clean hash/labels/provenance. Dùng lại đường `train_stage_worker.py` lấy C từ đúng revision của SonicMasterDataset trên Hugging Face ngay trong job stage của owner mới; không tải audio lên Mac, không đổi sharing, không tạo dataset/transport. Restage đúng16 C đã chọn và48 X proxy, không label lại hoặc tính lại metric. Trước inference, mọi C phải trùng SHA256 với recruitment, không chỉ một nguồn. Sai hash là lỗi kỹ thuật, giữ bằng chứng và không chạy inference.

Giả định cần kiểm trên Kaggle: export FLOAT bằng runtime đã pin tạo lại byte-identical C. Chưa có kết quả restage tại thời điểm viết. Stage receipt phải ghi clean hash parity và transfer cost riêng. Runtime/model lấy `k0-stage-tietietie-r1` đã COMPLETE; adapter khoa học giữ đúng source đã qua fixtures. Mỗi GPU vẫn chạy identity trước science; đọc quota thật và kiểm cap/exact ref trước launch. Không chọn source/arm theo quota hoặc số metric. Không chạy latent trước waveform prerequisite.


Cập nhật sau stage r2: preparer latent nhận `--stage-attempt 2`, lấy owner từ stage đã kiểm, bind K1+ scale prerequisite và runtime cùng owner; không hardcode lquangnhtt/r1. Adapter/inference worker không đổi byte, không fixture/comparator mới. Latent vẫn chỉ được package sau waveform inference16/identity2 PASS; chưa có package hoặc launch tại thời điểm sửa. [Receipt mã](../../outputs/v29/provenance/k7_latent_routing_source_audit.json).
