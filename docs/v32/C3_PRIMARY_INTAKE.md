# C1 tiếp nhận kiểm chứng độc lập ban đầu của C3

Cập nhật sau primary intake: [FAD intake](C3_FAD_INTAKE.md) giữ ba point MISMATCH/bốn CI MATCH_WITHIN_MC; tại5332cfc7a1 hai H1 third đã kiểm, K1 third/cutoff chưa đủ. [Test60 primary](C3_TEST60_INTAKE.md) đã khớp66comparisons/floor/loss/gates/verdict. C3-006 đã được partial merge sau kiểm198prefix paths. Tolerance/verdict giữ nguyên; các phần dưới là snapshot primary ban đầu.

C3 đã push [báo cáo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b4815782254b4bc0f667b719122b1174da41bec3/docs/lanes/c3/PRIMARY_VERIFICATION.md) tại commit `b4815782254b4bc0f667b719122b1174da41bec3`. C1 đọc lại report, proof và result nguyên bytes trên GitHub; result SHA256 khớp `9cabbd76607c1cd7aeaada756fa0b205709304baad131ec38e2dafcf0374b37f`. [Receipt tiếp nhận](../../outputs/v32/provenance/c3_primary_intake.json) chỉ kiểm hash, trạng thái và phạm vi; phép tính độc lập do C3 chạy trên Kaggle.

| Phần đã đối chiếu | Bằng chứng C3 | Giới hạn |
|---|---|---|
| K1+ scalar | 12 đối chiếu raw/aligned MATCH_INDEPENDENT | Chưa đủ năm gate khi FAD độc lập còn thiếu. |
| H1 scalar | 72 đối chiếu trên ba contrasts MATCH_INDEPENDENT | Không nâng claim incremental hoặc hardware parity. |
| Runtime | K1+ có bảy point estimates khớp, CI trong tolerance Monte Carlo 20 lần đã khóa; H1 có sáu đối chiếu exact | Hai ratio-of-means descriptive của K1+ không thuộc bảy đối chiếu CI. Không gọi CI K1+ là exact hoặc timing là hardware-matched. |
| H1 cấu trúc | 64 nguồn khớp plan và alias | Chỉ độ dài/cấu hình đã thử; không equivalence ở mọi độ dài. |
| H2-G | 42 checks khớp: sáu metadata và 36 dòng bảng | Geometry, không xác nhận quality, runtime hoặc H2-Q. |
| H5 | 12 endpoint statistics và họ sáu target claims qua Holm khớp | K1+/K2/K5/K7a còn qua điều chỉnh; compound WIN FWER vẫn chưa xác lập. |

Đây là **kiểm chứng một phần**. FAD độc lập, V3 chấm lại waveform, V4 test60, H3/H4/H7/H2-Q và kiểm bản thảo của C3 chưa nằm trong receipt này. Không gọi toàn bộ WIN, localisation hoặc manuscript đã được C3 xác minh. Verdict K/H và gate gốc giữ nguyên; leave-one-out hậu nghiệm không là phép kiểm lại compound WIN.

[Bản đọc v32](PAPER_READING_COPY.pdf) / [Markdown](PAPER_READING_COPY.md) ghim prose `7cf11c6344fee590a014a5447121fd44b2e97bb6`, trước lần tiếp nhận này. Tài liệu hiện tại là phần bổ sung về kiểm chứng; PDF không được ghi lại chỉ để thêm trạng thái. C3 chưa gửi MERGE_READY, nên C1 chưa merge nhánh lane. F8 trống; test60 chỉ localisation, không chọn hoặc tune Method B.
