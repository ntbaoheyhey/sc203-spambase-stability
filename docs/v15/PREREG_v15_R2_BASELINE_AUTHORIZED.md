# Làm rõ prospective — baseline R2 cố định trên474

## Verified

Người dùng trả lời trực tiếp câu hỏi về xung đột WS2/D.8: **Cho phép chấm baseline R2 cố định trước**. Receipt riêng giữ nguyên câu hỏi/trả lời; bổ sung này được commit trước metric474. Nó supersedes đoạn đang-chờ của PREREG_v15_R2_ALT_METRICS.md, không sửa file khóa trước.

Chỉ Copy/SonicMaster cố định và target tham chiếu được chấm trên toàn474 cho tái lập. Không dùng metric83test hoặc62consumed để fit, HPO, chọnalpha/K, quyết địnhgate, chọn mô hình hay sửathreshold. P1 vẫn chỉ329train+val. Mọi mô hình/phương pháp mới trên83test vẫn chỉ được chấm một lần sauFROZEN_SELECTION hợp lệ đãcommit. Không gọi83 là hoàn toàn chưa từng đo baseline; công bố rõ ngoại lệ này trong báo cáo/paper.

InferenceMPS giữ nhãn DEVICE DEVIATION; scalar/PQ/CLAP trênCPU có cột thiết bị riêng. Không thayKaggleR2 hoặc cacheT4 cũ. Phạm vi: **partial reproduction on the locked 474-source cohort**. OriginalCLAP dùngHTSATtiny checkpoint8053c9775516af2f4902e1e8281e356cc1bf7a85e8b761908170767b77c3f037, seedsha256([8203,id]) nguyênworkerV8, quantization/crop/HTSAT/projection nguyênupstream; nếu không kiểm được implementation thì bảngthiếu phải ghiunavailable.

## Kiểm độc lập và thống kê

CLAPv2 full-cohort:48nguồn đầu theoSHA256(source_id+"v15-full-independent") trên474(>=10%) và tất cả3role; Transformers cùngcheckpoint, tolerance1e-4. P1 vẫn17/329nguồn như bổ sungtrước. Metric cổ điển kiểm>=5%nguồn và phép tổng hợp theo tolerance đãkhóa. KiểmoriginalCLAP trực tiếp đối với hàmupstream trên dữ liệu synthetic và những mẫuvalidation đãxem, không chọn theo kết quảcohort.

Seed/bootstrap/table tolerance không đổi: R2 theo `scripts/v8/aggregate_r2.py` và `src/sonic_v8/statistics.py`,10000source bootstrapseed9203, cutoffFAD và quyết địnhbảng nguyênkhóa. Bọc adapter namespacev15; không sửafilev8. CLAPv2 là nhãnCPUprospective; originalHTSATtiny vàv5base báo riêng. Không tuyên bốmatchpaper khi thiếu metric hoặc khi chỉ hoàn tất mộtshard.

## Assumed

Chưa có metriccohort từMPS khi khóa bổ sung này; chưa biết verdictbảng hoặcgateP1. Quyềnchấm baseline không bảo đảm kết quả và không mởtuning trên83.
