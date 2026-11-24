# Sơ đồ chính sách dừng và miền support

[PDF vector](figures/chunk_coverage.pdf), [SVG](figures/chunk_coverage.svg), [PNG](figures/chunk_coverage.png).

Sơ đồ trình bày geometry đã ghi trong K1+, không phải waveform hoặc một thí nghiệm mới. Input dài 30 s, cửa sổ 30 s, stride 20 s. Vòng lặp S_off dùng starts 0 và 20 s; chunk thứ hai chứa 10 s dữ liệu thật rồi 20 s zero padding. S_on dừng sau chunk đầu đã phủ input. Hình chỉ vẽ vị trí input; vị trí decoded/stitch không được vẽ theo tỷ lệ này. [Protocol K1+](../v26/prereg/K1plus.md), [engine](../../src/v25/engine/core.py), [đối chiếu source tại submission](../../outputs/v29/provenance/k1_methods_source_reading.json).

Input 1.323.000 mẫu khác với 1.320.960 mẫu mỗi chunk decode. Phép đo K1+ giữ common valid support; export pad/trim về chiều dài input không là khôi phục nội dung thật ở 2.040 mẫu còn thiếu. K3 kiểm support bằng contrast riêng. S_fix chỉ restitch các decoded chunks của S_off theo true input starts, không gọi model thêm. Clock geometry có [upstream PR5](../v27/UPSTREAM_PRIOR_ART.md); phần có evidence SC203 là chính sách bỏ chunk dư và phép đo ghép cặp. [K1+ scale](../v28/K1PLUS_SCALE_VERDICT.md).

Caption đề xuất: Chính sách dừng sau coverage và vòng lặp tiếp tục theo starts. Chunk dư không thêm miền input chưa phủ, nhưng model phi tuyến và phép trộn có thể thay đổi output trên miền đã phủ. Vì vậy tính dư về coverage không tự chứng minh tính dư về output hoặc lợi ích chất lượng. K1+ kiểm toàn bộ hệ quả S_on−S_off trong implementation đã ghim; không cô lập riêng padding, thay đổi batch shape, conditioning hoặc phép trộn thành một nguyên nhân duy nhất.

Các số geometry được đọc từ metadata/source đã có; không load audio hoặc tính metric/bootstrap. [Receipt render](../../outputs/v29/provenance/chunk_coverage_figure_rendered.json) ghim inputs và outputs. Tái tạo bằng `Rscript scripts/v29/render_chunk_coverage.R docs/v29/figures/chunk_coverage`.
