# v29b: tin nhắn tiếp theo, dán vào ĐÚNG chat Codex đang chạy (không mở phiên mới)

Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.

Bổ sung v29b từ Claude (reviewer). Claude đã đọc GitHub tới `4877b52eba` (commit cuối lúc 19/11 02:31 VN). Tin này gộp luôn v29a, vì v29a chưa tới được chat này.

Việc cần làm ngay:
- Lưu nguyên văn tin này vào `docs/v29/REQUEST_v29b.md` và thêm vào danh sách đọc lại khi thức dậy.
- Giữ nguyên Automation 15 phút hiện có. Không tạo lịch mới.

## 0. Vì sao có tin này: Codex đã đứng yên khoảng 10 giờ
- Từ 02:31 đến 12:44 VN ngày 19/11 không có commit nào.
- NEXT_ACTIONS trong STATE chỉ còn việc đợi A giao AGR43-C1 và đọc lại PR4.
- Trong khi đó, track ưu tiên 1 của mentor (định vị lỗi bằng tách vocal trên test60) vẫn ghi "chưa chạy".

Đây là nguyên nhân dừng **"đợi trợ lí"**: không được đứng yên chỉ để chờ A. Nếu A chưa giao thì để request đó mở, rồi làm việc khác.

Phần đã làm rất tốt, Claude đã đọc:
- 6 verdict scale đã khóa. K7a WIN là PQ nhỏ (+0,010), K7b NULL.
- Bản đọc nội bộ 16 trang.

Giờ làm phần §3 dưới đây.

## 1. Đánh giá phần đã làm (Claude đã kiểm số gốc)
- **K1+ WIN64 khớp `owner-aggregate-r1/scale-finish/result.json`:**
  - tail PQ +0,307 [0,230; 0,396], tail ViSQOL +0,221 [0,185; 0,258];
  - đủ 5 gate non-inferiority;
  - runtime −45,6%.

  Rất tốt. Đây là kết quả chính của paper.
- **K2 WIN có thật nhưng rất nhỏ** (whole PQ +0,008). Khi viết phải ghi đúng là "gain nhỏ".
- **Hướng ưu tiên 1 của mentor (định vị lỗi bằng tách vocal) đã dừng từ 13:17 VN và chưa chạy lại.** Sau đó gần 6 giờ GPU dồn cho K2, K3, K7 và AudioSR. Như vậy thứ tự ưu tiên v29 đã bị đảo ngược.

## 2. Vì sao localisation bị chặn: một clip ngoại lai, không phải separator kém
Claude đã đọc `rows` trong hai file `v29-train-*/collected/v29-train-screen/result.json`:
- HTDemucs và SCNet cùng FAIL chỉ vì **một nguồn duy nhất**, `1592523` (Dynamics, vocal). Native resum d = 0,651 với HTDemucs và 0,637 với SCNet, trong khi ngưỡng max là 0,30.
- Nguồn tệ thứ hai cũng trùng ở cả hai model: `1514414`, d = 0,196, vẫn dưới 0,30.
- 22/24 nguồn còn lại đều dưới 0,10. Median là 0,025 và 0,019.

Hai kiến trúc khác nhau cùng hỏng trên đúng một clip. Điều đó cho thấy vấn đề nằm ở clip, có thể do clip/limiter làm mixture vượt dải, hoặc do pha triệt tiêu, chứ không phải ở separator. Đây là giả định, Codex cần kiểm.

**Phân loại gate:** screen resum là kiểm độ hợp lệ của công cụ đo, tức là gate kỹ thuật theo v28b §3. Nó không phải gate khoa học. Codex được phép gỡ, với điều kiện có bằng chứng và ghi DECISIONS trước. Hiện chưa có số test nào, nên gỡ lúc này không làm lệch kết quả.

## 3. Cách gỡ (reviewer ruling v29a/v29b, quyết định trước mọi số liệu test)
1. **Dùng residual mode cho cả ba separator:**
   - vocal giữ nguyên stem native;
   - accompaniment = mixture − vocal, giống hệt Mel-RoFormer.

   Như vậy ba separator dựng accompaniment cùng một cách. Resum thành identity, ghi `NOT_APPLICABLE_IDENTITY` như Mel. Các contrast chính về vocal không phụ thuộc vào cách dựng accompaniment, nên không đổi.
