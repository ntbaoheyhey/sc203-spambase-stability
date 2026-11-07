# Báo cáo chạy v11 + v11b

## Tóm tắt (12 dòng)
1. Đã chạy A0/W/B-offline/L, pilot P1/P2, importance P4, P6 và khung P7; đang đóng gói Z.
2. R2/R3/R4 chưa chạy: toàn bộ ô xác nhận còn trống; không gọi Kaggle/upload/GPU.
3. G-P1 pilot **FAIL**, 0 metric tham chiếu vượt ngưỡng; hướng **P-B**.
4. Pilot 40 trial, 64 validation cũ, 5-fold; trial 7 chọn alpha0 trên 64 nguồn, bằng copy-input.
5. ΔPQ ARM−SonicMaster = -0.092296; không cải thiện vượt copy-input, không kết quả held-out.
6. 62 nguồn consumed được cách ly; P metadata247/82/83; R2 vẫn474, không reweight.
7. GPU 23.693540/36; còn 12.306460 tới trần, 10.306460 tới gate34; GPU mới0.
8. CPU đo được 0.181519 giờ; chưa bao gồm teardown/shell/research/compile/test CPU không instrument.
9. 8 hình (F1–F6 + 2 phụ lục), CSV nguồn, 24 cặp A/B local; chưa nghe thử; paper là khung, chưa sẵn sàng A/A*.
10. Acceptance tạm: 25 PASS / 3 FAIL / 10 NA; FAIL ở S8 (attestation compile), P3 (P1 chưa đủ), P13 (kiểm độc lập chưa đủ); S15/W7 chờ delivery.
11. Gate chỉ PROPOSED; mã/ledger cũ60/58 không được vận hành; receipt/lock/intent cũ giữ nguyên.
12. **Câu hỏi duy nhất:** Bạn có muốn điền đầy đủ khối xác nhận v11 để mở đối soát private và R2 trong trần36/gate34 không?

## Đã xác minh

- `outputs/v11_20261107T134644Z/a0-audit-20261107T134644Z.json`: 948 FLAC,2 archive,3 khóa khớp. Final audit xác nhận không submission-intent mới, ledger giữ hash.
- PREREG SHA256 `5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232`, commit85e4d58 trước pilot; split-final SHA256 `7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022`.
- `pilot-p1.json` và `pilot-hpo.json` (0c86476fb9e1b6b072ba603066fc636e60b3a04f82a8cd096e3f2c72099bc10c) chứa toàn bộ số pilot, 40 CSV theo nguồn. G-P1 FAIL là kết quả trên lưới rút gọn validation, không chứng minh mọi adaptive mixing thất bại.
- `importance-summary.json`: 13 bảng metric/objective, mỗi bảng200 bootstrap; nguồn inference48 cấu hình cũ. Xem CV R², biên độ/ngưỡng và confounding tham số inactive.
- `independent-audit.json`: 200 mean trial kiểm scalar +2 FAD covariance,7 CI pilot và mẫu CI importance; chỉ công nhận phạm vi aggregation. Waveform20/384 khớp SHA256 trong pilot-inputs.
- `figures-manifest.json`, `claims.json`, registry-final, tests-final, compile-receipt và paper-visual-check là chuỗi bằng chứng cho gói. Audio local không push; không publish/merge/comment.

## Giả định / chưa kiểm

- Không có metadata remote mới, không xác minh nguyên nhân process v8 chết; 403 lịch sử vẫn cần người kiểm token/owner.
- Không R2 được công nhận, không F/R3/R4, không train SonicMaster, không band oracle đầy đủ, không ablation/full150 trial/10seed/held-out mới. Không claim tái lập đầy đủ hoặc cải thiện paper.
- Copy thắng metric tham chiếu không chứng minh chất lượng nghe tốt hơn. COHORT_DIAGNOSTIC chỉ mô tả, không giải thích nhân quả. Chưa kiểm alias âm thanh giữa sourceID khác nhau.
- Nhịp45/60 phút chưa đủ thời gian quan sát; PUSH_MODE=none, không bơm chat. Caffeinate không bảo đảm qua tắt máy/gập không nguồn. Phase Z sẽ tạo DONE và kiểm cleanup.

## Blocker và đề xuất

Quyền trống; 403 lịch sử; gate cũ chưa amend; headroom pilot không đạt. Xem BLOCKERS/NEEDS_HUMAN. Khuyến nghị trước hết quyết định có mở R2 không; giữ kết quả âm, không tuning lại từ validation/test. Ba bước tối đa có dự toán và nguồn ở NEXT_EXPERIMENTS.
