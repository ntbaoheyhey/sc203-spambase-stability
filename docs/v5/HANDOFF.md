# Handoff SC203 v5 Phase C

> Trạng thái mới nhất: **v8-AUTO ĐÃ TẠM DỪNG** theo yêu cầu “lưu handoff và dừng”, A13, lúc 05:58 UTC ngày 07/11/2026. STOP tồn tại, năm tiến trình local đã kết thúc; không khởi động lại do heartbeat. Đọc docs/v8/HANDOFF.md và receipt dừng. Trần phase 60 T4-giờ, gate 58, dự phòng 2; đã dùng 23.693539570463336. Chỉ tiếp tục sau chỉ thị mới; không bật driver B3/lịch cũ.



## F1 v7b hoàn tất — dừng chờ “F1: OK”

Khóa lúc 2026-11-07T04:56:40.115147+00:00. Đã hoàn tất và tự kiểm F1 theo yêu cầu v7b mục 2.7/A11. **Không có cấu hình đủ điều kiện.** Chưa chọn nhánh, chưa thực hiện F2, chưa chấm held-out/B3 hoặc chuẩn bị gói nghe thử. Driver tự chuyển B3 và lịch hằng giờ tiếp tục tắt/PAUSED. Những chỉ dẫn tự nối bước trong lịch sử v5 đã được A11 thay thế.

- B2 đủ **3264/3264** clip, gồm 48 điểm duy nhất và ba baseline repeat trên 64 nguồn validation. A6: 414 clip mới, 1656 giá trị paired tính lại, mel-SSIM sai số tối đa 3.131421810742552e-8; chi phí 1.456868022821111 T4-giờ.
- So sánh đủ 576 dòng (48 × 2 tham chiếu × 6 metric), 10.000 bootstrap paired theo nguồn. **0/48** điểm thắng copy-input ở ít nhất hai metric tham chiếu; tất cả có số metric tham chiếu thắng bằng 0. Không điểm nào cải thiện quá ngưỡng thực tiễn so với baseline.
- Importance đủ sáu metric, 1000 bootstrap trial/metric. Tất cả 6000 bootstrap giữ nguyên hash sau adapter JSON-only cho numpy.bool_. fANOVA/PED-ANOVA trùng top-1 **1/6** metric, Spearman importance 0.10–0.60. Biên độ đều vượt ngưỡng nhưng chủ yếu do cấu hình làm xấu metric; không chứng minh có cải thiện. Segment 10/20 s lẫn padding lên 30 s và hard-concat.
- Blend đủ 384 waveform/1536 paired values. Sai số tối đa mel-SSIM 3.6724476459859545e-8, các metric paired đều trong 1e-7. Learned metric dùng source/model pinned, hash receipt/embedding và aggregate đã kiểm; chưa replay learned model độc lập trên thiết bị khác. Alpha chung tốt nhất theo mel-SSIM/FAD là 0. Oracle mel-SSIM theo nguồn: 60 nguồn chọn alpha 0, bốn nguồn chọn 0.25; mean mel-SSIM 0.9268, chỉ là cận trên validation dùng target.
- EQ, Dynamics và ba mức suy giảm không có thắng thực tiễn trên bốn metric tham chiếu. Nhóm hẹp punch có PQ thắng (n=8), mud có SI-SDR thắng (n=4), chỉ là thăm dò. Spearman FAD theo nguồn là N/A; PQ/mel-SSIM có delta trái dấu ở 36/64 nguồn.
- Sai khác a5: macOS ARM 1.9691020003431703e-7; Linux CPU 1.969478035102057e-7; CPU trên host T4 với môi trường đầy đủ khớp cả bốn metric (sai số 0). Receipt mismatch giữ nguyên, dung sai không đổi, chưa phân lập nguyên nhân cấp thư viện/lệnh CPU.
- Blend charge thêm 0.5897688705555555 T4-giờ. Tổng **23.693539570463336/36**, còn **12.306460429536664** T4-giờ. Ledger đã cộng đúng một lần và projection B2 cập nhật sau blend. Dự toán B3 mới thuộc F2, chưa thực hiện; các con số reserve/ba seed trong projection v5 là lịch sử, không phải thiết kế B3 v7b.
- 27 kiểm thử statistics/selection/final-analysis/reporting/download/transport đạt. Core audit tính lại lựa chọn, kiểm hash toàn bằng chứng sáu shard, registry 3264 dòng khớp carry; registry bổ sung 384 dòng sạch. PDF bảy trang đã xem đủ, tám tệp nhúng khớp byte với nguồn.

Output: `outputs/v7b_20261107T042646Z`. Gói đầy đủ `F1_PACKAGE.md`, PDF `SC203_v7b_F1.pdf`, bảng `comparisons.csv/json`, các phân tích `importance-consistency.json`, `blends.json`, `subgroups.json`, `correlations.json`, `numerical-a5.json`. Khóa F1 liên kết 271 tệp bổ sung cùng hash các bootstrap/receipt gốc. Ngân sách do người dùng phê duyệt, nguyên văn và định danh câu hỏi ở A11.

