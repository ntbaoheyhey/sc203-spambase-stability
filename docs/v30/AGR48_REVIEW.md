# AGR48 — kiểm nguồn và phạm vi cơ chế

Nhập nguyên bytes SHA256 `78db683d6870ea19174906c91103e31fa136b2923e42346fb80699e8d3b021ca`; mẫu độc lập 1/6/4 bằng `random.Random(fileSHA).sample(range(1,7),3)`. [Bản A](imports/AGR48_TAIL_PADDING_CARRY_MECHANISMS.md). Kiểm ngày 19/11/2026 UTC; không chạy model, metric hoặc fixture.

| Claim | Nguồn đã đọc độc lập | Kết luận |
|---|---|---|
| 1: zero-padding | `outputs/v25/provenance/upstream/source_index.json` và `infer_single.py:118–124`, SHA `3640281917e2dfe5f0aa29a03881a34600b0fc6506964eff5c57e30904abc55d` | Code có vòng `start<T` và right zero-padding. Index thực pin `ab32b2d`, không phải hai revisions A ghi. Với nominal 30s/stride20s, input chunk cuối chứa 10s signal và 20s padding; chưa chứng minh distribution shift hoặc mức hại. |
| 6: kết quả SI-SDR lịch sử | `docs/v25/REQUEST.md:12` | Request báo 64 clips từ **10 sources**, SI-SDR −2.04→+0.83dB và tail +7.40dB. Đây là báo cáo lịch sử của đồng đội, không phải K1+64 nguồn hay receipt mới được tái xác minh. Phải kèm TRAIN, SI-SDR/LSD, không lag compensation, không lưu chunks và output ON ngắn hơn46ms. |
| 4: concatenate không trim | `infer_single.py:173–195`; `src/v25/engine/core.py:73–78,246–249` | Upstream concatenate và save không trim về T; engine SC203 dùng `fit_length(raw,length)` trước output. Nominal 50s chỉ là mô tả hình học nếu mỗi decoded chunk đủ nominal30s; clock decoder thực phải đọc metadata. Không gán appended padding ngoài input vào các score SC203 trên common support. |

Không nhận các câu distribution shift, phase drift, audible muffling hoặc cơ chế gây hại đã xác nhận làm fact; đây là giả thuyết. Phép trộn có thể triệt tiêu khi pha khác không chứng minh pha thực khác hoặc có tác động cảm nhận trong cohort này. H4 đã khóa factorial pad×carry, không cô lập mọi nguyên nhân K1+; giữ prereg và không thêm thí nghiệm theo review.

Giao đúng correction1/1, giữ mẫu1/6/4. Yêu cầu pin đúng URL/revision, sửa đơn vị clip/source và phân biệt upstream với engine/common support. Bản gốc giữ nguyên; chưa nhận toàn bộ bảng HIGH hoặc self-check làm evidence. Các claim2/3/5 chưa được kiểm độc lập trong mẫu này; không trích literature mới từ chúng.
