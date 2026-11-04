# SC203 · SonicMaster trên Kaggle T4 ×2

Bộ chuẩn bị cho **Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster**. Đề tài và việc dùng dataset chính thức đã được nhóm xác nhận. Phần cần làm tiếp là chạy trên Kaggle và phân tích kết quả thực tế.

**Chưa có kết quả SonicMaster trên GPU.** Kiểm tra CPU/synthetic, import vendor và một cặp audio train đã được thực hiện; chúng không chứng minh chất lượng mô hình hoặc fit T4. Xem `VALIDATION.md` và `validation_receipt.json`. Đọc nhanh: `START_HERE.md`; bản nháp phương pháp: `METHODS_DRAFT.md`.

## Bắt đầu

1. Mở [Stable Audio Open 1.0](https://huggingface.co/stabilityai/stable-audio-open-1.0) bằng tài khoản Hugging Face của nhóm, tự đọc/chấp nhận điều khoản và bảo đảm tài khoản được cấp quyền. Tạo token chỉ đọc có quyền repo này.
2. Tạo **Kaggle Dataset riêng tư**, upload `SC203_SonicMaster_Kaggle.zip`. ZIP là code/config/metadata; không chứa token, trọng số hoặc audio dataset.
3. Import `01_Baseline_T4x2.ipynb` vào Kaggle. Add Input là dataset code vừa tạo. Settings: **GPU T4 ×2**, **Internet ON**. Add-ons → Secrets: tên `HF_TOKEN`, giá trị token vừa tạo, bật quyền truy cập cho notebook. Không ghi token vào cell hay gửi qua chat.
4. Chạy từng phần trong notebook 01. Xem `calibration.json` trước khi chạy baseline dài. Hai GPU có **16 GB riêng**, không phải một GPU 32 GB.
5. Chạy cell **Export** khi xong hoặc khi một lệnh lỗi. Download `SC203_development.zip` hoặc **Save Version** và giữ output. `/kaggle/temp` sẽ mất khi hết phiên: không chỉ lưu notebook rồi tắt máy.
6. Tạo một Kaggle Input riêng tư từ ZIP phát triển mới nhất. Notebook 02/04/03 cần **cả ZIP code và đúng một ZIP phát triển**. Không gắn đồng thời nhiều phiên cũ cùng tên.

Không cần GitHub token. Notebook tự cài thư viện vào venv riêng: tái dùng CUDA pair khi Python 3.10–3.12, hoặc cài Python 3.11.14 và PyTorch 2.8.0/cu126 khi image mới dùng Python 3.13+. Có thể gắn input model riêng tư đã kiểm hash thay cho HF Secret. Luồng tự động không cần đăng nhập web được mô tả trong `API_RUN.md`.

## Chạy theo thứ tự nào?

| Notebook | Công việc | Sản phẩm chính |
|---|---|---|
| 01 Baseline T4x2 | Tải train/validation, lấy model, đo 2 mẫu validation, cache trên 2 GPU | audio/cache, VRAM/RTF, environment |
| 02 Refiner Validation | Train head và bỏ identity loss trên 2 GPU; chấm validation | checkpoint, loss log, scalar blend |
| 04 Search Confirmation | 32 trial tìm tham số, fANOVA/PED; winner và 2 ablation ×3 seed | selection, importance, 9 checkpoints |
| 03 Locked Test | Khóa checkpoint/metric/precision; mới tải và chấm test | test receipt, scores, CI, Wilcoxon/Holm |

**Luồng nghiên cứu: 01 → 02 → 04 → 03.** Luồng thăm dò ngắn: 01 → 02, chưa mở test. Notebook 03 mặc định `FINAL_SCOPE='campaign'`; chỉ đổi thành `starter` nếu nhóm chủ động chốt một nghiên cứu giới hạn ở một seed. Chạy Export sau mỗi phiên rồi dùng ZIP mới nhất cho phiên tiếp theo.

Mỗi cell có thể chạy lại với cùng code/config. Cache có hash sẽ được dùng lại; training cần `--resume` và notebook tự thêm cờ khi có lock. Final lock tạo lại chỉ được phép nếu nội dung không đổi; test chỉ resume với cùng lock. Không đổi config để vượt qua lỗi constraint hoặc chọn seed dựa trên test.

## Chọn quy mô trước lần tải đầu tiên

Trong cell setup notebook 01, biến `PROFILE`:

| Profile | Train | Validation | Test | Mục đích |
|---|---:|---:|---:|---|
| `starter` (mặc định) | 64 | 16 | 32 | Kiểm tra khả năng chạy và đo chi phí |
| `research` | 128 | 128 | 128 | Campaign tập con cân đối hơn, vẫn không phải toàn benchmark |

**Khuyến nghị nghiên cứu chính: `research`, sau khi calibration cho thấy đủ tài nguyên.** Audit metadata xác nhận validation starter thiếu airy/boom/bright/mic/vocal có trong test; research có đủ 12 attribute ở validation (mỗi loại ≥3 nguồn). Đây chưa phải bảo đảm power. Xem `data_audit/DATA_AUDIT.md`.

Cả hai chọn một mẫu/bài, cân bằng EQ và Dynamics; không lấy hidden clipping, compound degradation hoặc đoạn không đủ 30 giây. Selection dùng hash mã bài/variant, seed 203, không dùng điểm mô hình. Giữ đúng `meta.split` của tác giả: 23.500 bài train / 500 val / 1.000 test. Không lấy validation từ train.

Muốn chuyển từ starter sang research: **chưa được mở test**, dùng run mới với profile research và chạy lại notebook 01. Bộ mẫu hai profile có giao nhau; không coi test của profile mới là test chưa thấy nếu đã xem kết quả profile cũ. Checkpoint head ràng buộc manifest nên không được chuyển sang manifest khác. Không thay đổi profile của thư mục đã có dữ liệu.

Cache gồm ba waveform float32 (baseline, VAE roundtrip, clean/no-op) và hai embedding cho mỗi bài. Starter toàn bộ khoảng 3,6 GB cache cộng audio/export; research khoảng 12,2 GB cache cộng audio/export. Đây là tính từ shape, **không phải đo disk toàn bộ corpus**. Preflight kiểm tra ước lượng dung lượng trống gồm cả bản ZIP; export giới hạn bảo thủ 19 GB. Trọng số/HF cache/venv nằm ở temp, không xuất lại. Dung lượng và quota thực tế của tài khoản Kaggle có thể khác; đọc preflight trước khi tải dài.

## Những gì đã triển khai

- Frozen SonicMaster, VAE và Flan-T5 đều pin revision; checkpoint chính kiểm SHA256. Inference: stereo 44,1 kHz, 30 giây, Euler 10 bước, guidance 1, seed 0. Không dùng trạng thái carry/full-song của snippet khác.
- Transformer autocast FP16 trên T4; T5 và VAE FP32 để tránh overflow. Đây là adaptation về precision, chưa gọi là tái lập số paper chính xác. Nếu phải đổi precision, mở run development mới và calibration lại **trước test**.
- VAE 645 latent giải mã ra 1.320.960 samples (≈29,954 giây). Train/score input, target, baseline và mọi control trên cùng prefix này; bỏ chung 2.040 samples cuối, không pad hoặc căn chỉnh theo target. Input tải về vẫn nguyên 30 giây.
- Head mặc định 79.110 tham số, zero-init tại output baseline; STFT stereo, coherence, frozen prompt FiLM, gate làm mượt và giới hạn correction RMS. Backbone không train lại.
- Loss MRSTFT + surrogate attribute + clean/no-op identity. `no_preservation` là tên file lịch sử: **chỉ bỏ identity loss**, không bỏ toàn bộ preservation. `no_prompt` bỏ FiLM.
- Input, frozen, VAE roundtrip, 5 scalar blend và head/ablations được chấm song song trên validation. Mel-SSIM dùng recipe chính thức; attribute báo riêng, không gộp các đơn vị không tương thích.
- Giữ ≥95% lợi ích restoration **từng attribute** so với input. Baseline không cải thiện một attribute thì ratio là undefined và gate không đạt. Không có scalar control hợp lệ ⇒ không mở test; cần xem lại thiết kế trên development và ghi amendment.
- Source bootstrap 10.000 lần, Wilcoxon hai phía + Holm cho ba so sánh. Multi-seed lấy trung bình metric theo seed trên mỗi bài rồi bootstrap theo bài; không nhân cỡ mẫu lên ba lần và không coi đó là audio ensemble.
- Báo cáo `report/REPORT.md`, bảng CSV, biểu đồ phương pháp, diagnostics EQ/Dynamics/no-op, danh sách 10 delta thấp nhất và quyết định H1–H3 sinh từ dữ liệu chạy. Không tạo điểm giả, không điền số paper vào kết quả nhóm.

## Campaign và ngân sách

32 trial cố định: Sobol cho 4 biến log, categorical cân bằng độc lập; không pruning và không thay trial lỗi bằng draw khác. Mỗi trial 1.000 update, batch 2, crop 2 hoặc 4 giây. Ứng viên chọn bằng SSIM validation trong nhóm đạt constraint; trong khoảng 0,005 so với điểm tốt nhất ưu tiên ít tham số, rồi head RTF thấp hơn, rồi trial ID; tối thiểu 26 trial hoàn thành. Trial lỗi giữ traceback; chỉ resume cùng cấu hình. Seed 203 trong search.

Confirmation: seed 203/1203/2203, mỗi seed chạy winner, bỏ identity loss, bỏ prompt. Nếu winner vốn tắt prompt thì no_prompt trùng cấu hình; phải báo là đối chứng suy biến, không diễn giải thành tác dụng của prompt.

fANOVA và PED-ANOVA ở public Optuna API là **main effects**. Có 200 bootstrap CI, OOF R² và category counts. Khi R²<0,3, <26 trial, <5 quan sát/category hoặc bootstrap lỗi quá nhiều, báo `inconclusive`. Có thêm 45 cặp tương tác bằng double-centered partial dependence surrogate (xấp xỉ riêng, không phải exact tree fANOVA), 200 bootstrap CI/top-3 frequency; chi tiết trong `METHODS_DRAFT.md`. Main effects cũng được fit riêng EQ/Dynamics để kiểm độ ổn định. Importance chấm raw validation SSIM, feasibility được báo riêng.

Notebook 04 có envelope 24 GPU-giờ cho search, 18 cho confirmation, **không phải thời gian đã đo hoặc bảo đảm quota đủ**. Runner dừng giữa các job khi lane hết budget; job đang chạy có thể vượt mốc. Hai T4 chạy 1 giờ tương đương khoảng 2 GPU-giờ. Dùng calibration và `train.log` để dự toán; quota Kaggle do tài khoản hiển thị. Budget đã ghi trong plan; đổi budget cần amendment có ghi nhận, không tự sửa trial plan để tiếp tục im lặng.

## Lỗi và tiếp tục

- **401/403 VAE:** kiểm tra quyền repo và Secret; không dùng link lách gate. Các public weights chỉ tải sau khi quyền VAE được kiểm tra.
- **CUDA OOM:** giữ log. Không giảm steps/precision riêng cho vài mẫu. Điều chỉnh development protocol rồi dùng thư mục mới; kiểm tra lại calibration, so sánh công bằng cùng config.
- **Network/HTTP 429:** chạy lại download; file đã đủ hash được bỏ qua, `.part` chưa được tính là hoàn thành. Dữ liệu viewer phải khớp revision/row/source/prompt; nếu HF đổi asset revision, downloader dừng thay vì lấy bản mới.
- **Cache/hash mismatch:** giữ evidence, tìm file bị thay đổi; không bỏ verification. Không đổi code ZIP giữa các phiên cùng campaign.
- **Evaluation gián đoạn:** lưu `progress.json`, `evaluation-lock.json`, các receipt và checkpoint. Chạy lại đúng lệnh; đổi checkpoint/alpha/config sẽ bị từ chối.
- **Kaggle sắp hết thời gian:** đợi job hiện tại/stop có kiểm soát, chạy Export, giữ output. Phải dành thời gian tạo ZIP lớn. SIGKILL trước Export có thể mất phần từ checkpoint export gần nhất; không có cam kết tự cứu temp sau khi phiên bị xóa.
- **Không có candidate/scalar feasible:** dừng trước test, báo kết quả không đạt. Không xóa attribute khó hoặc nới 95% sau khi xem test.

Các lệnh CLI tương ứng có trong notebook. Mọi kết quả mới ở `sc203_run`, tách khỏi registry/results v2–v4 cũ. Nếu cần sửa lỗi code sau khi đã mở test, lưu cả bản lỗi/receipt và viết amendment; bộ runner cố ý không cho resume bằng code khác âm thầm.

## Cách nhóm phân công

1. Một bạn quản lý HF/Kaggle, input private, quota và export.
2. Một bạn kiểm tra calibration/cache/logs, điều hành 32 trial và ablations.
3. Một bạn đọc validation/constraint/importance, ghi các thay đổi protocol trước khi lock.
4. Cả nhóm chốt thiết kế, chạy một batch test, dùng báo cáo tự sinh để viết phương pháp/kết quả và nêu giới hạn.

Nguồn, revision và giấy phép nằm trong `THIRD_PARTY.md`; protocol cập nhật ở `AMENDMENT.md`. Chưa có FAD-CLAP/Audiobox PQ, listening study, kết luận novelty hoặc kết quả tái lập toàn paper. Những phần này không được suy ra từ bộ test phần mềm.

## Tài liệu nhóm có thể dùng ngay

- `START_HERE.md`: thứ tự việc cần làm và những phần đã hoàn tất.
- `METHODS_DRAFT.md`: bản nháp phương pháp và khung kết quả, chưa có điểm GPU.
- `data_audit/DATA_AUDIT.md`: kiểm kê toàn metadata, coverage từng profile và giao nhau giữa profile.
- `PROGRESS.md`: tiến độ đã kiểm chứng và phần còn chờ Kaggle.

Bản cập nhật 04/11 thay code digest của gói 03/11; dùng gói mới cho run mới. Nếu đã có cache/checkpoint từ bản cũ, giữ export cũ; runner cố ý không cho trộn hai code digest. Không ghi đè history hoặc tắt kiểm hash để tiếp tục.