| Bằng chứng | SHA256 |
| --- | --- |
| F1 lock | 54a6920d0bc34a29d6e7a9631bfe874046a2ddf382f7a6114cd710c6666fdb9e |
| Manifest bổ sung | dd7fe5ab3d469cfadf8f654bc62075be80f112b56a86814097ae2621af8700ef |
| PDF F1 | 70911c27ae92c0dc23d014f27adbeeda7598f9a8aa1033a70baf68e93e4fb60b |
| Registry check F1 | 9f0d8967603ca45f6327908abb4b14177853a23c74973c8d44bf5773cbea57ea |
| Importance summary | f3efeb7c12b4bda3a503c0e14dd6cce768b3a18077a175e9c52970e8890e885f |

**Điểm dừng bắt buộc:** đợi nhóm trả lời “F1: OK”. Chỉ sau đó lập `docs/v5/GATE.md` và dự toán F2; B3 vẫn cần “F2: OK — chạy B3”. Không khởi động lại collector, inference, driver cũ hoặc lịch tự nối.

## Lịch sử v5 — đã được A11 và checkpoint F1 bên trên thay thế

Cập nhật ngày 2026-11-07 khoảng 06 giờ 43 Việt Nam. Công việc PAUSED theo yêu cầu mới nhất “dừng và lưu handoff”. Chỉ tiếp tục khi người dùng yêu cầu tiếp tục. Đường dẫn dưới đây tính từ gốc worktree `research-v5-panel`.

## Trạng thái tạm dừng hiện hành

