# Kế hoạch attention và screening — khóa trước dữ liệu người

## Verified — quy tắc chuẩn bị

Người phụ trách kiểm tai nghe thật, kênh trái/phải, mức nghe thoải mái, phát đủ cả hai clip huấn luyện và việc hiểu thang điểm. Xác nhận tai nghe trong form không tự chứng minh chất lượng thiết bị; ghi kiểm trực tiếp vào nhật ký pilot. Không dùng điều kiện mong muốn thắng làm câu trả lời đúng.

Không có đồng ý hoặc chưa qua huấn luyện: không bắt đầu main. Lỗi phát làm mất block hoặc thiếu một trong24clip: loại khỏi phân tích hoàn chỉnh chính, ghi số người/nguồn thiếu và lý do. Không điền điểm thay thế. Các phiên lưu trùng bị chặn; nhiều mã cho cùng người phải được người phụ trách giải quyết trước giải mù.

Hidden reference dưới90 ở hơn15%clip tạo **cờ sensitivity**, không tự loại khỏi phân tích chính. Báo song song toàn bộ mẫu hợp lệ và mẫu sau sensitivity. Không loại chỉ vì thích copy hoặc có thứ hạng trái kỳ vọng. Anchor thấp và các bản lặp copy dùng để xem sự nhất quán; không khóa cutoff loại bằng điểm pilot sau khi thấy dữ liệu.

Nếu scale bị ceiling/floor, anchor không phù hợp, hoặc quá tải6điều kiện, ghi vấn đề để thiết kế vòng tiếp theo; không sửa dữ liệu hoặc thay điều kiện trong cùng đợt. Mọi đổi protocol sau pilot phải được khóa phiên bản mới trước main.

## Assumed

Độ nhạy/specificity của các cờ chưa được xác nhận trên nhóm người nghe thật. Synthetic QA chỉ kiểm hành vi code.
