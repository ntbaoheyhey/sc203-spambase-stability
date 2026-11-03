# T002 — Song ID pilot: hành động con người

**2026-11-02: 20/20 clip UNVERIFIED; CHƯA DONE.** Từng dòng và URL sơ cấp:
[SONG_IDS.md](SONG_IDS.md). Nguồn và revision hiện hành đã được kiểm tra lại:
[audit T002](../results/v3/t002-song-ids-20261102T1104Z/summary.json).
Các nhóm dưới đây chỉ gom yêu cầu metadata; không phải nhóm bài đã xác minh.
Không có lượt liên hệ tác giả, tải audio/archive hoặc test xác nhận trong T002.

| Nhóm UNVERIFIED | Clip cần mapping (đủ mọi dòng pilot) | Bằng chứng thiếu | Hành động chính xác của con người |
|---|---|---|---|
| MSRB-65 | `65_DT0`, `65_DT4`, `65_DT6` | MSRBench chỉ định nghĩa nhãn clip 65 | Yêu cầu maintainer MSRBench cung cấp bài gốc + crop của 65 và xác nhận DT0/DT4/DT6 liên hệ với cùng đoạn nào, theo schema bên dưới. |
| MSRB-169 | `169_DT0`, `169_DT4`, `169_DT6` | MSRBench chỉ định nghĩa nhãn clip 169 | Yêu cầu maintainer MSRBench cung cấp bài gốc + crop của 169 và liên hệ từng DT0/DT4/DT6, theo schema bên dưới. |
| MSRB-215 | `215_DT0`, `215_DT4`, `215_DT6` | MSRBench chỉ định nghĩa nhãn clip 215 | Yêu cầu maintainer MSRBench cung cấp bài gốc + crop của 215 và liên hệ từng DT0/DT4/DT6, theo schema bên dưới. |
| MSRB-223 | `223_DT0`, `223_DT4`, `223_DT6` | MSRBench chỉ định nghĩa nhãn clip 223 | Yêu cầu maintainer MSRBench cung cấp bài gốc + crop của 223 và liên hệ từng DT0/DT4/DT6, theo schema bên dưới. |
| CH-NB | `nb_Vocals_054`, `nb_Vocals_101`, `nb_Vocals_095`, `nb_Vocals_013` | Challenge chỉ có file_id và thuộc tính kỹ thuật | Yêu cầu organizer challenge/maintainer release cung cấp crosswalk từng file_id sang bài gốc + crop, alias với MSRBench/RawStems nếu có và quan hệ augmentation, theo schema bên dưới. |
| CH-STR | `str_Vocals_012`, `str_Vocals_000`, `str_Vocals_006`, `str_Vocals_005` | Streaming chỉ có file_id và thuộc tính kỹ thuật | Yêu cầu organizer challenge/maintainer release cung cấp bài gốc + crop trước codec cho từng file_id, quan hệ với non-blind và MSRBench/RawStems nếu có, theo schema bên dưới. |

**Schema cần nhận từ nguồn chính thức cho mọi nhóm:** `dataset`,
`dataset_revision`, `clip_id`, `official_song_id`, nguồn/artist/title để
nhận diện bài gốc, `clip_start_seconds`, `clip_end_seconds`, `stem`,
`parent_clip_id` và transformation/codec. Nếu các release dùng namespace
khác nhau, cần bảng alias/canonical identity do nguồn xác nhận; không so số
trực tiếp. Cần đủ thông tin phân biệt các bản ghi/cùng bài để audit leakage.
Lưu URL/revision công khai hoặc tệp/xác nhận do tác giả cung cấp và ngày
nhận; hash tệp dùng cho provenance, không suy ID từ hash audio. Con người
đặt tài liệu được phép lưu vào inbox và ghi quyết định; chưa có inbox thì
cung cấp đường dẫn tài liệu và ghi quyết định trong docs/BLOCKERS.md.
Không cần và không được gửi credentials/token. Agent không tự gửi email.