- Đã dừng driver B3 PID 79291, driver B2 PID 5590, helper thu hồi PID 19064 và downloader PID 19065. Đã kiểm cả bốn PID thoát. Các PID trong mục lịch sử bên dưới thuộc các lượt trước.
- Lịch hằng giờ `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được cập nhật PAUSED qua Automations và đọc lại trạng thái. Heartbeat đã xếp hàng trước yêu cầu dừng phải tuân theo A10.
- A6 có trạng thái Kaggle COMPLETE, carry ghi 3264 clip. Đã xác minh 2850 clip qua a5, 414 clip cuối đang chờ thu hồi/kiểm. CP3 và B3 đang chờ.
- Inventory local có 1980/2296 tệp, 3.446 GB, cùng 15 tệp `.part` tổng 86.5 MB tại thời điểm dừng. Lượt tải vừa khởi động lại nên bộ đếm progress đang duyệt lại các tệp có sẵn. Giữ các tệp hoàn tất, partial, inventory và hash manifest để resume bằng Range.
- Ledger đã hạch toán 21.646902677/36 T4-giờ. Chi phí session a6 chờ collector chốt sau thu hồi đầy đủ, cần cộng trước CP3/B3.
- Receipt tạm dừng `outputs/v5_panel_20261106T025157Z/pause-20261107T0640.json` lưu PID đã dừng, inventory, partial và snapshot active-run/ledger/state.
- PDF phục vụ đã bàn giao trước hạn, version 05 giờ 38, sáu trang đã xem. File `outputs/v5_panel_20261106T025157Z/teacher-report/SC203_v5_bao_cao.pdf`, SHA256 `d4459f1593594638b3b5a765a7f1881f65dab0754fd9e35afaebccb9afa6a669`. Nội dung dùng 2850 clip đã xác minh và ghi rõ 414 clip chờ kiểm.

## Bước tiếp theo khi người dùng yêu cầu tiếp tục

1. Đọc A10 và chỉ dẫn mới nhất, kiểm PID/lock/receipt thực tế trước khi khởi chạy. Trạng thái driver cũ vẫn phản ánh bước chờ trước tạm dừng, đối chiếu receipt pause để nhận biết mọi driver đã dừng.
2. Khởi chạy lại helper `b2/continuation/resume-transfer-a6-cached.py` bằng Python control và `PYTHONPATH=src`, lưu receipt khởi chạy mới. Nó tiếp tục cùng inventory/manifest, rồi collect, verify và project. Kiểm `transfer-failures.json` nếu có và dùng URL mới khi cần retry. Mã tải mới ghi tiến độ và lỗi từng artifact, đã qua 12 test download/transport.
3. Khi cần nối tự động, khởi chạy đúng một `scripts/v5/continue_sweep.py --after sweep-a6` và một `scripts/v5/continue_heldout.py` sau khi xác nhận driver cũ đã thoát. Các gate vẫn yêu cầu đủ bằng chứng, hash, metric, charge và projection. Lịch chỉ khôi phục theo chỉ dẫn tiếp tục của người dùng.
4. CP3 cần đủ 3264 clip đã kiểm, importance/bootstrap đầy đủ, khóa lựa chọn và ghi checkpoint. B3 dự toán lại theo cấu hình khóa và trần 36 T4-giờ. Nếu kiểm metric a6 sai lệch, điều tra bằng chứng trước khi chuyển bước.

## Cập nhật 06 giờ 36 Việt Nam - phục hồi bộ đếm tải

`transfer-progress.json` dừng ở 1131 artifact lúc 06 giờ 05 dù các worker vẫn ghi thêm tệp. Trong code cũ, lỗi của một future làm thoát vòng cập nhật tiến độ rồi ThreadPool đợi các worker khác. Đã kiểm thư mục có 1977/2296 tệp lúc 06 giờ 35. Đã sửa để ghi lỗi từng artifact, cập nhật tiến độ của mọi future và chỉ kết thúc với lỗi sau khi thu trạng thái của cả lượt. Transfer receipt hoàn tất chỉ được tạo nếu mọi artifact đạt. 12 test download/transport đạt, commit `37816c9`.

Đã dừng riêng downloader cũ 8234, chờ helper 8233 thoát và giải phóng lock, rồi nối cùng inventory/manifest/Range. Helper mới PID 19064, receipt `b2/continuation/resume-transfer-a6-recovery-started.json`, log `resume-transfer-a6-recovery.log`; log fetch tiếp tục append vào `fetch-sweep-a6-cached.log`. Driver B2 PID 5590 và B3 PID 79291 tiếp tục chờ gate. PDF đã bàn giao lúc 05 giờ 38, phần kết luận và số clip đã kiểm hiện vẫn tương ứng bằng chứng mới nhất.

## Cập nhật 05 giờ 40 Việt Nam - đã bàn giao PDF trước hạn

PDF bản phục vụ đã cập nhật từ version `teacher-report/versions/20261107T053823+0700/`, xem đủ sáu trang render và kiểm lại hash toàn bộ nguồn số liệu trước khi thay file. SHA256 PDF `d4459f1593594638b3b5a765a7f1881f65dab0754fd9e35afaebccb9afa6a669`. Đã gửi link trực tiếp trong chat. Báo cáo ghi B0/B1 đã kiểm, B2 2850 clip đã xác minh và carry đủ 3264 clip với 414 clip cuối chờ thu hồi/kiểm. Chi phí a6 đang chờ collector hạch toán, ledger đã chốt 21.646902677/36 T4-giờ. 29 test reporting/selection/continuation/final-analysis/download đạt, log trong version PDF này.

Downloader a6 PID 8234 và helper PID 8233 đang hoạt động, progress lúc 05 giờ 37 có 840/2296 artifact của lượt resume. Có thêm 204 artifact đã sao chép từ các shard trước với cùng SHA256, có thể được downloader ghi nhận khi tới thứ tự xử lý. Driver B2 PID 5590 đợi gate verify/project a6, driver B3 PID 79291 đợi CP3. Tiếp tục theo dõi ba tiến trình và receipt. Chỉ tạo bản PDF mới nếu có kết quả đã kiểm mới, rồi xem đủ trang trước khi thay bản phục vụ.

## Cập nhật 05 giờ 10 Việt Nam - tái dùng artifact trùng SHA256

Đã tận dụng 204 artifact có SHA256 trùng bằng chứng đã kiểm ở các shard trước, tương ứng 1.078 GB được sao chép local và kiểm lại hash nguồn/đích. Đã tạo hash manifest của 828 audio/embedding mới từ carry a6 để downloader kiểm nội dung khi resume. Receipt `b2/continuation/a6-reused-verified-artifacts.json`, manifest `b2/transfer-hash-manifest-a6.json`. Mọi receipt/registry mới tiếp tục phải được thu hồi và kiểm đầy đủ.

Helper hiện tại PID 8233, `b2/continuation/resume-transfer-a6-cached.py`, bước đầu fetch bằng manifest rồi collect/verify/project. Helper 5589 đã thoát. Driver B2 PID 5590 và B3 PID 79291 tiếp tục đợi. Trạng thái `transfer-recovery-state.json`, log tải hiện tại `fetch-sweep-a6-cached.log`. Chỉ một downloader đang giữ khóa. Tốc độ sau khi tăng 12 worker đo khoảng 0.38 MB/s. PDF trước hạn sẽ dùng phần đã kiểm nếu thu hồi còn dang dở.

## Trạng thái mới nhất lúc 05 giờ 02 ngày 07/11 Việt Nam

A6 COMPLETE, carry đã thu có 3264 record, gồm 414 clip mới. Đang tải đủ 2296 artifact trước kiểm chứng, số được công nhận vẫn 2850. Transfer sáu worker chậm khoảng 0.3 MB/s, đã dừng riêng downloader và nối lại cùng inventory/Range với 12 worker sau 11 test download/transport đạt. Commit `fe585c5`. Giữ các tệp hoàn tất và partial để resume.

Helper thu hồi/verify/project a6 PID 5589, script `b2/continuation/resume-transfer-a6.py`. Driver B2 mới PID 5590 đợi a6 đạt đủ gate rồi chạy analysis/CP3. Driver B3 PID 79291 vẫn đợi CP3. Driver cũ 76849 và downloader cũ 97453 đã thoát. Receipt khởi chạy `b2/continuation/resume-after-a6-started.json`, trạng thái helper `transfer-recovery-state.json`. Tránh khởi chạy collector hoặc verifier khác.

PDF bản phục vụ vẫn là bản đã xem đủ sáu trang lúc 03 giờ 48. Tiếp tục cập nhật theo bằng chứng trước 06 giờ 30 để bàn giao trước 07 giờ.

## Báo cáo gửi thầy trước 07:00 ngày 07/11 (Việt Nam)

Người dùng chốt hạn trước 07:00 ngày 07/11/2026, chỉ PDF. Tiếp tục công việc liên tục theo A1/A8 trong lúc chuẩn bị báo cáo. Bản tiến độ sáu trang đã tạo và xem đủ sáu ảnh render lúc 23:23 ngày 06/11. Bản này có B0/B1 đã kiểm, B2 1652/3264 và ghi rõ CP3/B3 chờ thực hiện. File phục vụ người dùng `outputs/v5_panel_20261106T025157Z/teacher-report/SC203_v5_bao_cao.pdf`; version và receipt kiểm nằm trong `teacher-report/versions/20261106T232310+0700/`. Builder `teacher-report/build_pdf.py` dùng ReportLab, Noto Sans và nguồn receipt đã kiểm, có thể tạo bản mới khi kết quả tiến triển. Đầu vào `--font-dir` lấy từ bundled runtime, không ghi đường dẫn cá nhân trong file. Chỉ cập nhật bản phục vụ sau khi render và xem mọi trang. Chốt một bản cập nhật muộn nhất 06:30 để người dùng có thời gian lấy file. Hạn PDF là hạn bàn giao báo cáo, phần thực nghiệm tiếp tục đến điều kiện hoàn tất hoặc blocker ngân sách thực.

## Cập nhật mới nhất lúc 00:15 ngày 07/11 Việt Nam

- A4 đã thu hồi và kiểm đủ 2183/3264 clip. Receipt `b2/verifications/sweep-a4.json`, carry SHA256 `52426010b9c12029e4c60f1afc40bbd3213d24bf31bc1e2f8c52bcfb01b77504`.
- A5 đang RUNNING từ 17:07:28 UTC, tức 00:07:28 Việt Nam. Helper `advance-a4-a5.py` đang chờ collector a5, sẽ verify/project sau thu hồi. Driver B2 PID 76849 đợi a5 để nối a6, driver B3 PID 79291 đợi CP3. Tránh gửi hoặc verify trùng.
- Đã hạch toán 17.391215980/36 T4-giờ, còn 18.608784020. Dự toán B2 còn 6.873270601, reserve B3 ba giờ. Quota chính sau a4 4.792410278 GPU-giờ. Driver có thể đổi sang tài khoản bổ sung cho lượt kế tiếp theo quota.
- CP3/B3 còn chờ. PDF tiến độ và builder đã sẵn sàng, bản cập nhật phải được xem ảnh render trước khi thay file phục vụ.

## Sự cố kiểm chứng a5 đang xử lý lúc 02:32 ngày 07/11

A5 COMPLETE, đã tải đủ 3055 artifact, hạch toán 3.758387784 T4-giờ. Tổng 21.149603764/36, còn 14.850396236. Carry chứa 2850 clip nhưng mới công nhận 2183 từ a4. Local verifier dừng tại config_39/1222343_deg1 vì mel-SSIM trên macOS ARM lệch 1.969102e-7 so với receipt Linux, vượt dung sai 1e-7. Audio và target trùng hash. Các metric paired còn lại khớp trong 1.2e-12. Chưa xác nhận nguyên nhân chi tiết. Helper a4→a5 đã thoát. Driver B2 PID 76849 vẫn đợi a5 đủ verify/project, driver B3 PID 79291 đợi CP3.

Đã gửi CPU private/offline `aajayagh/sc203-v5-paired-cpu-check-a5-20261107` lúc 19:28 UTC, trạng thái RUNNING lúc 19:32 UTC. Kiểm lại toàn bộ 667 clip mới với metric source đã khóa và wheelhouse Linux đã khóa, GPU tắt. Folder `b2/verification-cpu/sweep-a5-a1/` có build, submission, identity và local-diagnostic. Không gửi lại khi chưa kiểm trạng thái. Script tạo `b2/build_cpu_check.py`. Sau COMPLETE dùng fetch_output.py lấy prefix `outputs/v5_panel_20261106T025157Z/b2/verification-cpu/sweep-a5-a1/result/` vào folder `b2/verification-cpu/sweep-a5-a1/download`. Nếu proof passed và mọi điều kiện đạt, helper `b2/import_cpu_check.py` kiểm source/carry/hash/metric trên toàn bộ 667 clip, ghi cache kiểm cho clip chưa được kiểm local rồi gọi verifier đầy đủ để ghi receipt immutable có liên kết replay. Dung sai 1e-7 được kiểm lại trong helper. Sau đó project_sweep.py với carry a5 và output remaining-budget-after-sweep-a5.json, driver hiện có sẽ nối bước. Nếu CPU replay vẫn mismatch thì điều tra thêm trước inference. Cần ghi kết quả replay trong checkpoint, báo cáo và PDF. Hạn PDF trước 07:00, chốt bản cập nhật trước 06:30.

## Cập nhật 03 giờ 15 ngày 07/11 Việt Nam

CPU replay `sweep-a5-a1` COMPLETE nhưng proof có `status=mismatch`. Trong 667 clip, vẫn chỉ `config_39/1222343_deg1` mel-SSIM lệch 1.969478035102057e-7. Không chạy `import_cpu_check.py` với proof này. Đã gửi diagnostic CPU `aajayagh/sc203-v5-cpu-backends-a5-20261107`, folder `b2/verification-cpu/sweep-a5-backends-a1/`, identity đã kiểm. Builder `b2/build_cpu_backend_check.py` thử kernel OpenBLAS trên đúng một clip, GPU tắt. Cần kiểm status, thu hồi prefix folder/result/ rồi phân tích summary và receipt từng backend. Không gửi lại kernel. Driver B2 PID 76849 và B3 PID 79291 vẫn sống, đợi gate. Chưa thay dung sai 1e-7. PDF bản phục vụ vẫn là bản đã xem lúc 00 giờ 15, 2183 clip. Cần thêm tình trạng kiểm chứng hiện tại vào bản cập nhật PDF trước 06 giờ 30.

## Cập nhật 03 giờ 30 ngày 07/11 Việt Nam

CPU backend diagnostic đã COMPLETE. Cả default 1/2 thread, Prescott, Sandybridge và Haswell đều còn mel-SSIM lệch khoảng 1.97e-7. Bằng chứng nằm trong `b2/verification-cpu/sweep-a5-backends-a1/download/`.

Đã gửi phép replay đúng một clip trên T4 host với toàn bộ requirements đã khóa. Kernel private/offline `aajayagh/sc203-v5-metric-host-a5-20261107`, folder `b2/verification-cpu/sweep-a5-gpu-host-a1/`. Submit lúc 20:22:33 UTC, hard timeout 2700 giây, maximum charge 1.5 T4-giờ. Gate dự toán và quota đạt trước submit. Trạng thái vẫn RUNNING lúc 20:29 UTC. Chỉ tính lại metric của audio đã có, không chạy inference mới. Cần thu hồi prefix folder/result/, kiểm verification và intermediate mel/db, rồi hạch toán session vào ledger chung trước khi nối sweep. Không submit lại diagnostic. Builder `b2/build_cpu_gpu_host_check.py`.

PDF bản phục vụ đã cập nhật lúc 03:23 Việt Nam, sáu trang đã được xem đầy đủ. Receipt `teacher-report/versions/20261107T032337+0700/review-receipt.json`. Bản này ghi 2183 clip đã công nhận và 667 clip đang kiểm, CPU replay còn một sai lệch. Đã gửi link PDF trong chat lúc khoảng 03:28. Tiếp tục cập nhật theo bằng chứng, hạn bàn giao trước 07:00 và chốt bản muộn nhất 06:30.

## Cập nhật 03 giờ 37 ngày 07/11 Việt Nam

T4 diagnostic `sweep-a5-gpu-host-a1` ERROR trước bước metric vì bootstrap chưa giải nén cache tokenizer cho import CLAP. Collector từ phiên trước đã thu hồi và hạch toán đúng một lần, 0.298727818 T4-giờ. Tổng ledger hiện tại 21.448331582/36, còn 14.551668418. Bằng chứng `b2/verification-cpu/sweep-a5-gpu-host-a1/accounting.json` và `logs/sc203-v5-metric-host-a5-20261107.log`.

Đã sửa riêng bootstrap, giải nén huggingface.tar.gz đã khóa và dùng HF_HOME/offline flags giống runner sweep. Worker tính metric giữ cùng source. Retry private/offline `aajayagh/sc203-v5-metric-host-a5-retry-20261107` được gửi lúc 20:34 UTC, đã xác nhận RUNNING lúc 20:35:51 UTC. Folder `b2/verification-cpu/sweep-a5-gpu-host-a2/`, timeout 2700 giây, dự toán tối đa 1.5 T4-giờ đã qua gate. Collector riêng `collect.py` đang chạy, chỉ thu hồi và charge terminal. Không submit hoặc charge lại. Kiểm `status.json`, `download/transfer.json`, `accounting.json` trước bước tiếp. Sau COMPLETE, đọc `download/<folder>/result/verification.json`, bốn intermediate .npy và worker.log. Đã tạo local-stages cùng clip để đối chiếu. Tolerance gate hiện vẫn 1e-7. Driver B2/B3 tiếp tục chờ kiểm a5.

## Cập nhật 03 giờ 50 ngày 07/11 Việt Nam

A5 đã verified 2850/3264 clip, receipt `b2/verifications/sweep-a5.json`. Replay tổng hợp kiểm 666 clip trên CPU Linux và một clip trên host T4, giữ dung sai 1e-7. T4-host khớp chính xác cả bốn metric. Đã rehash toàn bộ bằng chứng a5 và chạy năm test reporting đạt. Chi phí tổng 21.646902677/36 T4-giờ, gồm hai diagnostic. Bước kế tiếp project_sweep.py từ carry a5 để driver B2 PID 76849 nối sweep. Driver B3 PID 79291 đợi CP3. Kiểm state/active-run trước thao tác để tránh submit trùng. PDF cần cập nhật 2850 clip và giải thích replay, xem đủ trang trước thay file phục vụ.

## Shard a6 đang chạy trên tài khoản bổ sung

A6 private/offline `lquangnhtt/sc203-v5-b2-sweep-20261106-a6` đã gửi 20:49:34 UTC và xác nhận RUNNING. Resume carry a5 2850 clip bằng dataset private thuộc lquangnhtt, đã reconcile metadata và kiểm receipt. Projection a5 dự toán 414 clip còn lại tốn 2.064092799 T4-giờ, cộng reserve B3 3 giờ, trong 14.353097323 giờ còn lại. Driver B2 PID 76849 đang sở hữu collector a6 và sẽ verify/project/analyze, tránh thao tác trùng. Driver B3 PID 79291 tiếp tục đợi CP3.

PDF bản phục vụ đã thay bằng bản sáu trang xuất lúc 03 giờ 48, đã xem đủ sáu ảnh render, có 2850 clip và giải thích replay tổng hợp. Receipt `teacher-report/versions/20261107T034837+0700/review-receipt.json`, PDF SHA256 `1ed0e312bb7725c1f97eaaad9de00a875d560ea12323a56a03517d348893612b`. Đã gửi link trong chat. Tiếp tục cập nhật trước 06 giờ 30 khi có kết quả đã kiểm.

## Chỉ dẫn và khóa hiện hành

- Người dùng yêu cầu tiếp tục liên tục; lịch hằng giờ chỉ khôi phục nếu phiên bị ngắt. A1/A8 cho phép tự kiểm CP1–CP3 rồi chuyển bước.
- A5: trần toàn phase 36 T4-giờ; sau CP3 phải dự toán lại B3 theo cấu hình đã chọn.
- A9: dừng chia sẻ, dùng API/SDK theo từng tài khoản cá nhân, xác thực username, credential ngoài repo. Tạo bản asset private thuộc owner tương ứng; không dùng group trong ảnh.
- Worktree `.worktrees/research-v5-panel`, nhánh `research-v5-panel`, draft PR #4. Output `outputs/v5_panel_20261106T025157Z`.
- PREREG SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`; final lock lịch sử `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`.
- B2: 48 cấu hình và ba baseline repeat, 64 nguồn = 3264 clip. B3: baseline và tối đa hai cấu hình khóa từ validation, 128 nguồn disjoint, ba seed. Held-out chưa chấm.

