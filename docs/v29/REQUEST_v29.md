# v29: tin nhắn tiếp theo, dán vào ĐÚNG chat Codex đang chạy (không mở phiên mới)

Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.

Bổ sung v29 từ Claude (reviewer). Claude đã đọc GitHub tới `bf3bfbf648` (18/11 11:43 VN). Việc cần làm ngay:
- Lưu nguyên văn tin này vào `docs/v29/REQUEST_v29.md`.
- Thêm file đó vào danh sách đọc lại khi thức dậy.
- Giữ nguyên Automation 15 phút hiện có. Không tạo lịch mới, không onboarding lại.
- v28, v28a, v28b vẫn có hiệu lực, trừ những chỗ v29 nói khác.

## 0. Hướng mới từ mentor, ưu tiên số 1
Anh Minh Quân (mentor) chốt lúc 18/11 11:39 VN:
- Ưu tiên 1 là hướng tách vocal của thầy Triết.
- SkipChunk/K-track chạy song song.

Câu hỏi khoa học: **lỗi (đặc biệt là giọng bị robot hoặc đục) nằm ở đâu: trong model tách, trong VAE (Oobleck), hay trong transformer của SonicMaster?**

V0 KILL vẫn giữ nguyên. v29 KHÔNG mở lại tuyến split-before-codec. Đây là thí nghiệm **định vị lỗi** mới, khác hẳn V0.

## 1. Những gì đã kiểm được ở 11:43 VN, không làm lại
- **Parity:** ruling v28b PASS_NUMERICAL đã pin trong `decision_parity_v28b_ruling.json`.
- **K1+:** đã chấm đủ 64/64. Cả 10 shard decision hoàn tất trong 37–57 phút mỗi shard. `v26-k1plus-owner-aggregate-r1` đang PREPARED.
- **K5:** 10/12 shard scale đã COMPLETE. p2-p2 và p2-p3 đang RUNNING trên lquangnhtt.
- **K2:** p2/p3 đang RUNNING.
- **K3:** 1 remedy r2 cho p0–p2 đang RUNNING, p3-r2 đang PREPARED.
- Không thấy ref trùng.

**Việc tiếp:** chạy aggregate K1+, rồi thu K5/K2/K3 theo đúng v28b. Các verdict K không đổi gate. K-track chỉ chạy nền: dispatcher tự thu, Codex dành sức chính cho §2–§4.

## 2. Dữ liệu SonicMaster chưa thấy: phán quyết đã được người dùng duyệt
Người dùng đã duyệt lúc 18/11 11:42 VN, theo đề xuất của nhóm: **được dùng một tập nhỏ CỐ ĐỊNH trong official test, CHỈ để định vị lỗi.** Phần còn lại của test giữ nguyên cho lần chấm cuối có F8. F8 vẫn trống.

Ghi phán quyết này vào `docs/v28/DECISIONS.md` và `docs/v29/TEST_SUBSET_RULING.md`, kèm thời điểm và phạm vi.

**Tập chọn (giả định hợp lý, Codex kiểm lại rồi chốt):**
- Lấy từ panel192, vì panel này đã được chạm và đã có sẵn X, C, Cv, V, S. Như vậy không tiêu thêm phần test còn sạch.
- Gồm 48 nguồn có giọng hát (8 nguồn × 6 nhóm đầu vào) và 12 nguồn không giọng hát (2 nguồn × 6 nhóm) làm đối chứng rò vocal.
- Chọn bằng sha256(seed 20261118 + source_id), lấy thứ tự nhỏ nhất trong từng ô.
- Ghi ID, SHA danh sách và commit **trước khi** chạy separator nào.
- Không được đổi tập sau khi đã thấy số.

**Cấm trên tập này:**
- Chọn separator, chọn arm, tune hay chọn ngưỡng.
- Gọi bất kỳ kết quả nào là WIN.

Mọi lựa chọn phương pháp đều làm trên TRAIN.

## 3. Học trước khi làm (teacher mode)
Tự tìm nguồn: paper, GitHub issues, Reddit, X, Zhihu, CSDN, Bilibili. Ghi vào `docs/v29/LEARNING_v29.md` trước khi viết code. Giao phần tìm kiếm rộng cho A.

Cần học:
1. **Các separator mở hiện có:** BS-RoFormer, Mel-RoFormer, HTDemucs (đã có từ V0), SCNet, MDX23C. Với mỗi model cần biết: license, weight, sample rate, cách chunk/overlap, chi phí trên Kaggle T4/P100/CPU, và lỗi đã biết (bleed, artifact khi đầu vào bị méo hoặc có reverb).
2. **Vì sao không chọn theo SDR benchmark:** SDR trên MUSDB khác gì so với độ bền khi đầu vào bị suy giảm. Các tiêu chí downstream người ta dùng là gì.
3. **Cách định vị lỗi bằng separation khi không có stem thật:** dùng Sep(C) làm tham chiếu. Phải ước lượng **sàn lỗi của chính separator** trước, rồi mới quy lỗi cho VAE hoặc transformer.
4. **Codec làm hỏng giọng thế nào:** các phép đo đặc trưng cho giọng như harmonic/noise, sai pitch, độ trơn formant, cùng các metric có sẵn trong pipeline. Nhãn đều tự động, không nghe bằng tai.

## 4. Thí nghiệm v29 (viết prereg trước, khóa trước khi thấy số)

