# K0 — truy nguyên các bộ output

> **Kết luận cuối — K0 DONE, 15/11/2026.**
> 20/20 item khớp EXACT ở 40/40 vùng; correlation thấp nhất 0,9999999781; OFFICIAL chỉ khớp 20/40 vùng đầu.
> Bộ 5.600 run7000 đã nhận diện là S_on; redundant chunk không ảnh hưởng bộ này; không cần Reproduction v2.
> Audit 52 scorer: Mel-SSIM 0,6086 và KL×1000 0,8943 (5.586 item), PQ 7,7079 (5.600 item).
> Scorer→report và khoảng 100 clip từng nghe vẫn UNRESOLVED; tìm kiếm đã đóng. Các đoạn chờ phía dưới chỉ là lịch sử.

Trạng thái 15/11/2026: **DONE theo quy tắc đóng v25d; scorer→Table 1 và bộ khoảng 100 clip từng nghe vẫn UNRESOLVED**. Learn note: `learn/K0.md`. Không dùng kết quả test để chọn phương pháp.

## Lịch sử điều tra trước kết luận cuối

Các trạng thái chưa DONE/chờ regeneration dưới đây mô tả thời điểm ghi, không phải trạng thái hiện tại. Kết luận đầu và bảng regeneration cuối là trạng thái hiện hành.

## 1. Những đường chạy đã xác định

| Bộ có bằng chứng | Code/settings thực tế | Phạm vi | Điều chưa chứng minh |
|---|---|---|---|
| `aajayagh/sonicmaster-7000-auto-s15` | `auto_s15.py:85–91`: một `inference_flow`, Euler 10, seed 0, CFG 1, FP32, latent mode, prompt của case, clamp PCM16; expected output 1.320.960 frames | shard 15 của bộ run7000 có plan hash trong `production_lock` | Không suy đây chính là 5.600 file Thảo Anh dùng chỉ vì tên 7000. Cần liên kết scorer/report. |
| `lquangnhtt/sonicboost-v2` | source `sonicboost-v2.py:13–24`, `run_config.json`: persistent, hai GPU, skip=False, VAE FP16 + AMP/T5 FP32, trim=True; Euler 10/CFG1/seed0 | 64/64 manifest là train; 64/64 log có 2 chunks; 64 file saved | Đây là benchmark 64, không phải run7000. |
| `lquangnhtt/sonic-boost-speed` | source + logs: 1 chunk; manifest mixed splits, SAVE_EVERY=25 | 3.264 items gồm 3.068 train, 63 val, 133 test | Không được gọi đây là 7.000 test. Chỉ một phần audio được save. |
| `tietietie/evaluation-boost` | `sonic_safe_eval/evaluation_config.json`: 64 rows, SR22050/FFT2048/H512/M128; FAD_results=0 | scorer đọc `tietietie/boost-v4`; cảnh báo FAD_VGGish khác CLAP | Không phải pinned evaluator/Table 1, không so số trực tiếp. |
| `tietietie/boost-v4` | current source giống custom two-chunk half/AMP/trim | output listing hiện 0 | Không suy chưa từng chạy; cần phiên bản được scorer tham chiếu. |

Nguồn lưu: `outputs/v24/run7000_discovery/auto_s15.{py,json}`; `outputs/v25/provenance/k0/<account>/*`; bản đếm và hash: `source_summary.json`. Các source đã loại notebook output và che credential trước lưu. Không download waveform về Mac.

## 2. Fingerprint waveform

Đã scan header/SHA256 đủ **5.600/5.600 file** thuộc bộ vừa tìm thấy (800 nguồn, PCM16): **5.600 file đều 1.320.960 frames**, stereo 44,1 kHz; hash và config/receipts đều khớp. Bốn production jobs r2 + benchmark r1 COMPLETE; bảng hợp `outputs/v25/provenance/k0/headers_5600.csv`, hash và số đếm trong `headers_summary.json`. Chưa regenerate 20 cặp K0; chưa chứng minh bộ này là đầu vào Table 1 hay bộ của Thảo Anh. 1.323.000 frames không phân biệt padded single với trimmed two-chunk; phải so correlation riêng 0–20/20–30 s theo learn note.

## 3. Khoảng 100 clip từng nghe

UNRESOLVED: chưa có danh sách item/version/hash hoặc log phát nghe nối tới một bộ output. Không quy lời người nghe cho S_off/S_on chỉ từ sự tồn tại của notebook. Thông tin người dùng báo vẫn là provenance cần xác nhận, không bị thay bằng suy đoán mới.

## 4. Table 1 và Reproduction v2