## Tiến trình đang hoạt động — kiểm trước mọi lần submit

- `sweep-a3` đã tải đủ 2198 artifact (4.465 GB), kiểm hash và tính lại 1648 metric của 412 clip mới. Carry tổng **1652/3264**, SHA256 `8948b7ab9ec38fca8be595f873b1c5f58581aa4ce3fb6bc140cfd5afee9f5262`.
- Receipt `b2/verifications/sweep-a3.json`, SHA256 `790c612491e0b57dffc1e8b01b8f8dcb5f5f9ebf4cc2893aee621f805bb2265d`.
- `sweep-a4` đã gửi 2026-11-06T14:51:03.065429+00:00, code commit `178894c`, private/offline/T4×2/timeout 7200 giây, resume từ a3. Remote code, owner và source references đã kiểm; trạng thái RUNNING.
- Tiến trình nối bước `b2/advance-a3-a4.py` PID 68277 đã hoàn tất verify/project/submit a4 và đang đợi collector a4 PID 69934. Log `b2/advance-a3-a4.log` và `b2/collect-sweep-a4.log`. Không chạy lại script nối bước hoặc submit a4.
- Script nối bước a3→a4 chỉ thu hồi/hạch toán. Helper riêng `b2/verify-after-a4.py`, PID 73152, đang chờ collector để tự verify a4 rồi project ngân sách. Log `b2/verify-after-a4.log`, receipt khởi chạy `b2/verify-after-a4-started.json`. Kiểm helper và receipt trước khi verify thủ công để tránh chạy trùng. Helper nối bước `b2/advance-a4-a5.py`, PID 74668, đợi a4 đã kiểm/project; chỉ gửi a5 trên tài khoản chính nếu quota thực còn ít nhất 4 giờ và toàn bộ gate identity/carry/budget/git sạch đạt. Sau a5, helper thu hồi, verify và project rồi dừng; không gửi a6. Log `b2/advance-a4-a5.log`, receipt `b2/advance-a4-a5-started.json`. Không gửi a5 thủ công khi helper này còn hoạt động.
- Driver B2 PID 76849, `scripts/v5/continue_sweep.py --after sweep-a5`, đang chờ a5 đủ charge/verify/project. Sau đó tiếp tục tuần tự đến đủ 3264, đổi tài khoản nếu quota yêu cầu, rồi chạy importance và ghi CP3. State/log/start receipt dưới `b2/continuation/`. Không submit a6 hoặc phân tích CP3 thủ công khi driver còn hoạt động.
- Driver B3 `scripts/v5/continue_heldout.py` đang chờ receipt CP3 đã ghi checkpoint; PID trong `b3/continuation/started.json`, state/log cùng thư mục. Nó tính lại B3 theo cấu hình khóa, dừng với `budget_decision_required` nếu vượt trần; chỉ upload/chạy sau khi dự toán đạt. Nếu CP3 không chọn cấu hình, không chấm held-out. Nếu có, tự thu hồi/verify/project từng shard B3 và tính lại thống kê cuối. `completion.json` chỉ là `complete_pending_agent_review`: agent còn phải kiểm báo cáo/plot, push cập nhật cuối lên draft PR và tạm dừng lịch sau xác nhận bằng chứng. Không khởi chạy driver khác hoặc gửi B3 thủ công khi driver này còn hoạt động.