**Ba lựa chọn cho mọi nhóm chưa giải quyết (không tự đổi dataset):**

1. **Mapping chính thức:** con người thực hiện yêu cầu ở từng hàng trên và
   cung cấp chứng cứ. Sau đó mới kiểm cùng bài qua split/codec/stem/crop và
   loại toàn bộ bài pilot test khỏi test mới. Không coi metadata thiếu là
   bằng chứng không trùng. Mapping này không tự mở cổng xác nhận.
2. **Cohort mới có license:** nếu không lấy được mapping, con người chọn
   release và phạm vi quyền nghiên cứu/attribution; cung cấp roster bài,
   target semantics và các đoạn cắt có nguồn. Chưa xác định được bài pilot
   test thì chưa chứng minh được loại chúng khỏi cohort mới: cần bằng chứng
   độc lập từ nguồn hoặc giữ BLOCKED. Phải audit pretraining overlap và
   đăng ký manifest/estimand mới trước suy luận; không nhận là test cũ.
3. **Nghiên cứu mới dựa trên RawStems:** con người ghi quyết định rõ ràng
   về cohort, license từng nguồn và mức contamination với X-LANCE/MoisesDB.
   X-LANCE đã dùng RawStems; tự chia roster không tạo holdout pretrained độc
   lập. Nếu thiếu training roster, phải công khai giới hạn in-domain và
   preregister nghiên cứu riêng, không tuyên bố đáp ứng cổng độc lập hiện
   hành. Chọn subset và ngân sách tải cụ thể; tải bộ khoảng 187,5 GB hoặc
   archive nhiều GB chỉ được làm sau quyết định con người trong inbox.
   Không tải bộ này để thử đoán thứ tự clip. RawStems không tự giải quyết
   identity của pilot hoặc điều kiện loại bài pilot test.

Các yêu cầu sample size/power, license, contamination, cohort/gate/tool/device
locks trong PREREGISTRATION.md vẫn giữ nguyên. Không sửa nhãn/hash trong
manifest cũ, không mở test, không giảm rubric để gỡ blocker.

---

# Trạng thái sau lần tiếp tục ngày 2026-11-02

Mục xác nhận song ID của cohort hiện tại vẫn FAIL; chi tiết docs/SONG_IDS.md.
Đã tìm official RawStems train/test names và kiểm archive (440 train +49 test
có vocals, không trùng ID); không dùng kết quả đó để gán ID giả cho MSRBench
hay challenge. Danh mục mở rộng: docs/VOCAL_SOURCES.md. Metadata không đủ
là lý do khóa test xác nhận, không chặn ablation validation người dùng đã
cho phép. Lượt đảo thứ tự và chẩn đoán mới báo ở docs/ORDER_VALIDATION.md,
docs/FAILURE_215_DT0.md, docs/KEYBOARDS_CONTROL.md sau khi chạy đủ.

---

# Giới hạn đã kiểm tra và điều kiện để tiếp tục xác nhận

Trạng thái nghiên cứu mở rộng: **CHƯA DONE**. Dừng mở test xác nhận theo cổng dữ liệu đã đăng ký; không hạ rubric.

Metadata thực tải ngày 2026-11-02 tại revision đã pin có 1496 hàng, các trường: file_id, mixture_file_name, target_file_name, has_target, subset, instrument, augmentation_type, augmentation_code. Không trường song_id và không bảng mapping bài trong danh sách file release. Riêng vocals có 125 non-blind và 16 streaming có target. Không thể biến 16 file thành 30 clip độc lập bằng nhân bản hoặc coi mỗi augmentation là bài mới. Nguồn: results/v2/feasibility-20261102/metadata_audit.json.

