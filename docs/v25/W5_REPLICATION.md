# W5 — replication TRAIN, chưa chạy detector

Đã kiểm ngày 16/11/2026: phân loại domain Phase R đã collect/hash/register 70/100 nguồn từ lquangnhtt (30), mnhcutephoomaique (10), tietietie (10), vientaifjs (10) và recovery cementtttt (10). Từng job đạt bốn fixtures, đúng source identities, C waveform SHA, T6 checkpoint và settings. Metadata ghép đã kiểm: `outputs/v25/provenance/w5_domains.json`, trạng thái PARTIAL_DOMAIN_METADATA; còn thiếu đúng30 aajayagh. Đây là chuẩn bị domain; chưa có prevalence hoặc attribution bằng ears.

Job 10 nguồn trên sirvesta128 ERROR trước phép đo đầu tiên: `pypi.org` DNS failure khi cài Demucs. Log được giữ, phân loại platform failure. Không retry mù trên owner này; hướng phục hồi là chuyển đúng C bằng transport private đã kiểm sang owner khác rồi chạy nguyên T6 recipe. Job 30 nguồn trên aajayagh còn chờ GPU slot. Không hủy Phase A đang chạy.

Ba package domain fgd-dev đã hoàn chỉnh cho 54 nguồn ngoài reserve: mnhcutephoomaique 28, tietietie 11, vientaifjs 15. Đã COMPLETE/collect/hash/register cả ba job, đủ 54 source identities và bốn fixtures mỗi job; quota/capacity và kết quả nằm trong manifests. Cùng T6 settings/checkpoint và bốn fixtures; cap 1.800 s/job, mentor budget riêng, đọc quota/capacity trước launch. Source IDs khớp `outputs/v25/cohorts/w5_inventory.json`, không giao 80 calibration hoặc 10 reserve.

Bindings hiện hành: `w5_asset_bindings_v2.json`; live listing `w5_remote_listing_v2.json` PASS với 4.466 unique paths thuộc 35 private kernel refs. Metadata đủ C/X/V/Cv/S cho Phase R 100 nguồn/700 variants và fgd-dev 54 nguồn/378 variants, tổng 5.390 arm bindings. Hai cohort không giao nhau. V1 dùng nhầm `C.wav`/`X.wav` cho fgd; exact worker ghi `C-pcm16.wav`/`X-pcm16.wav`. V1 và listing failure được giữ làm evidence; chỉ V2 dùng cho launch.

Live listing chứng minh path tồn tại/private; không thay runtime waveform SHA verification. Các domain jobs hoàn tất đã kiểm C SHA; X/V/Cv/S vẫn phải kiểm trước scoring. C/X có 1.323.000 frames, legacy PCM16 V/S/Cv có 1.320.960 valid frames; measurement dùng common support, không padding outcome. Không nguồn W5 nào trùng T6 train198, nên không suy domain labels từ tập đó.

fgd-dev gốc có 64 nguồn/448 variants nhưng chứa 10 reserve v25i còn đóng. Chỉ chạy subset 54/378 đã khóa, không đọc reserve hoặc thay nguồn và không báo subset này là full64. Phần thiếu coverage được nêu trong R1 nếu chưa được phép mở ở gate sau.

W5 ears chỉ bắt đầu sau adopted independent pair trên từng domain. Thresholds, severity, controls và measurement helper SHA giữ nguyên M1/W2; ambiguous/missing phải báo rõ. Mỗi source giữ đủ variants khi source-bootstrap, không coi các variants là nguồn độc lập. Không fit trên panel192 TEST. Mọi nguồn W5 được loại khỏi fresh Phase P.

Transport phục hồi `transport-mentor-w5-clean-cementtttt-r1`: đúng 10 C/52.920.440 bytes, dùng nguyên transfer worker; COMPLETE và dataset PRIVATE_VERIFIED. Job `w5-domains-phase-r-cementtttt-r1` đã COMPLETE, collect/hash/register đủ10 nguồn, giữ toàn bộ T6 code/settings/model SHA. Original sirvesta128 ERROR được giữ, không tính hai lần identities. GPU dispatcher ưu tiên aajayagh30 khi có slot; không hủy job đang chạy.
