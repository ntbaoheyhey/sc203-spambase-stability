# Bộ thử giao diện nghe offline — T4

**Chờ R1 kiểm thủ công, khoảng 5 phút.** Đây là ba tín hiệu synthetic, không phải dữ liệu nghiên cứu hay nhãn đánh giá SonicMaster. Không cần R2/R3 làm lại bản thử.

Private output: [lquangnhtt/sc203-v25-t4-browser-r4](https://www.kaggle.com/code/lquangnhtt/sc203-v25-t4-browser-r4/output), file `kit-tests/dryrun-kit.zip` (3.553.035 bytes; SHA256 `20b53a23a822a6dff0be396828cbb460423e032c57573aac860b41fc7fbd34ce`). Đăng nhập tài khoản nhóm đã có quyền. Chỉ tải ZIP này; key không nằm trong ZIP và không dùng trong bài nghe mù.

1. Tải và giải nén ZIP vào một thư mục, giữ nguyên các thư mục audio/hình. Mở `index.html` bằng Chrome hoặc Safari; không cần server. Trang phải ghi **BẢN THỬ GIAO DIỆN**, có ba mục AB, ABX, MUSHRA-lite.
2. Tắt mạng. Ở mục 1 chọn lặp từ 0,4 đến 0,8 giây, bấm Nghe A/B rồi Dừng. Xác nhận audio phát, lặp đúng vùng và chỉ một phiên bản phát tại một thời điểm. Mở hình phổ thử rồi ẩn lại.
3. Điền một lựa chọn bất kỳ cho AB và ABX; cho mỗi phiên bản ở MUSHRA-lite một điểm 0–100. Thử đánh dấu E5 ở một phiên bản mà chưa điền thời điểm lỗi: trang phải yêu cầu thời điểm; sau đó nhập 1,25 giây và lưu.
4. Tải lại trang khi vẫn offline. Xác nhận đủ ba mục đã lưu rồi bấm xuất CSV; mở file và kiểm cột `dry_run` đều là `1`, gồm AB/ABX/MUSHRA-lite. Đây là thử chức năng, không suy chất lượng từ các lựa chọn tùy ý.
5. Đặt CSV có hậu tố `_DRY_RUN.csv` vào `/Users/bao/Documents/ChatGPT/sc203/labels_v24/v25/`. Gửi trong chat: `T4 OK — Chrome/Safari phiên bản …`, hoặc nêu bước lỗi. T4 chỉ DONE sau R1 báo OK; CSV thử luôn bị loại khỏi phân tích nghe thật.

Đã kiểm trên Kaggle: Python 2/2 PASS, ZIP có ba mục và không chứa key. R4 đã cài Playwright/Chromium, mở file offline, đi qua assertions render/empty-export/audio-loop-switch-stop, rồi timeout ở locator nhãn “Phiên bản tốt hơn”. Chưa kiểm được CSV download/reload bằng browser. Không gọi đây là PASS, không gửi r5. Log và fixture được giữ tại `outputs/v25/jobs/t4-browser-r4/`; các mục K0/T5/T6/K1/T8 tiếp tục trong khi chờ.