MSRBench có 250 song clips và tên file dạng số nhưng chưa chứng minh một số là một bài gốc duy nhất hoặc xác minh bài trùng với challenge. Archive RawStems_1.zip có tên bài trong thư mục; đây là một hướng thay thế thật, không phải dữ liệu không tồn tại. Tuy nhiên system_card của X-LANCE ghi huấn luyện từ RawStems và MoisesDB, không có danh sách bài đầy đủ để xác minh holdout. Bản msr_test_set.zip chỉ có cặp mixture_N/target_N và không mapping bài; tên số không giải quyết chống rò rỉ. Chưa tải toàn bộ RawStems khoảng 187,5 GB chỉ để tạo một test không kiểm soát.

Các giới hạn này chứng minh giao thức xác nhận trên release đang dùng chưa đạt điều kiện, KHÔNG chứng minh không có dataset khác khả thi. Một nghiên cứu mới trên RawStems có suy hao tổng hợp có thể làm được sau khi công khai phạm vi in-domain/pretraining contamination, chọn bài và đăng ký manifest mới trước suy luận; không được nhận đó là cùng test challenge.

## Kế hoạch gỡ chặn

1. Có mapping bài gốc cho benchmark/challenge, bao gồm đoạn cắt và biến thể, hoặc chọn nguồn độc lập mới với định danh bài và license rõ ràng.
2. Bảo đảm ≥30 clip và ≥15 bài mỗi split/điều kiện; nguồn streaming hiện tại không đủ. Khóa manifest/hashes và seed trong commit bổ sung trước xác nhận.
3. Chỉ validation chọn gate, chạy power và ba seed cho ngẫu nhiên; khóa config/gate rồi tiêu thụ test đúng một lần, giữ receipt nếu run lỗi.
4. Chạy thêm thứ tự phục hồi đảo, moderator nhạc cụ/SNR/RT60 khi có metadata; không suy từ nhãn codec.
5. Tái tạo bảng từ raw audio/checkpoint trên runtime đã khóa, bổ sung ba demo có target hoặc công khai fail; không điều chỉnh WAV pilot để đạt E1.

Hiện không có CUDA trên máy chạy. MPS có sẵn nhưng runner không hỗ trợ STFT phức trên MPS; đây không phải bằng chứng rằng nhóm không có GPU khác. Notebook GPU chưa được chạy và chưa có quyền truy cập runtime Kaggle trong phiên này. Không huấn luyện mới.


## T010 — Thiếu giới hạn trang có thẩm quyền

`docs/RUBRIC.md` hiện không có số trang tối đa; repo cũng không chứa tệp
megaprompt được mô tả trong yêu cầu T010. Bộ dựng PDF đo số trang thực bằng
Poppler và đối chiếu log LaTeX nhưng không tự đặt giới hạn. J vẫn FAIL;
`page_limit=null` là BLOCKED, không phải PASS. Không sửa hoặc hạ rubric.

Hành động con người cần làm: cung cấp yêu cầu gốc về số trang tối đa, loại
trang/layout bắt buộc và việc có tính References/appendix hay không; ghi
nguồn/decision trong inbox hoặc tài liệu này. Sau đó checker có thể đối
chiếu PDF đã tạo với giới hạn có thẩm quyền. Không cần suy luận, test audio
hoặc đổi số liệu để thực hiện việc này. Phản biện SELF_REVIEW là T011 riêng.

## T015/T016 — Đã commit lệnh v3; GPU study NOT EXECUTED

Runbook thật: [V3_GPU_RUNBOOK.md](V3_GPU_RUNBOOK.md); contract đầu vào:
[V3_LOCK_SCHEMA.md](V3_LOCK_SCHEMA.md). Lệnh study duy nhất sau prerequisites:
`python scripts/v3/study.py confirm --out results/v3/confirm-001`.
Hiện lệnh dừng exit2 trước model/audio vì cohort, gate, N_power, tool và
device vẫn null. Chỉ kiểm CPU fixtures/metadata trong T015; **chưa chạy GPU,
training, real-song development/power/gate, inference hoặc test xác nhận**.
Không đổi PREREGISTRATION, rubric, dữ liệu cũ hoặc mở khóa bằng placeholder.

