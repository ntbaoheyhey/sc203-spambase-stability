# AGR43 — kiểm route aggregate cùng owner

Đã kiểm 2026-11-18T10:56:21.649711+00:00. Nhập nguyên bytes từ đường dẫn OUTBOX, SHA `9cf85e7c9865fce38eccd26977cddb7a7c67efde3ae30097f09f44db5c289c2f`; folder A chỉ đọc. Mẫu SHA chọn claims 1/2/4. SELF_CHECK không thay kiểm độc lập.

| Claim | Kết quả | Phạm vi nhận |
|---|---|---|
| 1, statistical fixtures bất biến | PASS có giới hạn: kiểm lại 14 bindings qua `checked_sources()`; các contracts/scalar/finish khớp fixture đã commit. | `stitch_aggregate.py` có profile decision riêng; chỉ các entry points dùng bởi scalar worker giữ source-exact, không phải cả file bất biến. |
| 2, provenance hash e75aa8 | PARTIAL: đó là hash `k7_decision_source_bindings.json`; hash `k7_owner_scale_source_audit.json` là d78d3617. | Không thêm fixture hoặc đổi statistical contracts; orchestration cùng owner là code mới. |
| 4, verifier metadata-only | PARTIAL: đọc imports/main xác nhận không chạy estimator/bootstrap. Hash 57c579 thuộc `verify_k7_scale_stage.py`, không phải owner verifier. | Owner verifier thực có SHA `903dae2f437db1348aeb79dc373e93534784a387bd44537a409ca7e809017102`. Chưa có aggregate result để tuyên bố verifier runtime PASS. |

Ngoài mẫu, claim5 phải thu hẹp về route đang dùng: chưa xóa mọi transport lịch sử. Claim6 phải dẫn trực tiếp source order/confirmation exclusion và FAD loop; API chưa xác nhận 64 mounts. Bản A thiếu file:line và SHA đầy đủ. Yêu cầu correction duy nhất1/1; không dùng rev rút gọn như Git commit. Không mở transport/fixture, không đổi gate/cohort. [Receipt và source hashes](../../outputs/v29/provenance/agr43_review.json).
