# D9 — kiểm độc lập 3 claims, correction1/1

Nhập SHA256 `b0fbfb3a8f63ae01492c9d17e2d846126b2b10a87667322adc775c8755b359f6`; [bản A](imports/D9_MUSIC_METRICS_HUMAN_CORRELATION.md). Mẫu1/3/5; mở19/11/2026, không nhận SELF_CHECK thay review.

| Claim | Đối chiếu nguồn gốc | Kết luận |
|---|---|---|
| D9-1 | [Zimtohrli v1](https://arxiv.org/html/2509.26133v1), §4/Table1 | r0.95/rho0.94/tau0.81 đúng cho SQAM-POP-MUSIC n30, stimuli10s,15listeners, Opus/DAC. Không tự mở rộng sang restoration/pseudo-vocal/3s. |
| D9-3 | [Audiobox v1](https://arxiv.org/html/2502.05139v1), Table2/4 | Human OVL–GT-PQ0.778 đúng. A gán nhầm hàng PAM0.568/0.581 cho predictor Audiobox. Hàng Audiobox-PQ thật là GT-PQ0.587 và OVL0.464. Cần sửa label/model trong cả bảng và text. |
| D9-5 | [Gui et al. v2](https://arxiv.org/html/2311.01616v2), §4.2–4.4/Fig5 | Paper báo Pearson của per-song FAD với MOS, không xác nhận Spearman>0.50 như A. Paper nghiên cứu per-song FAD, nên câu “hoàn toàn không thể” cho một audio là quá rộng. SC203 vẫn dùng cohort-level FAD đã khóa; không thay estimator. |

Correction1/1: giữ đúng loại correlation, chiều score, đơn vị, version và bảng nguồn; loại các ngưỡng không trỏ được tới nguồn. Với D9-7 không biến tương quan thứ hạng5hệ của challenge thành clip-level validation cho riêng Multi-Mel-SNR. Không thay primary metric hoặc nhận JND/validity cho gain nhỏ từ bảng này. H7 đã chọn Zimtohrli trong learning trước outcome, còn phải khóa preprocessing/code; không đợi correction để đọc nguồn chính.
