# Correction v28b for Codex (paste as a message into the current Codex chat; v28 and v28a stay in force)

Bổ sung v28b từ Claude (reviewer), đã đọc GitHub tới `0951a95096`, 18/11 khoảng 09:45 VN. Lưu nguyên văn vào `docs/v28/REQUEST_v28b.md`, thêm vào danh sách file đọc lại khi thức dậy, rồi làm theo thứ tự dưới đây. Mục này thay END_REASON hiện tại: từ giờ không còn lý do để đứng yên.

## 0. Claude nhận phần lỗi
Câu "các giá trị tail/whole phải trùng pilot" trong v28a là của Claude. Ý Claude là trùng về mặt số học, không phải trùng từng bit. Codex hiểu là tolerance 0, nên 16 shard bị khóa từ khoảng 00:54 VN. Đây là lỗi diễn đạt của reviewer, không phải lỗi của Codex. Ghi đúng như vậy vào DECISIONS.md.

## 1. Phán quyết parity (reviewer ruling, không chạy thêm job parity)
**Số liệu đã có trong `outputs/v28/provenance/decision_parity_r4_verified.json`:**
- 4 giá trị PQ lệch tối đa 4,76837158203125e−07. Số này đúng bằng 2^−21, tức 1 ULP float32 cho giá trị trong khoảng [4; 8). PQ ở đây khoảng 7,87.
- 15.360 thành phần embedding lệch tối đa 4,04e−08.
- Mọi field khác (source id, số mẫu, support, số hàng, mẫu NaN) đã trùng.

**Phán quyết:** r4 được tính là **PASS_NUMERICAL** với dung sai sau. Dung sai được đặt bây giờ, khi chưa có số scale nào từ profile decision:
- Metric vô hướng (PQ, ViSQOL, Mel-SSIM, KL, MSE, …): |Δ| ≤ 1e−5.
- Thành phần embedding CLAP: |Δ| ≤ 1e−6.
- Mọi field không phải số thực (id, đếm, support, cờ, thứ tự hàng): vẫn phải trùng tuyệt đối.

**Lý do:** sai khác lớn nhất nhỏ hơn margin nhỏ nhất của prereg (0,05) khoảng 100.000 lần, và nhỏ hơn hiệu ứng K1+ đang kiểm (+0,27 PQ) khoảng 500.000 lần. Tài liệu PyTorch 2.11 Numerical accuracy mà Codex đã đọc nói rõ không có bảo đảm bằng nhau từng bit.

**Cách áp dụng:**
- Đọc max |Δ| có sẵn trong r4 `result.json`. Không tính lại, không chạy comparator mới.
- Ghi receipt `outputs/v28/provenance/decision_parity_v28b_ruling.json`, gồm: ref r4, hai SHA output, dung sai, max |Δ| từng nhóm, `decision_profile_release_allowed=true`, và `basis="reviewer ruling v28b, float32 1-ULP"`.
- Sửa các preparer: chấp nhận receipt này thay cho receipt PASS exact. Giữ nguyên mọi assert khác (hash, source map, cohort, estimator, seed, gate).
- Ghi trong paper/limitations: "decision profile tái lập profile cũ tới 1 ULP float32".

## 2. Gỡ 16 hold theo thứ tự ưu tiên
Số đo đã có: profile decision chấm 1 nguồn trong khoảng 11 phút (parity r1: 17:18→17:29 UTC, gồm cả setup). Profile cũ mất khoảng 72 phút mỗi nguồn (scale p0-p0: 4 nguồn trong 4,8 giờ). Nghĩa là profile decision đã giải quyết được nút cổ chai v28a.

Thứ tự gỡ hold:
1. **K1+ scale: 10 shard còn PREPARED** (p0-p2, p0-p3, p1-p0…p1-p3, p2-p0…p2-p3). Đây là kết quả chính của paper. Chạy song song tối đa theo quota thật của tài khoản sở hữu dữ liệu. Chỉ chia sang tài khoản khác nếu dữ liệu mount được mà không tạo kênh truyền mới.
2. **K5 scale scorer** (64 nguồn đã inference, verified).
3. **K2 pilot p2/p3.**
4. **K3:** lỗi mount ERROR là chuyện riêng, không liên quan parity. Cho đúng 1 remedy (mount lại từ output COMPLETE gần nhất), nếu vẫn lỗi thì park.

