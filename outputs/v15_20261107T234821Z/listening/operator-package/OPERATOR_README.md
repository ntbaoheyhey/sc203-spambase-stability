# SC203 - bộ nghe nội bộ đã qua QA

Bản giao dùng webMUSHRA v3; chỉ dùng trong pilot nội bộ đã có đồng ý tham gia.
Chưa có điểm người nghe hoặc N chính thức. Không đưa admin/ hoặc archive này lên web.

Từ thư mục đã giải nén, xem thử bằng Python 3 (chỉ thư viện chuẩn):

    python3 serve.py --public public --responses responses --port 8765

Mở http://127.0.0.1:8765/?config=sc203_training_vi.yaml rồi lần lượt cấu hình
sc203_block1_vi.yaml và sc203_block2_vi.yaml. Đổi _vi thành _en cho tiếng Anh.
Nếu cổng đang có preview, dùng --port 8766; không khởi chạy thêm trên cùng cổng.
Mặc định từ chối lưu điểm, hiển thị rõ “Preview mode: no data saved”.

Người phụ trách chỉ thêm --collect sau khi đã có consent, lịch và mã người nghe Pxxx.
Giữ cùng mã cho hai block. Không nhập tên hoặc email. Không dùng dữ liệu synthetic
như dữ liệu người nghe. Bản gốc hướng dẫn chi tiết ở instructions/; hướng dẫn này
ưu tiên về phiên bản giao và đường dẫn chạy.

Phân tích sau pilot (cần numpy và scipy):

    python3 admin/import_sessions.py --sessions responses --mapping admin/mapping.json --output imported
    python3 admin/analyze.py --help

Kiểm screening trước phân tích primary; nếu không có người hợp lệ thì không tạo
primary.csv. Phiếu đồng ý, chú ý và kế hoạch pilot/power nằm trong instructions/.

Hai mươi bốn clip chính và hai clip luyện tập; sáu điều kiện mỗi clip.
FixedBlend alpha0 trùng Copy; Loudness_DSP gần trùng sau loudness matching.
Đây là các control đã khóa. Không có M3 predictor hoặc Apollo trong bộ nghe.
Audio là PCM24 stereo44100, đoạn giây10-20, cân loudness theo protocol.
Giấy phép nguồn/ứng dụng giữ trong bộ; việc chia sẻ công khai không thuộc phạm vi.
