# Diagnostic sai số nội suy matched-PQ

Tối đa hai điểm waveform thật trên DEV_FIT, một điểm cho mỗi vòng thiết kế, chỉ để đo sai số nội suy. C1 ACK C4-021 lúc 08:00:21 UTC cho phép ngân sách này; cần C3 ACK/pin trước mỗi run. Chưa chạy diagnostic, chưa thấy số DEV_FIT. Lưới chính vẫn đúng 11 alpha từ 0 đến 1, bước 0,1.

Trước diagnostic, C1/C3 pin bảng 11 điểm, điểm vận hành w của C2, PQ mục tiêu và đúng một đoạn [a,b] kề nhau trong thứ tự alpha theo STATS_PLAN. Nếu nhiều đoạn giao PQ, C1/C3 chọn nhánh baseline mạnh nhất từ DEV_FIT và ghi pin trước khi nhận kết quả diagnostic. C4 không tự chọn nhánh từ kết quả mới.

Với Q(a) khác Q(b), dùng đúng alpha*=a+(b-a)*(Q_target-Q(a))/(Q(b)-Q(a)). Một alpha toàn tập, không chọn từng clip, không ngoại suy. Nếu target ngoài đoạn hoặc Q(a)=Q(b), ghi NOT_IDENTIFIABLE và không thử đoạn khác trong vòng đó. Nếu alpha* là endpoint đã có thì tái sử dụng đúng waveform/score của endpoint, không tạo một job mới hoặc một điểm thay thế.

C3 chấm blend(alpha*) cùng tập/source weights/transport/harness như bảng chính; báo PQ thực trừ Q_target và fidelity thực trừ nội suy, cùng CI95 bootstrap cặp theo nguồn/10.000 draw/seed20261120. Giữ số ở bảng diagnostic riêng. Không điều chỉnh lại alpha để đuổi PQ, không bổ sung vào họ baseline chính, không dùng diagnostic để mở DEV_GATE. Nếu sai số đáng kể, C1 xử lý tính hợp lệ của claim trước freeze; không coi nội suy là một waveform đã đo.

Mỗi vòng ghi commit/recipe/input/hash bảng/PQ mục tiêu/đoạn/alpha*/C3 ACK vào một cấu hình bất biến trước submit. Retry hạ tầng chỉ giữ nguyên điểm và dữ liệu, lưu mọi failure; không thay điểm để dùng lại ngân sách. Nếu không thực hiện thì báo sai số nội suy chưa được định lượng. C4 chưa triển khai admission riêng cho diagnostic; runner BLEND hiện chỉ nhận 11 alpha chính.
