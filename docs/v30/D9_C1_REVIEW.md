# D9-C1 — đóng correction1/1, giữ số đúng và loại suy rộng

Nhập SHA256 `194e1613e836d381632bb362edc3d3030bb5d294f21991b3837d24e033dc063e`; giữ mẫu1/3/5. [Bản A](imports/D9_MUSIC_METRICS_HUMAN_CORRELATION_CORRECTED.md). Mở nguồn gốc19/11/2026.

1. [Zimtohrli v1 §4/Table1](https://arxiv.org/html/2509.26133v1): giữ r0.95/rho0.94/tau0.81 cho SQAM-POP-MUSIC n30 và15listeners. Không nhận “zero published validation” toàn literature hoặc chuyển thành restoration/vocal validity.
2. [Audiobox v1 §4.2.2/Table4](https://arxiv.org/html/2502.05139v1): đã sửa đúng hàng predictor PQ0.587 với GT-PQ và0.464 với OVL. A vẫn ghi n100: nguồn mô tả PAM-music500samples gồm100natural+400generated,10raters; loại n100 và section4.3 attribution. Không có phép suy PQ tăng tất yếu nghĩa người nghe thấy tốt hơn.
3. [Gui v2 §4.4/Fig5](https://arxiv.org/html/2311.01616v2): giữ PCC của per-song FAD với MOS, tính riêng năm testsets, CLAP/L-CLAP tốt hơn VGGish trong đánh giá này. Không nhận “statistically significant trên tất cả testsets” khi đoạn nguồn không cung cấp kiểm định đó. §4.2 dùng nhãn suy từ captions, khác listening MOS §4.4. SC203 vẫn cohort FAD64/56, loại câu A gán SC203 n≥100–1000.

Các khẳng định ngoài mẫu như ViSQOL là ITU standard, PEAQ hoàn toàn không đáng tin hoặc JND không tồn tại toàn literature không được nhập vào paper khi thiếu nguồn. Không đổi H7 prereg/metric/gate. Correction1/1 đóng, khôngC2.
