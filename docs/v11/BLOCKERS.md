# Blocker v11

- **Quyền remote chưa mở**: mọi ô khối xác nhận gốc trống (`overnight-gate-20261107T134644Z.json`); không gọi Kaggle/upload/GPU. Gate chỉ PROPOSED, ledger/mã cũ 60/58 không được vận hành. Khuyến nghị điền khối gốc nếu muốn R2.
- **H9 lịch sử**: metadata 403 v8 chưa đối soát; s1 recovery 1/2, s2 0/2. Không retry và không thay ref/tài khoản. Cần người dùng kiểm token/owner trước quyết định.
- **Nguồn tài liệu**: Holm PDF 403 ở Phase L cũ; không retry. PDF Sechidis timeout; brochure hội nghị và abstract follow-up đã mở. ISMIR portal chưa khả dụng; hạng ghi chưa xác minh.
- **Khoa học**: G-P1 pilot FAIL, không có metric tham chiếu vượt ngưỡng; `pilot-p1.json`. Không claim cải thiện, tiếp tục P-B; full R2 và held-out/ablation không mở.
- **Giới hạn thiết kế**: 62 nguồn đã tiêu thụ cách ly khỏi P; full split chỉ metadata. Mã full ARM-B/smoothing/full HPO và nghe thử chưa được thực thi. Pilot dùng lưới cache rút gọn, feature spectral cơ bản, không LUFS đo chuẩn. HPO có tham số inactive ở ARM-G, importance phải đọc kèm caveat.
