# C1 tiếp nhận FAD đã lưu, CLI PR5 và SEP feasibility

C4-012 tại commit `b6799dd33cad11727fbeda6654a580422fbed05c`. [Receipt C1](../../outputs/v32/provenance/c4_fad_cli_sep_intake.json) kiểm 47 input pins, 29 source entries và 10 output hashes của ba job; mọi exact ref COMPLETE/private version 1 và source SHA khớp submission. [Script chỉ đọc metadata/AST](../../scripts/v32/review_c4_fad_cli_sep.py); không chạy model, metric hoặc bootstrap trên Mac.

## FAD theo implementation đã khóa

Job `c4-fad-parity-r1` dùng saved vectors của H1 TRAIN64, mỗi vector 512 chiều. Result Kaggle ghi 12/12 point/contrast comparisons có sai khác 0 và 7/7 controls PASS, với absolute tolerance `1e-7`, relative tolerance `1e-6` đã định trước. Point computation giữ thread policy mặc định của C1, nằm ngoài bootstrap thread limit; không có audio reads, model calls hoặc bootstrap draws.

C1 kiểm 16 score-part result hashes và 320 embedding file pins, source order và evaluator binding. C1 cũng kiểm hash payload cùng 19 file trong bundle C1 của C4, rồi so AST hai hàm `psd_sqrt` và `frechet_distance` trong `paired_metrics.py` với package H1 gốc. `distribution_fad.py` trích hai hàm từ nguồn đã materialize; nó không tự định nghĩa bản sao. Lỗi `KeyError: psd_sqrt` của lần review C1 trước được sửa ở logic tìm source; package, số liệu và tolerance không thay đổi.

Đây là parity với implementation C1 đã khóa, không là estimator độc lập, kiểm CLAP generation hoặc kiểm CI. [Ba independent FAD point discrepancies của C3](C3_FAD_INTAKE.md) và bốn CI MATCH_WITHIN_MC vẫn giữ nguyên; 12 exact matches không thay thế chúng. [Audit C4 tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b6799dd33cad11727fbeda6654a580422fbed05c/docs/lanes/c4/FAD_PARITY_AUDIT.md).

## CLI PR5 và SEP adaptation

SM5 dùng upstream PR5 `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`, nguyên source CLI, trên hai fixed TRAIN sources `1430325` và `1622914`. Hai CLI exit 0; observation ghi output PCM_16 đủ 1323000 frames bằng input. Không metric, training hoặc quality selection. Author environment, published-score reproduction và adapter waveform parity chưa được xác nhận. [SM0 đã tiếp nhận](C4_FOLLOWUP_INTAKE.md) có output dài 2200920 frames; không bỏ khác biệt đó khi mô tả SM5.

SEP-BSR smoke r3 cũng dùng hai nguồn cố định này, native HTDemucs vocal và support 1320960. Result ghi đủ năm output types, mỗi output 44100 Hz/stereo và support đã khóa; metric calls/training steps bằng 0. Đây là feasibility của adaptation; chưa tái lập benchmark tác giả hoặc kết quả chất lượng. Hai failed refs r1/r2 giữ nguyên. C1 kiểm source/observation/result bytes; frames/subtype/waveform hashes là metadata từ Kaggle, không phải C1 tải và đọc audio.

Scope hiện hành còn thiếu independent PQ/ViSQOL/aligned/FAD/vocal và full harness admission. C4-013 đề nghị partial merge riêng tại pin `6718d1a841e8dad0c56e01a17b874d936b12773d`, không trước 05:14:01 UTC ngày 20/11; receipt prefix đã sửa nằm ở `296af7d1931aae9bad02a0398fbd19f85cfa230d`. Đề nghị đó không gồm newer public-BSR/SI-SNR package, không là FREEZE hay quyền chạy C2 dev/confirm. N/no V/T, test60 đã chốt và F8 trống giữ nguyên.
