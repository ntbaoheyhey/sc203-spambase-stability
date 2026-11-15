# Ngân hàng ý tưởng từ quan sát

Khởi tạo L0 ngày 15/11/2026; cập nhật sau mỗi kết quả bất ngờ. Learn note: `learn/L0.md`. **Không ý tưởng nào đã được chạy, huấn luyện, xếp hạng hay xác nhận mới lạ.** Nguồn “kế thừa” là số cũ trong REQUEST; “đọc mã” là suy luận tĩnh; “paper” là ngoại suy phải kiểm. R2 chỉ nâng hạng khi có bằng chứng định vị trên train và prior-art search.

| ID | Quan sát / bằng chứng | Cơ chế khả dĩ | Ý tưởng giải pháp cần đánh giá sau v25 | Phép thử quyết định rẻ nhất | Prior art hiện tại |
|---|---|---|---|---|---|
| I01 | Đọc mã: decode thiếu 2.040 mẫu, stitch dùng đuôi decoded | Hai clock lệch nhau | Đặt chunk theo input clock, normalize overlap trên support thật | K1 S_fix/S_off, E9 và lag kép | Overlap-add đã biết; không nhận novelty |
| I02 | Kế thừa teammate: cải thiện tập trung tail | Padding/carry làm chunk 2 drift | Dừng khi support đã phủ đủ; long-form cần rule context riêng | Chunk-2-alone và S_fix so S_on | SkipChunk của teammate; không nhận novelty |
| I03 | Đọc mã: seed reset nhưng Gaussian đầu vào đã comment | `mode`/eval có thể deterministic | Chọn replicate theo nguồn biến thiên thật thay random seed giả | A seed 0–4 × mode/sample; kiểm hash/metrics | Quy trình thí nghiệm; không là restoration method |
| I04 | Kế thừa Phase R: Cv gây phần lớn Mel-SSIM loss | Codec bỏ cấu trúc harmonic/transient | Đường phục hồi chi tiết riêng cho vùng mà Cv chứng minh mất thông tin | Detector C/Cv theo stem/band; chưa chạy method | DAC/Vocos gần; cần tìm ≥3 query |
| I05 | Kế thừa B1: kéo về X tăng fidelity metric, giảm PQ | Residual vừa chứa chi tiết vừa chứa degradation | Residual chỉ trên time-band có xác suất bị codec làm mất, kèm veto degradation | Kiểm residual C−Cv trùng artifact X−C ở đâu trên train | Ý tưởng riêng cần kiểm; B1 là đối chứng âm |
| I06 | Đọc mã: pooled clean condition train, zero/output-tail infer | Condition distribution mismatch | Condition theo độ tin cậy của vùng đã phục hồi, có fallback zero | Trace pooled branch và carry cùng waveform/seed trước mọi adaptation | SonicMaster conditioning; AudioGAR chỉ tương tự mismatch |
| I07 | Đọc mã: infer_single clamp carry, fullsong không clamp | Tail saturation lan qua condition | Tách gain cho carry khỏi output export, preserve scale metadata | T1 peak/clamp và paired wrapper nếu có over-range | Cần prior-art; không mặc định clamp là lỗi |
| I08 | Kế thừa clip-only: 258/314 output nhỏ hơn C | Restoration và loudness bị trộn | Bộ điều khiển level riêng với confidence tránh clip mới | A input-gain/RMS/E5/PQ; đo peak trước clamp | Normalization/mastering đã có; novelty chưa rõ |
| I09 | Kế thừa teammate: FP16 VAE đổi Mel-SSIM khoảng 0.004 | Encoder/decoder rounding khác transformer AMP | Precision thích ứng theo stage nhạy, giữ phần còn lại nhanh | T0 paired và A precision OFAT trên E1/E5 | Mixed precision đã biết; cần localized benefit |
| I10 | Paper Vocos: phase representation đổi periodicity | Decoder phase/detail khác magnitude | Ràng buộc phase coherence theo harmonic có confidence | C/Cv/S F0+phase, đối chứng lag và separator | Vocos/BigVGAN gần; chưa có bằng chứng SonicMaster |
| I11 | Paper AudioGAR: encoder/generated latent tách được | Decoder gặp latent ngoài phân bố | Chỉ can thiệp vùng latent được detector gắn với lỗi, không adapt toàn bộ | Hooks + source-held-out separation và Cv/V/S attribution | AudioGAR gần; FGD/DFT vẫn FROZEN |
| I12 | Thiết kế: E1 có thể do tracker/separator | Pseudo-artifact của dụng cụ | Ensemble agreement/abstention cho diagnosis; vùng bất đồng chuyển người nghe | Injection C/Cv và tracker agreement | Kỹ thuật đo, không nhận là restoration method |

Quy tắc thêm hàng: ghi clip/source/timestamp hoặc file:dòng; ghi observation mới hay kế thừa; cơ chế cạnh tranh; kết quả nào sẽ bỏ ý tưởng. Không dùng official-test numbers để chọn ứng viên. Hàng chưa có evidence không được tính đủ điểm “localized mechanism” tại R2. “Ý tưởng riêng” chỉ nghĩa được đề xuất ở đây, không là tuyên bố khoa học về novelty.