Hành động con người còn thiếu, theo đúng thứ tự:

1. Cung cấp mapping chính thức cho đủ tám pilot test clip và canonical alias
   của candidate; cung cấp training-song roster đầy đủ của **cả hai** checkpoint
   tại revisions đã pin. Đối chiếu test không trùng pilot/pretraining. Unknown
   không phải no-overlap; yêu cầu T002 phía trên vẫn còn nguyên.
2. Quyết định quyền nghiên cứu, attribution và target semantics cho MUSDB18-HQ
   processed references; lưu nguồn/quyết định tại DATA.md và evidence được phép
   commit. Phê duyệt ngân sách tải và dung lượng **trước** multi-GB download;
   không có tải audio/checkpoint trong T015. RawStems ~187,5GB vẫn chưa được
   phép tải và không tự thay thế cohort. Chuẩn bị roster, file hashes và
   intervals theo contract, giữ audio ngoài Git, không chọn bằng điểm test.
3. Cung cấp Linux/NVIDIA runtime do con người quản lý (không tài khoản người
   khác/paid service trong task này). Cài dependencies, vendor source và đúng
   năm checkpoints theo runbook; kiểm license/checksum nguồn từng checkpoint.
   Đo metadata driver/GPU/Python/packages, export full dependency freeze, review
   và commit device lock trước development. CUDA compatibility/memory/runtime
   chưa đo; không gọi notebook hay fixtures là xác nhận GPU.
4. Chạy CPU fixture suite trên code đã commit, giữ log/coverage/hashes để khóa
   metric/tool; ghi BSS_eval SDR và ViSQOL audio **not run** khi chưa validate.
   Review và commit cohort/tool/device refs sau protocol. Không đổi estimand,
   graph, feature/grid, seed, threshold hoặc checkpoint để qua cổng.
5. Chỉ sau các bước trên, chạy `develop` train/validation bằng entry point mới;
   commit output rồi chạy `lock` để đo power đủ16 endpoints/ba seeds và chọn
   gate theo held-out songs. Review generated JSON/CSV và commit gate/N_power
   trước test. Nếu N_power>50, candidate official test50 không đủ: giữ BLOCKED,
   không chuyển train sang test, cap N_power hoặc tự tạo cohort lớn hơn.
6. Trước lệnh confirm, gắn cùng một kho `results/v3` bền vững cho mọi runtime,
   sao lưu và kiểm quyền exclusive mkdir/fsync. Không dùng registry trống trên
   máy khác. Sau claim, giữ receipt ngay cả lỗi/crash; đổi --out không retry.
   Con người ghi deviation và những gì đã thấy nếu đề xuất thay đổi sau test;
   không xóa receipt hoặc tự mở lượt mới. Sau run, xem missingness/n gate trước
   mọi claim. Việc chuẩn bị không giải quyết listening/demo/page-limit blockers.

Các bước này là prerequisites thật, không được điền giả trong phiên chuẩn bị.
Nghiên cứu vẫn **CHƯA DONE**; chỉ software có thể PASS khi full rubric còn chặn.

T016 đã commit executor/runbook tại `e69e5530c4e8bb92a1afc0559f960a393dd86cf3` trên child
`orchestrator-sc203`. [Kiểm checkout sạch](../results/v3/t016-committed-20261102T1544Z/acceptance_check.json)
và [CI đúng source commit](../results/v3/t016-delivery-20261102T1549Z/ci_source_commit.json) PASS
chỉ cho phần mềm. Lệnh `confirm` thực tế dừng exit 2 trước audio/model,
không tạo test receipt; năm lock/value vẫn null. Sáu hành động con người
ở trên còn thiếu nguyên vẹn. Không chạy study để hoàn tất task giao phần mềm.
