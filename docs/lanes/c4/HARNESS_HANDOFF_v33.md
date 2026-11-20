# Bàn giao harness hiện có cho C3

Harness được bàn giao nguyên trạng, với phạm vi đã kiểm dưới đây; đây không phải chứng nhận mọi metric hay kết quả khoa học. C1 là người merge; sau khi C1 xác nhận pin, C3 chép sang `src/lanes/c3/eval/` và sở hữu mọi thay đổi. C4 giữ bản pin và gửi CHANGE_REQUEST khi cần sửa. Manifest đường dẫn và SHA256 nằm ở `outputs/lanes/c4/provenance/harness_handoff_v33.json`.

| Phần | Đã kiểm | Giới hạn còn lại |
|---|---|---|
| Scalar C1 | Hai nguồn TRAIN, 60 hàng: PQ, ViSQOL, Mel-SSIM, KL; sai lệch tối đa bằng 0 trên fixture. Nguồn gồm 19 file C1 đóng gói nguyên bytes. | Không suy ra bằng nhau trên mọi đầu vào. C3 đã kiểm độc lập 30 Mel và 30 KL; PQ/ViSQOL độc lập còn lỗi build ở thông báo C3-020. |
| FAD | 64 nguồn, vector 512 chiều đã lưu; sáu điểm và sáu contrast khớp, bảy control qua. | Chưa chứng nhận độc lập embedding, bootstrap lịch sử hay FAD vocal. Giữ các finding FAD của C3. |
| Source records | Hai job, mỗi job 48 bản ghi và sáu raw-mixture match. | Đây là kiểm transport, support, provenance; không phải đầy đủ 19 metric lỗi. |
| Extension | Multi-Mel-SNR: năm control; SI-SNR: sáu control; MSR CLAP và Zimtohrli có receipt riêng. | Các recipe MSR và C1 CLAP khác nhau; không tráo tên hoặc suy ra parity toàn bộ. |
| Extractor | Smoke HTDemucs/SCNet/MelBand và pin nguồn, weights đã lưu. | Vocal là pseudo-reference khi không có stem thật; cần kiểm C3 và báo separator sensitivity. |
| Guard hạ tầng | guardr6 hoàn tất, 19 test qua, private v1 và hash remote đã đối chiếu. | Guard này chứa quyền v32; không dùng để cấp quyền DEV_FIT v33. |

Các receipt `*_verified.json` tương ứng, contract và test được liệt kê trong manifest. C3 kiểm local hash của manifest và đối chiếu commit C1 merge; không cần chạy lại các smoke đã verify để bắt đầu công việc v33. Các giới hạn N trong tài liệu lịch sử chỉ thuộc Method B; REQUEST_C4_v33 là quyền cho nghiên cứu D1 mới.

Smoke baseline SM0, SM5, BSR, SEP_BSR và Apollo configuration 2 được giữ nguyên. POST cũ nhận waveform H1 P5, chỉ chứng minh khả năng chạy hậu xử lý; DEV_FIT mới phải nhận đúng S=SM5 do C3 pin. SM0 dài hơn input; không dùng độ dài khác để tăng support đánh giá.

Public benchmark reproduction, intake-r2 và chuẩn bị BSR công bố được park theo v33. Intake-r1 ERROR, layout-r1 rejection và layout-r2 directory evidence vẫn giữ; hai sửa source intake đã được kiểm AST nhưng chưa chạy, không phải kết quả mới.

## C1 đã merge

C1-036 xác nhận commit `212b6b0a21c238a053232a8c2e1780177e3aa76b` chứa pin C4 `20bc5814a7ea85a00acca99336fafef15caab7aa`. C4 đọc lại 83 hash và ancestry, eval không đổi bytes. Từ đây C3 là chủ harness; C4 chỉ dùng pin, gửi CHANGE_REQUEST. Receipt: `outputs/lanes/c4/provenance/harness_c1_merge_v33.json`.
