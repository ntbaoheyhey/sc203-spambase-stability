# AGR48-C1 — đóng một vòng sửa, giới hạn cơ chế giữ nguyên

Nhập nguyên bytes SHA256 `d6511749bd9b20a292900667041f9c04ff5bf9d5894687d9f11af8db3d1a7b94`; giữ mẫu1/6/4. [Bản A](imports/AGR48_TAIL_PADDING_CARRY_MECHANISMS_CORRECTED.md), [receipt](../../outputs/v30/provenance/d11_agr48_c1_review.json). Kiểm ngày19/11/2026 UTC, đọc source và request đã pin; không chạy numerical fixture.

| Mẫu | Kiểm độc lập | Phạm vi nhận |
|---|---|---|
| 1 | upstream/source_index.json và infer_single.py:118–124, ab32b2d, SHA3640281917e2dfe5f0aa29a03881a34600b0fc6506964eff5c57e30904abc55d | Vòng start<T và zero-padding đúng. Input nominal30s/stride20s có final input10s thật+20s zero; tác động latent hoặc distribution shift chưa được đo. |
| 6 | docs/v25/REQUEST.md:12 | Báo cáo đồng đội64clips/10TRAIN sources, SI-SDR −2.04→+0.83dB và tail+7.40dB; không là K1+64source hoặc kết quả được tái xác minh. Giữ SI-SDR/LSD, không lag compensation, không saved chunks và ON ngắn hơn46ms. |
| 4 | infer_single.py:173–195 và src/v25/engine/core.py:74–78,246 | Upstream concatenate/save không trim về T; SC203 fit_length về input rồi score trên support của study. Con số50s chỉ là hình học nếu decoded chunks đủ nominal30s. Actual native clock và common1320960 vẫn quyết định phạm vi evidence H4. |

Đóng1/1, khôngC2. Không nhận các claim chưa lấy mẫu2/3/5, citation SaFa trong bảng hoặc self-check làm literature evidence mới. Crossfade có thể triệt tiêu trong điều kiện lệch pha không chứng minh lệch pha/cảm nhận thực trong cohort. H4 chỉ kiểm sensitivity pad×carry có điều kiện, không phân rã toàn bộ hiệu ứng K1+ hoặc chứng minh nguyên nhân duy nhất. Prereg, cohort, workers và gates H4 không đổi theo correction.
