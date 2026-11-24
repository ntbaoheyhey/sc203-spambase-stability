# Bộ nghe SC203 — chạy nội bộ, chưa thu dữ liệu người nghe

Để bắt đầu pilot sớm nhất khi nhóm sẵn sàng, xem [hướng dẫn chạy nhanh](PILOT_START_HERE.md) và [mẫu nhật ký phiên nghe](pilot-session-log.template.json). Các tệp này bổ sung hướng dẫn vận hành; archive 430 tệp đã kiểm hash giữ nguyên.

## Verified

Bộ nghe dùng 24 nguồn train mới và 2 nguồn huấn luyện riêng, loại các tập nghiên cứu cũ theo ID và kiểm PCM/fingerprint. Các receipt trong `outputs/v15_20261107T234821Z/listening/` là nguồn sự thật về mức hoàn tất; chỉ gọi sẵn triển khai khi có `delivery-qa.json` PASS.

Giữ bản webMUSHRA gốc và giấy phép. Bản giao v3 có sửa tương thích YAML và hiển thị lỗi lưu điểm; receipt từng phiên bản giữ mã gốc, bản vá và hash. Backend Python riêng chỉ lắng nghe loopback, không telemetry, không gửi dữ liệu ra ngoài. `public/` chứa ứng dụng, config mù và audio; `admin/` chứa mapping giải mù, loudness và công cụ phân tích. Không phục vụ `admin/` qua web. Không công bố bộ audio hoặc tuyển người trong phiên này.

QA bàn giao đã PASS; dùng bản **listening-kit-v3**, đã kiểm đủ cấu hình Việt/Anh, phát audio và phản hồi khi chế độ xem thử từ chối lưu. Từ thư mục `outputs/v15_20261107T234821Z/local-only/listening-kit-v3` chạy:

```bash
python3 serve.py --public public --responses responses --port 8765
```

Mở `http://127.0.0.1:8765/?config=sc203_training_vi.yaml`, sau đó hai block `sc203_block1_vi.yaml` và `sc203_block2_vi.yaml`. Đổi `_vi` thành `_en` cho tiếng Anh. Chế độ mặc định chỉ xem thử và từ chối lưu điểm. Người phụ trách pilot thêm `--collect` khi đã có đồng ý tham gia và lịch thực. Lưu cùng mã Pxxx cho hai block; không nhập tên/email. Không expose cổng ra Internet.

## Điều kiện và giới hạn

Sáu điều kiện chấm: hidden reference, low-pass anchor 3,5 kHz, copy-input, SonicMaster CPU cấu hình khóa, fixed blend và Loudness_DSP. Reference hiển thị riêng nhưng dùng đúng cùng PCM với hidden reference. Mỗi nguồn lấy cố định giây 10–20; fade10ms; cân từng điều kiện về−23LUFS, sau đó attenuation chung nếu cần giữ true peak xấp xỉ oversampling4 dưới−1dBFS. Không limiter hoặc nén mới.

Rule validation đã chọn fixed alpha=0. Vì vậy fixed blend là bản lặp copy; không đổi alpha để tạo khác biệt. DSP chỉ nhân gain nên cân loudness triệt tiêu phần biến đổi đó, dự kiến trùng copy tới sai số PCM. Hai điều kiện này là control nhất quán, không chứng minh thuật toán mới. M3 không có predictor deploy đã qua gate full nên bỏ; không dùng oracle. Apollo chỉ thêm trong phiên bản mới nếu có đủ output nguồn mới và protocol được khóa trước dữ liệu người nghe.

Hai block12clip, ngẫu nhiên thứ tự clip và điều kiện. Mã nguồn webMUSHRA có randomization runtime; mapping C1…C5 riêng mỗi clip được khóa bằng seed15007. Không suy danh tính hệ thống từ vị trí nút. Người phụ trách giữ mapping và có thể đổi thứ tự block theo mã chẵn/lẻ; ghi thứ tự thực vào nhật ký pilot.

## Phân tích

`scripts/v15/listening_import.py` chuyển dữ liệu webMUSHRA bằng private mapping thành CSV và screening receipts. `scripts/v15/listening_analysis.py` chạy ba đối chiếu đã định trước, Wilcoxon trên trung bình từng người nghe, Holm và bootstrap hai chiều người×nguồn. P-value có phạm vi điều kiện trên24clip; CI hai chiều là thăm dò. Không coi số rating là số mẫu độc lập. Dữ liệu thiếu bị chặn hoặc báo screening, không tự bù hay chọn hàng thuận lợi.

Toàn bộ QA phân tích dùng dữ liệu **synthetic**, tách khỏi thư mục phản hồi thực. Chưa có chất lượng cảm nhận thực nghiệm hoặc N main đã khóa. Xem `PILOT_POWER_PLAN.md`, `ATTENTION_CHECKS.md`, phiếu đồng ý và hướng dẫn VI/EN.

## Assumed

Giấy phép dataset card là CC-BY-2.0 và nguồn gốc Jamendo đã ghi trong selection; điều này chưa phải rà soát quyền phát hành mọi bản nhạc cho Internet. Bộ này dành nội bộ. Tính phù hợp anchor, thời gian mỗi block, sự thuận tiện của UI và phương sai người nghe cần pilot thật. Không dùng kết quả synthetic để kết luận các mục này đạt.