Chưa xác định code/output đầu vào Table 1. Các giá trị v1 trong REQUEST là kết quả kế thừa, không tính lại. Điều kiện regenerate 5.600 chưa kích hoạt: cần xác nhận S_off và đo 200 cặp bằng pinned evaluator trước. Chưa tuyên bố pipeline nào gần số paper hơn.

Bước tiếp: lấy metadata/version của các run7000 còn lại và scorer/report inputs; scan headers trên Kaggle; khóa 20 random items trước so. Trong lúc chờ T0 scoring, tiếp tục T6 đã chuẩn bị để mở đường cohort train và taxonomy. K0 chưa DONE.

## Kiểm bổ sung 15/11

Đã đọc code của 16 production shards trên 4 owners, tổng 5.586 item (3 owner×1.400 + tietietie 1.386). Tất cả source hiện tại đều một inference_flow FP32, expected frames 1.320.960. Bốn CPU header/hash scan riêng tư đã gửi; chưa dùng số expected làm kết quả header. Còn 14 benchmark items để đối chiếu 5.600. Source rút gọn chỉ bỏ literal cases trùng, giữ hash source đầy đủ + config trong provenance/k0/production. Chưa nối scorer/report Table 1. Drive search SonicMaster/SC203 chỉ tìm audit cleanup/course, không phải báo cáo; listing ngoài phạm vi bị bỏ, không mở.

### Kiểm header: lỗi triển khai đã xác định

Bốn job `k0-headers-*-r1` ERROR trước đọc audio vì module giải nén ở working directory chưa nằm trong `sys.path` của script `/kaggle/src`. Log riêng từng job được giữ; chưa có số đo frame mới. Sửa bootstrap thêm working directory vào import path, chuẩn bị r2 dùng lại sources/hash đã kiểm; không chạy lại inference.

### 14 item benchmark được tìm thấy

`tietietie/sonicmaster-7000-runtime-benchmark`: 14 baseline receipts, hai source `1075608` và `1419792` ×7 variants; không trùng production, union đúng 5.600 item. Source lines 115–146 dùng một inference_flow FP32/Euler10/CFG1/seed0/VAE mode, clamp PCM16, TF32 bật; có thêm cache/inference_mode contrasts nhưng baseline_audio là đường baseline. Metadata/hash và coverage.json đã lưu. Chưa coi 14 headers là đã kiểm, chưa nối Table 1; CPU scan đang được đóng gói. Sanitizer source đã sửa để giữ tên public function hf_hub_download, vẫn che token literals.

### Checkpoint header đã thu

5 job scan đã COMPLETE và thu đủ metadata; không còn chờ scan. Production: 1.400 + 1.400 + 1.400 + 1.386; benchmark: 14. Đây là bằng chứng container/hash thực, bổ sung source single-pass, chưa là bằng chứng waveform regeneration hoặc report linkage. Không kích hoạt Reproduction v2 khi điều kiện S_off chưa được xác minh. Tìm đúng tên REVIEW_bao_cao_reproduce_7000/Week02 trong SC203 không thấy file. Drive query SC203 Week 02 tìm thấy Bao_cao_SC203_MSR.docx (cập nhật 01/11), đã đọc: đây là pilot SC203/MSR với X-LANCE/U-Former và 8 test clips, không có SonicMaster/Table 1; loại khỏi chuỗi provenance K0.

### Khóa mẫu regeneration20

Đã khóa20 items/20 sources bằng SHA256 rank seed20261115 từ bảng5600 header đã kiểm: aajayagh4, lquangnhtt4, mnhcutephoomaique5, tietietie7. `outputs/v25/cohorts/k0_regeneration20.json` giữ output hash/path và source/config của13 kernels. H-K0r được ghi trước inference; chưa regenerate, chưa có correlation và chưa liên kết Table1. Pool không được chọn lại theo metric.

### Metadata đầu vào của20 mục đã khóa

Đã đọc lại13kernel bằng đúng owner: source SHA256 khớp cohort, private=true. `outputs/v25/provenance/k0/regeneration_inputs.json` nối20cases/prompt với selected input assets (PCM16 hashes), stage/cases hashes và dataset sources gốc. Metadata production đã đối chiếu revision/shard/case-hash; waveform còn remote, chưa đọc hoặc tái sinh trên Mac. Job regeneration phải kiểm stage_manifest/input/output hashes thực trên Kaggle trước infer. Đây là bước hoàn tất discovery, chưa là correlation hoặc bằng chứng Table1.

### v25c — liên kết scorer đã tìm

Đã đọc52 scoring kernels trên8account (12/12/13/15 trên4owner production,4owner còn lại không có scorer7000 trong inventory). 5.586/5.586 production waveform hashes khớp per-item scorer records; `scorer_hash_link.json` giữ hash từng bảng. Đây là liên kết input→scorer có bằng chứng, chưa phải liên kết scorer→Table1. Còn14benchmark để nối riêng. CPU staging đã kiểm16/20input+originaloutput cho3owner;4còn lại đang chạy. Không tính metric mới trên Mac.