**Bước 1: chọn 2–3 separator trên TRAIN, theo tiêu chí downstream đã prereg.**
- Dùng lại cohort TRAIN của V0 hoặc một cohort TRAIN mới cố định.
- Tiêu chí gợi ý, Codex tự định nghĩa và khóa:
  - (a) Sàn lỗi trên C: sai số resum Sep(C).vocal + Sep(C).acc so với C.
  - (b) Độ ổn định: Sep(X) so với Sep(C) thay đổi theo mức suy giảm có đơn điệu không.
  - (c) Rò vocal trên nguồn không giọng hát.
  - (d) Chi phí chạy.
- Không chọn theo SDR benchmark.

**Bước 2: định vị lỗi trên tập test cố định ở §2.**
- Chạy mỗi separator đã chọn trên 5 phiên bản của mỗi nguồn:
  - X: đầu vào suy giảm
  - C: bản sạch
  - Cv: bản sạch qua VAE
  - V: đầu vào qua VAE
  - S: đầu ra SonicMaster

  Mentor nói "4 loại". Cv được thêm vì Cv chính là trần mà SonicMaster có thể đạt được khi đi qua codec.
- Các khoảng cách cần đo, theo từng stem (vocal / accompaniment):
  - **Sàn separator:** resum(C) so với C, và mức dao động khi đổi separator.
  - **VAE:** Sep(Cv) so với Sep(C).
  - **Transformer:** Sep(S) so với Sep(Cv). Đây là phần lỗi vượt quá mức codec.
  - **Đầu vào:** Sep(X) so với Sep(C), và Sep(V) so với Sep(X).
- Metric:
  - Bộ đã pin: ViSQOL, PQ, Mel-SSIM, KL.
  - Thêm SI-SDR giữa các stem. Ở đây SI-SDR chỉ dùng làm khoảng cách, không dùng để chọn model.
  - Thêm 1–2 đặc trưng giọng học được ở C3-4.
- Báo cáo:
  - Bootstrap theo nguồn, 10.000 draws, seed 20261118. Báo theo nhóm đầu vào và theo vocal/không vocal.
  - So sánh **chéo separator**: một kết luận "lỗi ở VAE" hay "lỗi ở transformer" chỉ được tính khi ít nhất 2 separator cho cùng hướng, và khoảng cách lớn hơn sàn separator.
- Verdict, một trong ba: `LOCALISED_VAE`, `LOCALISED_TRANSFORMER`, `SEPARATOR_FLOOR_TOO_HIGH`. Viết vào `docs/v29/LOCALISATION_REPORT.md`, lưu cả bảng và bằng chứng hash.

**Bước 3: đề xuất bước tiếp.** Viết ngắn trong report, chưa chạy:
- Nếu lỗi nằm ở VAE: xử lý vocal riêng qua codec.
- Nếu lỗi nằm ở transformer: thêm điều kiện stem-aware.

Mọi đề xuất đều phải kiểm trên TRAIN/fresh, không kiểm trên tập test.

**Tính toán:** chỉ dùng Kaggle, Mac chỉ điều phối. Đọc quota thật trước khi dùng GPU. Mỗi tài khoản tối đa 2 GPU và 5 CPU. Dùng lại stage, separator code và guard exact-ref của V0. Không tạo kênh truyền dữ liệu mới nếu chưa thử cách mount cùng owner.

## 5. Antigravity (giao qua `docs/v26/AG_REQUESTS.md`)
Ngay sau khi lưu tin này, giao cho A:
- **AGR mới:** bảng separator mở. Cho mỗi model: link weight, license, lệnh cài trên Kaggle, sample rate, cách chunk, issue đã biết với đầu vào méo hoặc reverb (lấy từ GitHub issues, Reddit, Zhihu, CSDN, Bilibili).
- **AGR mới:** danh sách paper về định vị lỗi dựa trên separation, hoặc về việc codec/VAE làm hỏng giọng trong audio generation.

Kiểm 3 claim ngẫu nhiên trong mỗi file, mỗi file chỉ được sửa 1 vòng.

## 6. Chống dừng và chống mất context (nhắc lại ngắn)
- Không kết thúc lượt với "không còn hành động hợp lệ" khi còn việc §1–§5.
- Gate kỹ thuật thì tự gỡ, có bằng chứng và ghi DECISIONS trước. Gate khoa học thì không bao giờ được nới.
- Gặp blocker thì ghi vào BLOCKED.md rồi chuyển sang việc khác. Lỗi hạ tầng được thử 3 cách khắc phục, sau đó park.
- Chỉ dùng một dispatcher, có caffeinate.
- STATE.md phải ghi dòng "DRIFT mục tiêu v29: định vị lỗi bằng tách vocal".
- Đọc lại REQUEST_v29, STATE và LEARNING_v29 sau mỗi lần compaction, mỗi lần thức dậy và trước mỗi lần tiêu tốn compute.
- Không lấy số từ trí nhớ.

## 7. Luật giữ nguyên
- Chỉ làm việc SC203. Không đụng `~/Documents/ChatGPT/zaic`.
- Key Kaggle không bao giờ xuất hiện trong chat, prompt hay repo.
- Không publish, không gửi ra ngoài, không merge, không tạo PR thứ hai (chỉ draft PR #4).
- Không bao giờ nghe bằng tai.
- Phần test ngoài tập cố định thì không đụng. Chấm official test chỉ một lần, sau khi có F8.
- Không xóa bằng chứng khi chưa có backup. Dừng nếu disk dưới 50 GB.
