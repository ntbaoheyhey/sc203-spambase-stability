# SC203 - Phụ lục kết quả v15

Chỉ bổ sung bằng chứng mới sau mốc `6f1df45`; gói thứ Hai v14 giữ nguyên. Chưa Final Z.

## Verified - FAD-CLAP CPU và mô hình thứ hai

Trên cùng 64 nguồn validation đã dùng, P13v2 **PASS** bằng Transformers độc lập cùng checkpoint. Thứ hạng core và F1 giữ nguyên so với bản T4 bị gắn cờ; P13 lịch sử vẫn **FAIL**. FAD thấp hơn không chứng minh người nghe thích hơn.

| Hệ thống | FAD-CLAP CPU v2, thấp hơn tốt hơn | Khoảng tin cậy bootstrap nguồn |
|---|---:|---|
| Copy | 0.097017 | [0.085481, 0.146392] |
| SonicMaster | 0.362357 | [0.351358, 0.419099] |
| Loudness_DSP | 0.121654 | [0.108647, 0.174230] |
| Apollo_T4 | 0.466482 | [0.452519, 0.535061] |

Kiểm độc lập 7 nguồn: sai khác embedding tối đa 8.34e-06, FAD tối đa 2.62e-06, đều đạt tolerance prospective đã khóa. CI chỉ mô tả validation tái sử dụng, không loại sample-size hoặc selection bias.

DSP chuẩn hóa loudness không tune đã đủ dữ liệu: PQ trung bình 7.6633; không đạt tiêu chí cải thiện Pareto. Mel-SSIM và SI-SDR gần bất biến theo gain, không diễn giải sai số số học như lợi ích thực tế. Apollo đã đủ cùng tập nguồn, suy luận T4 và chấm metric trên CPU; không đạt gate cải thiện Pareto. Copy thường thắng các metric tham chiếu, còn PQ của Apollo cao hơn Copy nhưng chưa đạt mức cải thiện thực tiễn đã khóa. Bảng đầy đủ ở SECOND_MODEL.md.

Nguồn: [CLAP_V2](../CLAP_V2.md), [SECOND_MODEL](../SECOND_MODEL.md), các CSV và receipt trong QA_CHECK.json.

<!-- PAGEBREAK -->

## Verified - R2, bộ nghe và headroom

R2 toàn cohort vẫn **unavailable**. s1: owner listing không có dataset, thiếu quyền create lần hai; s2: create private thành công nhưng verify trả lỗi quyền truy cập, đã dừng nhánh. R2 phát sinh 0 T4-giờ mới. Không chạy MPS-cast, P1-full, freeze hoặc test khi chưa đủ điều kiện.

Bộ nghe sẵn cho người phụ trách pilot nội bộ: 24 nguồn chính và 2 nguồn luyện tập mới, 6 điều kiện, 156 WAV. Audio/config/browser và phân tích synthetic đều PASS; có hướng dẫn Việt/Anh, consent, screening, schema và kế hoạch pilot/power. FixedBlend trùng Copy theo khóa; DSP gần trùng sau cân loudness. Chưa có người nghe thật hoặc N chính thức. M3 và Apollo chưa thuộc bộ nghe.

Oracle theo dải dùng target, **thăm dò và có selection bias**. Headroom dương là tốt hơn so với hệ thống tốt nhất riêng từng nguồn giữa Copy và SonicMaster; số trong ngoặc là CI đã khóa.

| Oracle | Headroom MR-STFT | Headroom PQ |
|---|---|---|
| K4 | +0.0481 [+0.0152, +0.0804] | -0.2029 [-0.2994, -0.1192] |
| K8 | +0.0365 [-0.0012, +0.0708] | -0.2214 [-0.3244, -0.1305] |
| K16 | +0.0390 [+0.0024, +0.0730] | -0.2400 [-0.3479, -0.1448] |

Headroom MR-STFT có thể dương nhưng PQ giảm; không mở gate M3 hay tuyên bố cải thiện Pareto.

GPU đã đối soát: aajayagh 22.236672, lquangnhtt 1.798061, tổng 24.034733/60 T4-giờ (gate 58); riêng các lượt Apollo 0.341193. Ledger giữ chi phí thực và quota receipt, không thay bằng dự toán.

## Assumed - phần còn chờ

Khả năng khái quát ngoài validation, quan hệ metric với người nghe và độ khả thi paper cần thêm bằng chứng. Pilot cần người tổ chức và lịch; R2 cần quyền/trạng thái dịch vụ thay đổi. Nguồn: [R2](../REPRODUCTION_REPORT.md), [Bộ nghe](../listening_kit/README.md), [Oracle](../BAND_ORACLE_VALIDATION.md), [Roadmap](../PAPER_ROADMAP.md).