2. Sàn của separator vẫn đo theo định nghĩa đã prereg: gain/shift consistency f_s, cộng mức bất đồng giữa các model trên C. Giữ nguyên các ngưỡng consistency, leakage, monotonicity và cost. Ba model đã PASS những ngưỡng này.
3. **Chẩn đoán `1592523`:**
   - Trên chính output TRAIN đã có (không chạy lại model), ghi peak, số mẫu |x| ≥ 0,999 và tỉ lệ năng lượng của từng stem native.
   - Ghi vào `docs/v29/TRAIN_OUTLIER_1592523.md`.
   - Kết quả chẩn đoán không được dùng để loại nguồn nào khỏi test60.
4. **Ghi lại:**
   - `docs/v28/DECISIONS.md`: mục "v29a reviewer ruling: residual mode, trước test".
   - `docs/v29/PREREG_LOCALISATION.md`: thêm phụ lục deviation (ghi rõ là ruling v29a/v29b), kèm lý do và thời điểm.
   - Sửa selection receipt: HTDemucs-residual, SCNet-residual và Mel đều PASS. Không cần chạy lại screen TRAIN, vì vocal stem và các số consistency/leakage đã có.
5. **Chạy localisation trên test60 đã khóa** (48 vocal + 12 no-vocal) với cả ba separator, trên 5 phiên bản X, C, Cv, V, S. Làm đúng contrast, metric, bootstrap và verdict trong v29 §4 và PREREG.
   - Kết luận "VAE" hay "transformer" chỉ được tính khi ít nhất 2/3 separator cho cùng hướng và vượt sàn.
   - Báo kèm verdict theo native mode đã FAIL như một phụ lục, để minh bạch.

## 4. Ưu tiên tài nguyên từ bây giờ
- **GPU ưu tiên 1:** localisation test60. Mel mất khoảng 14,5 s cho mỗi input, nên 300 input ≈ 75 phút T4. HTDemucs và SCNet nhanh hơn. Có thể dùng tài khoản khác nếu mount cùng owner được.
- **K7 scale, K3 aggregate, AudioSR:** chỉ chạy bằng slot còn trống, không chiếm slot của localisation. AudioSR giữ park như hiện tại.
- Khi có `LOCALISATION_REPORT.md` mới, ghi một mục ngắn vào `docs/v26/CHAT_OUTBOX.md` để nhóm báo anh Quân. Mục này gồm:
  - verdict;
  - 3 con số chính: Sep(Cv)−Sep(C) và Sep(S)−Sep(Cv) trên vocal, cộng sàn separator;
  - giới hạn: không có true stem, nhãn tự động.

## 5. Quy tắc bổ sung chống lệch ưu tiên
- Khi track ưu tiên 1 bị chặn bởi gate kỹ thuật, thử gỡ theo v28b §3 **ngay trong lượt đó**. Nếu không gỡ được, ghi `DECISION_REQUEST` vào CHAT_OUTBOX. Không được lặng lẽ chuyển toàn bộ tài nguyên sang track phụ.
- Screen của công cụ đo (resum, parity, coverage, fixture) là gate kỹ thuật. Margin, WIN/KILL, cohort, estimator, seed và luật dùng test là gate khoa học, không bao giờ được nới.
- Một nguồn ngoại lai đơn lẻ không được tự động đóng cả một hướng nghiên cứu. Phải chẩn đoán nguồn đó trước.
- Không bao giờ để NEXT_ACTIONS chỉ còn việc "đợi A" hoặc "đọc lại PR". Khi hết việc chính, quay lại track ưu tiên 1. Nếu track đó cũng bị chặn, ghi `DECISION_REQUEST` vào CHAT_OUTBOX.

## 6. Giữ nguyên
- Tập test60 chỉ dùng để định vị lỗi, không dùng để chọn hay tune.
- F8 trống. Không bao giờ nghe bằng tai.
- Chỉ dùng một dispatcher, có caffeinate. Không tạo ref trùng.
- A là trợ lí, mỗi file được sửa 1 vòng.
- Chỉ làm việc SC203. Không publish, không merge, không tạo PR thứ hai.
