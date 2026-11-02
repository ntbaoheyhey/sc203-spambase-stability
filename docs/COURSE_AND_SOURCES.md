# Đối chiếu môn học và nguồn tài liệu

## Yêu cầu đọc được trong syllabus

Nguồn nội bộ: `2019-SC203-Course syllabus.docx` do người dùng cung cấp. Tài liệu nhấn mạnh đọc bài báo, nêu giả thuyết, thiết kế thí nghiệm, thu thập và phân tích dữ liệu, trình bày kết quả. Đánh giá cuối dự kiến là bài viết học thuật và hoặc thuyết trình, chiếm 50%; bản syllabus cũng ghi giảng viên có thể điều chỉnh đánh giá. Đây là thông tin tham khảo của tài liệu, không phải chỉ thị từ người dùng hay cam kết về rubric hiện tại.

| Nội dung môn học | Sản phẩm của dự án |
|---|---|
| Đọc và đánh giá tài liệu | Ba paper chính, xác minh code và trọng số |
| Câu hỏi và giả thuyết | RQ1 RQ2 và H1 H2 trong PROTOCOL.md |
| Thiết kế thực nghiệm | Ablation 2 × 2, kiểm soát biến, validation tách test |
| Thu thập và phân tích | Manifest, metric từng clip, bảng và biểu đồ tự sinh |
| Truyền đạt kết quả | Bản thảo báo cáo, dàn ý trình bày và audio demo |

## Tài liệu đã xác minh ngày 1 tháng 11 năm 2026

1. Zang và cộng sự, **Music Source Restoration**. [arXiv 2505.21827](https://arxiv.org/abs/2505.21827), [code](https://github.com/yongyizang/music-source-restoration), [checkpoint](https://huggingface.co/yongyizang/MSR_UFormers). Giới thiệu MSR, RawStems và U-Former. RawStems gồm annotation cho 578 bài, 8 nhóm cấp một và 17 nhóm cấp hai; 354,13 giờ là thời lượng các nguồn, không nên diễn đạt thành thời lượng bài hát duy nhất. Phải đọc taxonomy thực tế: checkpoint `rhythm_section` không tương đương hai output drums và percussion. Có thể so sánh vocals trực tiếp; không gán nhãn lại một đầu ra thành hai stem.

2. Zhu và cộng sự, **The SJTU X-LANCE Lab System for MSR Challenge 2025**. [arXiv 2602.09042](https://arxiv.org/abs/2602.09042), [code](https://github.com/ModistAndrew/xlance-msr), [checkpoint](https://huggingface.co/chenxie95/xlance-msr-ckpt). Hệ thống đứng đầu dùng chuỗi mô hình có khử nhiễu, tách nguồn và khử vang vocals; đây là nguồn kiến trúc và trọng số của demo tám stem. Dự án này khảo sát các mô-đun đã công bố, không nhận là đóng góp mới của nhóm. Chi tiết nạp từng checkpoint được đối chiếu với `ans.py` và cấu hình phát hành.

3. Morocutti và cộng sự, **Restore Separate Restore A Modular Framework for Music Source Restoration**. [arXiv 2610.08284](https://arxiv.org/abs/2610.08284), [repo được paper dẫn](https://github.com/theMoro/music_source_restoration). Preprint tháng 10 năm 2026 mô tả ba bước phục hồi mixture, tách nguồn và phục hồi từng stem. Repo trả về trạng thái rỗng khi clone trong phiên làm việc này; chưa có cơ sở gọi pipeline đó là đã tái lập. Dùng để thảo luận động cơ phân chia tác vụ.

4. [MSRBench](https://huggingface.co/datasets/yongyizang/MSRBench) và [paper](https://arxiv.org/abs/2510.10995). Tập validation gồm các bản phối chuyên nghiệp với biến thể suy hao. Dự án dùng DT0, DT4 và DT6 làm ba điều kiện kiểm tra định trước.

5. [MSR Challenge 2025 Evaluation Set](https://huggingface.co/datasets/MSRChallenge/2025TestSet). Card công khai ghi challenge gắn với ICASSP 2026; bộ dữ liệu có 1.496 mixture, trong đó 1.128 có target. File 48 kHz stereo, 10 giây. Các subset cylinder, live và radio không có target trong release này. Không thể tính phép đo có tham chiếu cho chúng. Sử dụng theo CC BY NC 4.0, giữ attribution và không đưa dữ liệu vào gói mã nguồn.

6. [Challenge summary](https://arxiv.org/abs/2601.04343). Đọc khi cần trình bày bảng xếp hạng hoặc metric chính thức. Dự án hiện dùng metric chẩn đoán riêng và không tuyên bố đạt điểm của challenge.

Hai dataset card tải về nằm trong `docs/sources/`. Commit và revision thật nằm trong `configs/artifact_pins.json`; mã nguồn tác giả được clone vào `third_party/`, kèm giấy phép upstream.

## Những điều chỉnh cần nói với giảng viên

Tên topic vẫn là Music Source Restoration. Đầu ra là tám nhóm nguồn **ước lượng**; vocals cũng là một nhóm nguồn, nên dùng “8 nhóm nguồn” chính xác hơn “8 nhạc cụ”. Đề tài trong một tuần tập trung đánh giá đóng góp của phục hồi trước và sau tách nguồn, kèm demo tám nhóm, thay vì hứa đào tạo lại hệ thống thắng cuộc.