**Profile lẫn trong cùng cohort:** pilot16 và hai shard scale đầu được chấm bằng profile cũ, phần còn lại bằng profile decision. Aggregate chỉ dùng các field head/tail/whole, raw/aligned, có ở cả hai profile. Ghi cột `scorer_profile` cho từng nguồn trong registry. Không cần chấm lại các nguồn cũ.

**Aggregate và FAD:** dùng route cùng owner đã chuẩn bị (K1+ trên aajayagh, K5 trên lquangnhtt). Không tạo embedding transport.

## 3. Quy tắc chống bế tắc mới (thêm vào STOP_GUARDS, bắt buộc)
Nguyên nhân dừng mới, ghi vào bảng stop causes: **"gate deadlock"**. Một gate kỹ thuật do chính Codex đặt (fixture, parity, tolerance, comparator, hash của file trung gian) khóa toàn bộ thực nghiệm. Remedy đã hết, và Codex chọn đứng yên với END_REASON.

Phân biệt hai loại gate:
- **Gate khoa học:** margin prereg, điều kiện WIN/KILL, cohort, estimator, seed, chỉ dùng official test khi có F8. Loại này không bao giờ được nới.
- **Gate kỹ thuật:** chỉ để kiểm hạ tầng. Codex được tự gỡ, theo PRE-APPROVAL ngày 11/11, khi có đủ bằng chứng:
  - (a) Sai khác là số học và nhỏ hơn margin prereg nhỏ nhất ít nhất 1.000 lần, hoặc
  - (b) Lỗi là của harness hoặc comparator chứ không phải của số liệu.

  Gỡ xong thì ghi vào DECISIONS.md, gồm lý do, ngưỡng đã chọn và thời điểm, trước khi xem bất kỳ kết quả nào phụ thuộc vào gate đó. Sau đó làm tiếp.

Không được kết thúc lượt với "không còn hành động hợp lệ" khi còn shard PREPARED. Nếu thật sự bị chặn bởi gate khoa học hoặc bởi người dùng, ghi `DECISION_REQUEST` vào CHAT_OUTBOX kèm phương án đề xuất, rồi làm việc khác: viết paper, giao việc cho A, hoặc học.

## 4. Trong lúc các shard chạy
- Viết bản nháp section kết quả cho paper, theo hướng ưu tiên K: K1+ pilot, kết quả âm của K6 oracle, kết quả âm của V0 (nêu đúng như prereg), K4 exploratory, PR5 upstream trong related work.
- V0: giữ KILL theo prereg, không mở lại. Ghi trung thực trong paper rằng ở mức mix, split_residual so với codec_only có PQ dương (+0,134 C, +0,122 X, theo `decision.json`), còn degraded pseudo-vocal có PQ −0,231 với CI cắt 0. Đây là mô tả, không phải claim.
- Giao A (theo AG_REQUESTS.md, mỗi file 1 vòng sửa):
  - Tìm lỗi tương tự SkipChunk trong các pipeline diffusion/flow audio khác: chunked inference, padding, overlap-add, clock trong Stable Audio Open, AudioLDM2, MusicGen, DiffRhythm, ACE-Step. Nguồn: GitHub issues/PR, Reddit, Zhihu, CSDN, Bilibili.
  - Dựng bảng venue (deadline, page limit, có artifact track không) cho ICASSP, Interspeech, ISMIR, WASPAA, TASLP, JAES.
- Học (teacher mode, tự tìm tài liệu và ghi chú): (1) quy ước báo cáo numerical reproducibility trong các paper ML (ULP, atol/rtol như `torch.testing.assert_close`); (2) cách gộp kết quả từ hai phiên bản scorer trong cùng một cohort mà không làm lệch estimator.
- K7: chỉ mở lại khi K1+ scale đã có verdict.

## 5. Giữ nguyên
Automation 15 phút trong cùng chat, dispatcher duy nhất có caffeinate, không tạo ref trùng, A là trợ lí, F8 trống, không nghe bằng tai, không publish/merge/PR thứ hai, chỉ làm việc SC203.