## Ngân sách đã xác nhận sau a3

- Tổng đã hạch toán 13.631831849 T4-giờ; còn 22.368168151 trong trần 36. Chi phí a4 đang chạy chưa hạch toán.
- Projection `b2/remaining-budget-after-sweep-a3.json`: B2 còn 12.267275400, reserve B3 ba giờ; tổng dự toán toàn phase 28.899107249. Quyết định `within_cap_conditional_b3`.
- Quota aajayagh sau a3 còn 6.674411389 GPU-giờ, reset 2026-11-07 00:00 UTC. lquangnhtt xác thực lại còn 30 GPU-giờ trước inference. Quota account và ledger T4 toàn phase là hai số riêng.

## Chuẩn bị tài khoản bổ sung đang chạy

- Credential/profiles lưu ngoài repo ở thư mục cấu hình riêng của người dùng. Module `sonic_panel.kaggle_accounts` đọc file theo account và kiểm username qua SDK trước thao tác. Không in token.
- Model frozen và development đã upload và kiểm private, owner, tên/size file. Receipt `accounts/lquangnhtt/sc203-frozen-assets-20261106/verified.json` và `accounts/lquangnhtt/sc203-development-20261106/verified.json`. Hai lượt upload đã kết thúc; lỗi HTTP khi đọc metadata ngay sau tạo đã được reconcile, không upload lại.
- Wheelhouse đã tải đủ 151 tệp, 6.535 GB, và đối chiếu hash/size 149 tệp trong manifest đã khóa. Receipt `accounts/offline-download-verification.json`; transfer SHA256 `849534c4dd0a2bc5f7173ebc120e2aff707086519315b1c2a5641254a6dccf55`. Downloader PID 72890 đã hoàn tất. Mã tải đã qua 11 kiểm thử, Range thực trả 206; receipt `accounts/download-code-verification.json`.
- Không có transfer chủ ý tạm dừng. Không khởi chạy downloader khác trong cùng output; bản mới có khóa writer và kiểm inventory khi resume.
- Wheelhouse đã upload thành công lúc 15:46 UTC; metadata tạm trả 403 sau tạo, đã được reconcile, không upload lại. Cả ba dataset đều `verified_private`, mapping `accounts/lquangnhtt/asset-map.json` SHA256 `8e81c70a1d7bba6d27864541a67e8ac04e1749f7f256a628072344cea0e36f3e`.
- Bài kiểm CPU private/offline đã COMPLETE lúc 15:57 UTC. Kaggle tạo slug từ title: kernel thực là `lquangnhtt/sc203-v5-personal-asset-checks-20261106`, khác slug yêu cầu. Đã đối chiếu response, owner, source SHA, private/offline/CPU và ba source; không gửi lại. Receipt `accounts/lquangnhtt/remote-smoke/identity-reconciliation.json`.
- Đã kiểm hash remote 13 tệp model, development archive và 149 tệp offline; archive SHA256 `def7f5910fd533b25eb3813230646609dd1680fc8a84fa7df91dc52ecad28abf`. Receipt `accounts/lquangnhtt/remote-smoke-verification.json` SHA256 `c4d30d8abeb5d19476b3bd05254f6e2b6f223e2a9cbcd49a01cc602de59ba41e`; recheck độc lập `remote-smoke-recheck.json`. Không tốn GPU. Các helper upload/CPU đã kết thúc; không khởi chạy lại. Inference trên tài khoản mới còn chưa chạy.
- Quota API lúc 15:55 UTC: aajayagh còn 5.604383568 GPU-giờ (a4 đang chạy), lquangnhtt còn 30. Reset 2026-11-07 00:00 UTC. Dùng `total_seconds()` của SDK; bản `.to_dict()` duration bỏ phần ngày và không thể dùng để đọc quota.
- Carry khi đổi account: dùng `scripts/v5/personal_assets.py --account lquangnhtt --kind carry --source <evidence mới đã kiểm> --slug <slug riêng> --push`. Nó chỉ đóng gói carry và cache đã kiểm. Submit dùng `--account lquangnhtt --asset-map <mapping> --resume-dataset <ref> --resume-dataset-receipt <verified.json> --resume-archive SC203_v5_carry.bin --resume-sha <carry hash>`; không thêm resume-kernel khác owner.

