# Kiểm chứng bổ sung v12

Đã xác minh bằng receipt; đây không phải chạy lại HPO hoặc chấm test.

| Phần | Kết quả | Bao phủ / giới hạn |
|---|---|---|
| ARM | 2496 dự đoán khớp trên 39 lượt; sai số trung bình tối đa 1.78e-15 | 14/150 trial và25/25 seed/ablation; fit cùng sklearn, suy luận cây/MLP/nhãn/fold riêng |
| Waveform | 112 giá trị đạt; max 2.45865749e-08 ≤1e-7 | 4/64 nguồn,24/384 candidate và4target; FFT/SSIM/projection độc lập, mel primitive chung |
| PQ | 28/28 đạt; max 2.86102295e-06 ≤1e-4 | Checkpoint pin, CPU103859112 tham số; kiến trúc/toán tử mạng gốc, orchestration riêng |
| CLAP | FAIL tại nguồn1507582,alpha0.25: 0.000107280921027 >1e-4 | Dừng mẫu thứ2, không retry/nới ngưỡng; nguyên nhân chưa xác minh |
| Identity | 948file/474nguồn khớp hashfile+PCM,0nhóm trùng khác nguồn/split | Không loại trừ near-duplicate, đổi gain hoặc crop khác |

P13 vẫn FAIL: CLAP không đạt và chưa đủ5% learned embedding. Kết quả này không xác định cache cũ sai hay nguyên nhân sai lệch; FAD/cấu hình/ngưỡng cũ giữ nguyên. Hai lỗi CPU khởi chạy (namespace resample và schema receipt) được sửa mỗi lỗi một lần, log và snapshot mã giữ lại; syntax lỗi trước launch ghi riêng. Ba lượt lỗi đều vào registry, CPU không đo ghi null.

## Bằng chứng

- predictor: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/predictor-audit.json`, SHA256 `d12ba129ac12847733d23bc8439c16f57dca8d11c63ac477ac59cc93df2e3159`.
- waveform: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/waveform-audit.json`, SHA256 `70c9f949d5d81bf8d10536c5ce8e14aad564c3e179100388610db6af78ae5dbe`.
- pq: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/learned-pq-repair1/learned-pq-audit.json`, SHA256 `8bfc3f407a623297cbf119a26dfcc6bf79d76d7321c7880713ff5fb078ccc14d`.
- clap: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/learned-clap-blocker.json`, SHA256 `2e71014cc1c130d134c2131e3d317a6672f339dcbe13c875ed1e67b1c771b161`.
- identity: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/audio-identity-repair1/audio-identity-audit.json`, SHA256 `a86cac552ef64514a912802bf8de40595b0de9c15f7d790eb5ca474825a4583c`.
- integrity: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/current-integrity.json`, SHA256 `8a62d58e2ee901f4e4700c62628aa957938f34a278e7da829a8207bf911a9e68`.
- registry: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/registry-continuation.json`, SHA256 `30504f6bebcf8302704b33fa52b206d0dcbb22ae6a404251c28c1c989edcf0f8`.
- failures: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/failed-attempts-accounting.json`, SHA256 `ceadbae241b5fe6a37cfb41385a10e4cdad3b99ef3598eb78c21ffb8ad4a8b5f`.
- pdf: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/build-receipt.json`, SHA256 `1c93d1a4491019a87572500d9ca62dee5c88a7250c1cfe63212f88e1a71ad63f`.
- visual: `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/paper-addendum/visual-qa.json`, SHA256 `201178ed4e0fdeddffc3b3d772f454fdefd4dccad4cb27cb07aa926232cc9914`.

## Chưa làm / giả định

Không R2/R3/R4, P1-full329, bandoracle đầy đủ, fullmethod hoặc test83. Không suy PQ thành đánh giá người nghe; COHORT_DIAGNOSTIC chỉ mô tả. Không khẳng định độc lập toàn bộ solver sklearn hay toán tử mạng. Tổng GPU không tăng; mạng continuation chỉ downloader checkpoint public đã pin và GitHub delivery được phép.

## Đính chính registry lúc delivery

Receipt registry-clean bên trên chỉ là lịch sử trước khi claims ledger được nối phụ lục. Kiểm mới `handoff/DELIVERY_RECHECK_20261107T153258Z.json` báo FAIL dòng 257. Nguyên nhân append tài liệu được Git xác minh trong `handoff/REGISTRY_H9_20261107T153359Z.json`; nhánh dừng, không retry hoặc sửa hash cũ. S8 FAIL; acceptance hiện tại **37 PASS / 5 FAIL / 5 NA**. Số predictor, waveform, PQ, CLAP và identity giữ nguyên.
