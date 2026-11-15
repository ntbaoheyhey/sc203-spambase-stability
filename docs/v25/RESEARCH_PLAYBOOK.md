# Playbook nghiên cứu lỗi âm thanh

Phiên bản L0, 15/11/2026. Quy trình tái dùng; ba ví dụ cuối chỉ hoàn tất tại R3 sau số đo và nhãn thật. Learn note: `learn/L0.md`. Không huấn luyện phương pháp trong v25.

## Checklist trước khi đề xuất giải pháp

1. Viết **quan sát có nguồn**: ai nghe, clip nào, thời điểm nào, hoặc metric nào đổi. Tách phát biểu của người nghe khỏi suy luận của máy.
2. Khóa dữ liệu và vai trò: test đã thấy chỉ mô tả/tái hiện; train mới dùng kiểm cơ chế và sinh ý tưởng. Chia theo source, không coi các variant cùng nguồn là độc lập.
3. Vẽ đường chạy thật từ loader đến export. Ghi sample clock, shape, dtype, pad/crop, gain/clamp và mọi nguồn ngẫu nhiên; đọc cả caller lẫn model.
4. Định vị: thời gian → band → stem → stage. So C, X, Cv, V, S_on, S_off; dùng cùng support và ghi số mẫu bị cắt. Báo raw/aligned song song.
5. Kiểm dụng cụ trước: tín hiệu có đáp án biết trước, injection ba mức, đối chứng C/Cv; detector không đạt ngưỡng phải sửa hoặc bỏ. Artifact do tracker/separator không là lỗi model.
6. Ghi giả thuyết **trước chạy**: quan sát, cơ chế, dự đoán định lượng, kết quả bác bỏ, control, chi phí. Liệt kê ít nhất một cơ chế cạnh tranh.
7. Chọn phép thử rẻ nhất đổi một yếu tố; giữ input/seed/runtime/precision. Tái sử dụng bằng chứng DONE; không thay reference để làm đẹp kết quả.
8. Ghi mỗi run vào registry và lưu chunk/stage cần đối chiếu. Thất bại kỹ thuật đọc log rồi sửa, tối đa ba lần; không gọi job hoàn tất là giả thuyết PASS.
9. Tính paired effect và CI bootstrap theo source; báo noise floor, số nguồn, tolerance, runtime. FAD là thống kê tập và nhạy cỡ mẫu/embedding/reference.
10. Người nghe kiểm mù: ABX đo phân biệt; MUSHRA-lite đo mức chất lượng tương đối. Khóa key ngoài kit, cân loudness, randomize, hidden repeat, ghi timestamp lỗi.
11. Kết luận trong giới hạn đối chứng: tương quan không tự chứng minh nguyên nhân; một metric tăng không đủ. Ghi cả kết quả bác bỏ và trường hợp chưa phân biệt được.
12. Chỉ sau định vị mới sinh ứng viên: cơ chế → can thiệp tối thiểu → dự đoán metric/detector → prior art → pilot quyết định. v25 dừng ở danh sách ứng viên.

## Ví dụ đã có: SkipChunk

**Quan sát báo lại:** teammate thấy tail 20–30 s cải thiện khi bỏ chunk dư; đầu 0–20 s gần như giữ nguyên trên 64 train clips. Chưa xem đó là xác nhận trên cohort độc lập.

**Định vị và đọc mã:** `PIPELINE_MAP.md` chỉ ra loop stride 20 s, chunk thứ hai chứa 20 s padding; decode thiếu 2.040 mẫu. Hai cơ chế cạnh tranh là nội dung chunk 2 lệch và crossfade lệch clock. Gain/export cũng cần kiểm.

**Phép thử:** K1 giữ input/settings, so S_on/S_off/S_fix/chunk-2-alone, lưu chunk; đo các vùng, lag kép và E9. H-K1a–d khóa ngưỡng trước GPU. Nếu S_fix vẫn kém, alignment không giải thích đủ; nếu không có peak 46 ms, không tuyên bố đã xác minh comb. Người nghe làm ABX tail; máy không mô tả cảm giác nghe.

**Ý tưởng sau kiểm chứng:** chỉ ghi sửa placement hoặc bỏ pass dư như ứng viên tương ứng với cơ chế được hỗ trợ; chưa khẳng định là đóng góp phương pháp mới.

## Ba ví dụ cần điền tại R3

| Ví dụ | Bằng chứng bắt buộc trước kết luận | Tình trạng |
|---|---|---|
| K1: alignment hay content drift? | Chunks + S_fix + E9/E10 + ABX, gồm kết quả bác bỏ | Chưa chạy |
| A: precision/steps hay codec tạo E1? | Cv/V/S, seed floor, OFAT và detector hợp lệ | Chưa chạy |
| W: một lỗi thuộc stage nào? | Nhãn hai rater, kappa, timestamp, train replication | Chưa có nhãn |

Nguồn phương pháp đã mở: [SonicMaster A.9–A.10](https://arxiv.org/html/2508.03448v5), [FAD cho nhạc, §3.3–4](https://arxiv.org/html/2311.01616v2), [webMUSHRA: randomize, loop, hidden reference](https://github.com/audiolabs/webMUSHRA/blob/master/doc/experimenter.md). Chỉ tái dùng cách kiểm; không suy phương pháp trong paper phù hợp SonicMaster khi chưa định vị.