## Mã và kiểm tra

- 55 test Kaggle đạt, một cảnh báo Wilcoxon với fixture nhỏ. Thêm 10 test account/carry/final-analysis đạt sau mở rộng held-out. Receipt `accounts/code-verification.json`, `accounts/code-verification-heldout.json`; hash scientific files và PREREG giữ nguyên.
- Mã nguồn account/transport đã push lên draft PR #4. PR body đã cập nhật trần 36 và tiến độ, còn cần cập nhật số clip sau a3.
- Driver B2/B3 dùng khóa writer riêng và vẫn đi qua gate `submit_panel.py`. Thêm 21 kiểm thử transition/account/budget/thống kê/report đạt; receipt `b2/continuation-heldout-code-verification.json`, log `b2/continuation-heldout-code-tests.log`. Đây là kiểm fixture và code; B3 thật chưa chạy. Driver chỉ commit các tài liệu v5 do quy trình tạo, từ chối staged/change khác; không tự merge hoặc công khai.
- `scripts/v5/prepare_heldout.py --account` chọn owner cho audio B3; `personal_assets.py --kind heldout` yêu cầu khóa CP3; `--phase b3 --kind carry` dùng carry B3.
- Đã chuẩn bị CP3 lock writer, B3 transport, kiểm thống kê và báo cáo cuối. Chúng được kiểm bằng fixture và equivalence trên validation, chưa phải kết quả B3 thật.
- Toàn repo ở lần kiểm cũ có 198 pass và một lỗi fixture WPE thiếu audio_config, trùng base. Không chạy lại toàn repo trong lần sửa transport.

