# FAD-CLAP v2 — CPU và kiểm độc lập

## Verified — kết quả

P13v2 **PASS**; P13 lịch sử vẫn **FAIL**. Đây là phiên bản metric mới đã khóa trong PREREG_v15 tại commit 3267680 trước tính toán. Không sửa số T4 cũ, threshold cũ hoặc lựa chọn đã khóa. Cùng 64 nguồn validation đã dùng ở v5/F1/M3, không phải mẫu kiểm định độc lập.

| Hệ thống | FAD CPU v2 ↓ | CI bootstrap nguồn 95% | FAD T4 v1, P13 FAIL |
|---|---:|---|---:|
| Copy | 0.097017 | [0.085481, 0.146392] | 0.097028 |
| alpha_0.25 | 0.202368 | [0.185729, 0.260134] | 0.202362 |
| alpha_0.5 | 0.258185 | [0.244651, 0.315721] | 0.258230 |
| alpha_0.75 | 0.320374 | [0.309327, 0.376692] | 0.320476 |
| SonicMaster | 0.362357 | [0.351358, 0.419099] | 0.362304 |
| alpha_1.25 | 0.359467 | [0.348848, 0.418202] | 0.359496 |
| M3_selected_OOF | 0.132419 | [0.119875, 0.191530] | 0.132423 |

Bootstrap paired 10.000 lần, seed 15007. Thứ hạng 7 hệ thống giữ nguyên. Chênh FAD SonicMaster − copy là 0.265340; CI paired [0.229263, 0.314414]. Điểm thấp hơn trên metric này không đồng nghĩa người nghe thích hơn.

F1 đã tính đủ 48 cấu hình × 64 nguồn; thứ hạng CPU/T4 cũng không đổi. Không chọn lại F1 hoặc M3 từ kết quả v2. Chi tiết và thời gian thực ở `outputs/v15_20261107T234821Z/clap-v2/f1/result.json` và `outputs/v15_20261107T234821Z/statistics-f1/result.json`.

## Verified — kiểm bằng implementation khác

Upstream LAION-CLAP 1.1.7 so với Transformers 4.44.0 `ClapAudioModelWithProjection`, cùng checkpoint HTSAT-base, mapping tensor strict và frontend riêng. Kiểm 7/64 nguồn (10,9375%), mỗi nguồn đủ 8 điều kiện gồm target. Sai khác embedding lớn nhất 8.34371723e-06; FAD lớn nhất 2.61848175e-06, đều dưới ngưỡng prospective 1e-4. Số học FAD Gram/covariance được kiểm riêng với ngưỡng 1e-7. Đây không chỉ là chạy lại cùng implementation.

CPU, float32 model/float64 tổng hợp; common prefix 1.320.960 mẫu, stereo 44.100 Hz; mean-channel, soxr_hq 48.000 Hz, 3 crop 480.000 mẫu, quantization upstream, thứ tự batch và seed như PREREG_v15. Tất cả input/checkpoint/embedding đều có receipt SHA256. Nguồn sự thật: `clap-v2/core-plan.json`, `clap-v2/core-result.json`, `clap-v2/independent-repair1/result.json`, `clap-v2/statistics/result.json`, cùng thư mục output v15.

## Nghiên cứu và giới hạn

- [PyTorch 2.8 — Numerical accuracy](https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html): cùng input có thể khác kết quả do thiết bị, batching và thứ tự cộng floating point. Điều này làm giả thuyết GPU numerics hợp lý, chưa chứng minh nguyên nhân lỗi T4 cụ thể.
- [PyTorch 2.8 — Reproducibility](https://docs.pytorch.org/docs/2.8/notes/randomness.html): cố định seed không bảo đảm đồng nhất qua nền tảng hoặc phiên bản. V2 vì vậy khóa cả implementation, thiết bị và preprocessing.
- [Adapting Fréchet Audio Distance for Generative Music Evaluation](https://arxiv.org/html/2311.01616v2): FAD phụ thuộc cỡ mẫu và encoder; nguồn này đã có ở vòng trước, không tính mới vào WS7. Bootstrap v2 mô tả biến thiên của tập nguồn hiện có, không loại bias do số mẫu nhỏ hay biến nó thành đánh giá cảm nhận đã xác nhận.
- [An Empirical Analysis of Task-Induced Encoder Bias in Fréchet Audio Distance](https://arxiv.org/html/2602.23958): nhiệm vụ huấn luyện encoder ảnh hưởng thuộc tính được bảo toàn; không suy từ một encoder ra mọi khía cạnh chất lượng.

Toàn văn và hash đã lưu dưới `literature/fulltext/`; không thay metric hoặc trọng số theo các nguồn mới. FAD là metric cấp tập, không báo FAD từng clip. Các CI chỉ thăm dò trên 64 nguồn được tái sử dụng, không hiệu chỉnh selection bias.

## Assumed — chưa xác minh

Nguyên nhân chính xác sai khác T4/CPU chưa được chứng minh. Khả năng khái quát lên cohort 474 và độ tương quan với người nghe mới vẫn chờ R2 và nghiên cứu nghe thực.
