# Playbook nghiên cứu lỗi âm thanh

Phiên bản v25k, 17/11/2026. Hướng dẫn diễn giải bằng chứng cho báo cáo mentor; xem [learn/L0](learn/L0.md) và [learn/R1](learn/R1.md). Giữ thứ tự kiểm bộ phát hiện → phân nhóm lỗi → Phase A và báo cáo. Chỉ mở công việc phương pháp sau khi giao báo cáo; không có nghe bằng người.

## Checklist trước khi đề xuất giải pháp

1. Viết **quan sát có nguồn**: clip/source nào, thời điểm nào, phép đo nào đổi. Ghi rõ lời nhận xét kế thừa từ paper/teammate; không trình bày chúng như kết quả đã nghe của máy.
2. Khóa dữ liệu và vai trò: test đã thấy chỉ mô tả/tái hiện; train mới dùng kiểm cơ chế và sinh ý tưởng. Chia theo source, không coi các variant cùng nguồn là độc lập.
3. Vẽ đường chạy thật từ loader đến export. Ghi sample clock, shape, dtype, pad/crop, gain/clamp và mọi nguồn ngẫu nhiên; đọc cả caller lẫn model.
4. Định vị: thời gian → band → stem → stage. So C, X, Cv, V, S_on, S_off; dùng cùng support và ghi số mẫu bị cắt. Báo raw/aligned song song.
5. Kiểm dụng cụ trước: injection ba mức, đối chứng C/Cv và perturbation vô hại. Bộ phát hiện không đạt giữ FAILED hoặc UNVALIDATED; không đổi họ, phiên bản hoặc ngưỡng trước báo cáo để tìm một kết quả đạt. Artifact do tracker/separator không tự là lỗi model.
6. Ghi giả thuyết **trước chạy**: quan sát, cơ chế, dự đoán định lượng, kết quả bác bỏ, control, chi phí. Liệt kê ít nhất một cơ chế cạnh tranh.
7. Chọn phép thử rẻ nhất đổi một yếu tố; giữ input/seed/runtime/precision. Tái sử dụng bằng chứng DONE; không thay reference để làm đẹp kết quả.
8. Ghi mỗi run vào registry và lưu chunk/stage cần đối chiếu. Thất bại kỹ thuật đọc log rồi sửa, tối đa ba lần; không gọi job hoàn tất là giả thuyết PASS.
9. Tính paired effect và CI bootstrap theo source; báo noise floor, số nguồn, tolerance, runtime. FAD là thống kê tập và nhạy cỡ mẫu/embedding/reference.
10. Khóa protocol trước validation: ba strengths và identical/harmless controls trên TRAIN C/Cv. Mỗi tai cần ≥ 40 nguồn hợp lệ, AUC medium ≥ 0,85, swap ≥ 0,90, identical và harmless false alarms ≤ 10% trên cả hai nền. Nhãn xác nhận cần hai họ độc lập, đúng miền vocal/no-vocal, rồi đạt agreement trên panel. Repeat chấm lại độc lập; không có manual labels.
11. Kết luận trong giới hạn đối chứng: tương quan không tự chứng minh nguyên nhân; một metric tăng không đủ. Ghi cả kết quả bác bỏ và trường hợp chưa phân biệt được.
12. Sau báo cáo mới sinh ứng viên: cơ chế trên TRAIN → can thiệp → dự đoán → prior art → pilot WIN/KILL. Khóa split và tiêu chí trước chạy; kết quả exploratory cần replication trên nguồn mới. Không dùng panel TEST để chọn phương pháp.

## Ví dụ đã có: SkipChunk

**Quan sát báo lại:** teammate thấy tail 20–30 s cải thiện khi bỏ chunk dư; đầu 0–20 s gần như giữ nguyên trên 64 train clips. Chưa xem đó là xác nhận trên cohort độc lập.

**Định vị và đọc mã:** `PIPELINE_MAP.md` chỉ ra loop stride 20 s, chunk thứ hai chứa 20 s padding; decode thiếu 2.040 mẫu. Hai cơ chế cạnh tranh là nội dung chunk 2 lệch và crossfade lệch clock. Gain/export cũng cần kiểm.

**Phép thử:** K1 giữ input/settings, so S_on/S_off/S_fix/chunk-2-alone, lưu chunk; đo các vùng, lag kép và E9. H-K1a–d khóa ngưỡng trước GPU. Nếu S_fix vẫn kém, alignment không giải thích đủ; nếu không có peak46ms, không tuyên bố đã xác minh comb. Tail dùng ViSQOL/PQ và detector đã validated; không có ABX hay mô tả cảm giác nghe.

**Ý tưởng sau kiểm chứng:** chỉ ghi sửa placement hoặc bỏ pass dư như ứng viên tương ứng với cơ chế được hỗ trợ; chưa khẳng định là đóng góp phương pháp mới.

## Ví dụ diễn giải từ bằng chứng đã có

**Alignment và nội dung chunk.** Trên TRAIN, tail S_off trừ S_on có ΔPQ −0,2931 [−0,4689; −0,1402] và ΔViSQOL −0,1660 [−0,2269; −0,1127]. Mean S_fix gần S_on chưa đủ kết luận tương đương: CI vượt margin đã khóa. E9 chưa được nhận nên H-K1b/d vẫn INCONCLUSIVE. Bài học: tách phần giả thuyết đã đo khỏi phần thiếu dụng cụ; không gọi toàn bộ giả thuyết PASS. [K1 và artifacts](K1_SKIPCHUNK.md).

**Precision và seed floor.** Đã phân tích năm seed và 15 phép đổi một yếu tố, mỗi cấu hình đủ 64 nguồn. Với precision kết hợp O15, ΔFAD +0,146154 [0,112045; 0,183778] vượt tolerance 0,002: đủ bác bỏ H-A5 “không metric nào vượt tolerance”. Bốn CI metric còn lại chứa 0 không chứng minh tương đương. H-A4 về prompt vẫn thiếu tai hợp lệ; H-A6 là clamp/click, không phải prompt. Chưa có importance từ đủ 40 joint. [Batch next2](../../outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/result.json), [giả thuyết](HYPOTHESES.md).

**Cổng trước khi quy lỗi cho một stage.** Kiểm suy giảm nhạc cụ E2m đủ 40 nguồn: DSP đạt, nhưng ViSQOL trên Cv có AUC 0,6181, dưới 0,85. Do đó chưa có pair để gán codec/generator hoặc tính prevalence; present = NA không có nghĩa là vắng lỗi. W3 đã đủ metric cho 192 nguồn vẫn không thay thế được nhãn hợp lệ. Ví dụ attribution thực đo còn chờ M1 → W2/W4; chưa hoàn tất phần này của R3. [Validation](MACHINE_LISTENING_VALIDATION.md), [metric panel](W3_METRICS.md).

Nguồn phương pháp đã mở trong L0: [SonicMaster A.9–A.10](https://arxiv.org/html/2508.03448v5), [FAD cho nhạc, §3.3–4](https://arxiv.org/html/2311.01616v2), [webMUSHRA: randomize, loop, hidden reference](https://github.com/audiolabs/webMUSHRA/blob/master/doc/experimenter.md). Chỉ kế thừa nguyên tắc đối chứng; không triển khai thử nghe.