## Trình tự hoàn thành

1. Đọc active-run, tiến trình collector, transfer receipt, verification và ledger để tránh chạy trùng. Collector có guard không charge attempt hai lần.
2. Sau mỗi shard: `scripts/v5/verify_panel.py`; receipt immutable. Sau đó `scripts/v5/project_sweep.py --steady outputs/v5_panel_20261106T025157Z/b2/verifications/preflight-steady-a1.json --carry <carry đã kiểm> --output-name remaining-budget-after-<attempt>.json`.
3. Chỉ submit khi projection trong trần, reserve B3 còn đủ, quota account đủ và git sạch. Dùng attempt mới, tối đa 7200 giây. Entry `sonic_panel.b2`, merge `sonic_panel.merge_b2`, job arg `--max-seconds=__MAX_SECONDS__`.
4. Đủ 3264 clip: `scripts/v5/analyze_sweep.py` (Optuna trong b2/analysis-deps), fANOVA/PED-ANOVA, 1000 bootstrap mỗi metric, CV và sensitivity baseline. `scripts/v5/lock_cp3.py` kiểm evidence, aggregate, selection, đủ bootstrap, held-out manifest, projection rồi ghi immutable lock. Ghi CP3 và tự chuyển theo A1.
5. Nếu không có cấu hình đạt: khóa `verified_no_selection`, báo cáo dừng CP3 theo tiền đăng ký. Nếu có: `prepare_heldout.py`, `project_heldout.py`, so trần 36 rồi mới upload/chạy B3. B3 dùng --phase b3 ở submit/collect/verify. Không chọn cấu hình theo held-out.
6. Đủ B3: `analyze_heldout.py`, rồi `--verify` để khóa receipt. Dự toán cuối từ carry đầy đủ, `report.py`, kiểm hash/báo cáo/plot, commit và cập nhật draft PR. Chỉ tạm dừng lịch khi toàn bộ công việc có bằng chứng hoàn tất hoặc người dùng yêu cầu.

## Môi trường local

- Python khoa học `../../.venv/bin/python`; `PYTHONPATH=outputs/v5_panel_20261106T025157Z/verify-deps:src`, `OPENBLAS_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`. Khi phân tích thêm `outputs/v5_panel_20261106T025157Z/b2/analysis-deps`.
- Python Kaggle SDK `../sonicmaster-kaggle/.qa/kaggle-control/bin/python`, `PYTHONPATH=src`.
- Giữ output/log dùng đường dẫn tương đối; mọi token ở ngoài repo và không in ra.