## Liên kết scorer đã đủ5.600 và staging20/20

5.586 production hashes nối per-item scorer;14 benchmark nối baseline receipt SHA81e25e50 và scorer source. `scorer_hash_link.json` ghi covered5600/expected5600, remaining=[]; sanitized stored SHA tách khỏi original SHA. Chưa nối được scorer→bản báo cáo Week02/Table1 cụ thể. Bốn CPU staging COMPLETE,20original/X hash-verified; GPU regeneration chưa có kết quả.

Bổ sung tìm report15/11: Drive query `"SonicMaster"` chỉ trả report.md (08/11), đã đọc và xác định báo cáo cleanup SC203, không phải Week02/Table1. Không theo các tên ngoài dự án trong báo cáo này. Các truy vấn Week02/SC2037000 trước đó rỗng; kết thúc tìm kiếm có giới hạn ở đây, giữ linkage báo cáo UNRESOLVED.

## Đối chiếu số Table1 bằng52scorers (v25d)

CPU k0-table-link-r1 đã hoàn tất,0.035374s,0GPU, không gọi metric mới. S: Mel-SSIM0.608606915 trên5586items (làm tròn.609), KL×1000=0.894339459/5586, PQ7.707865925/5600. Clip attribute0.187645008/928; đây không phải mặc nhiên clip-only mean của báo cáo. PQ có1duplicate lệch9.536743e−7 ở1336712_deg7 giữa shard03 và pilot; đã giữ cả hai provenance, pooled không được coi là exact report aggregate. Không có FAD aggregate/full embeddings trong52bảng nhỏ, không lấy mean FAD theo shard.

Scorer→Table1: **UNRESOLVED**, đóng nhánh tìm kiếm theo timebox đã dùng qua các phiên. Đã thử Drive Week02/SonicMaster/SC2037000, tên report ở SC203, đọc52source và bảng nhỏ, so số Table1; chưa có report ID/version/hash nối aggregate. Các số7000 có thể bao gồm1400đầu và14benchmark; trùng SSIM làm tròn không đủ chứng minh. Bằng chứng: outputs/v25/jobs/k0-table-link-r1/collected/table-link/result.json. Regeneration K0 vẫn9/20, còn11QUEUED; chưa chốt kết luận20/20.

## Kết luận sau regeneration20 — 15/11/2026

Đã thu và kiểm SHA256 kết quả của cả bốn owner; mẫu khóa trước test giữ nguyên. Các summary được tính trên Kaggle; Mac chỉ đọc bảng và kiểm hash. Mục này supersede trạng thái chờ ở các đoạn lịch sử phía trên.

| Owner | Items | EXACT regions > .999 | EXACT min correlation | OFFICIAL regions > .999 | OFFICIAL min correlation |
|---|---:|---:|---:|---:|---:|
| aajayagh | 4 | 8/8 | 0.9999999982071616 | 4/8 | 0.432895541828232 |
| lquangnhtt | 4 | 8/8 | 0.9999999781076836 | 4/8 | 0.4308915004809715 |
| mnhcutephoomaique | 5 | 10/10 | 0.9999999959790162 | 5/10 | 0.5744836512931414 |
| tietietie | 7 | 14/14 | 0.9999999963680712 | 7/14 | 0.4445291138871907 |

Mỗi item có hai vùng 0–20 s và 20–30 s. EXACT khớp cả hai ở 20/20 items; OFFICIAL chỉ khớp vùng đầu. Kết hợp source single-pass, 5.600 header/hash và liên kết scorer, H-K0r PASS cho bộ 5.600 đã truy nguyên.

Kết luận theo quy tắc v25d: “the 5,600 run7000 outputs are single-pass S_on; Table 1 is not affected by the redundant chunk; Reproduction v2 not needed”. Phạm vi chứng minh của câu về Table 1 là bộ 5.600 đầu vào scorer đã nhận diện, cùng run1400 S_on kế thừa. Bản báo cáo Table 1 cụ thể vẫn chưa có ID/version/hash nối tới aggregate; không coi liên kết này đã xác minh. Không kích hoạt tái sinh 5.600 hay scoring200 vì điều kiện bộ gốc S_off không xảy ra. Không suy pipeline của khoảng 100 clip từng nghe từ kết quả này.

Bằng chứng: outputs/v25/jobs/k0-regenerate-<owner>-r1/collected/k0-regeneration/ và manifest tương ứng; correlations.csv giữ từng vùng. Registry đã nhập thêm22 rows của hai job cuối, tổng1867. Không chạy lại mục DONE; không gửi bug upstream.
