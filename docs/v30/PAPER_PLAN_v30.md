# Kế hoạch paper v30

Cập nhật sau blind prereg3e92262967: C2 đã nhận verdict đầy đủ và ACK nhánh **N / no V/T search** theo NO_DOMINANT_STAGE. B vẫn thuộc C2, nhưng phương pháp theo cơ chế hiện tại không được mở scientific GPU/confirm; C2 viết report âm và khuyến nghị theo§9. Chưa có đóng góp phương pháp mới cho paper chính. Hướng thay thế cần thiết kế và authority độc lập, không sửa mapping để tránh kết quả âm. [Prereg/cohort và receipt phát hành](../v32/C2_COHORT_INTAKE.md).

Quyết định người dùng20/11/2026 08:37VN, ghi ở v32: **bài B do C2 là paper chính hướng ISMIR2027**. Bài A trở thành phần audit trong bài chính hoặc bài ngắn riêng. [Quyết định](../v32/DECISIONS.md). H1 cho thấy upstream PR5 đã thu được lợi ích và K1+ không thêm trên PR5 ở30s; H3 hai quality NULL; H4 chưa resolve cơ chế. Không giữ claim phương pháp mới hoặc cứu novelty bằng các nhánh K.

Readiness: NOT_READY_FOR_TARGET_SUBMISSION. C1 giữ audit, localisation test60, H1–H7/H6 và PR4; C2 sở hữu toàn bộ Method B, C3 kiểm chứng độc lập; C4 sở hữu baseline/harness bài B. C1 đã gửi full verdict cho C3/C4; C2 đã nhận sau blind prereg đã commit/push và ACK nhánhN; không gửi partial scores. F8 trống, official test chưa được duyệt. Lịch ISMIR2027 trong request còn tentative, cần nguồn edition2027 trước dùng làm deadline chính thức. [Phân công v32](../v32/REQUEST_v32_LANES.md).

| Claim dự kiến | Bằng chứng hiện có | Còn thiếu | Track lấp |
|---|---|---|---|
| Bỏ chunk dư cải thiện tail trong setup SonicMaster ghim | K1+ scale/prereg/CI/runtime; H1 đủ64 cho PR5+K1+=PR5 về cấu trúc trên30s | H1 numerical hoàn tất: PR5−baseline WIN; incremental structural NULL; không claim thêm gain trênPR5 ở30s | H1 bốn arms |
| Là lỗi policy có miền áp dụng đo được | H2-G census106558 duration hợp lệ; khoảng49–50% catalog có chunk dư theo hai clock | H2-Q full16×6 WIN_SHORT_GRID:25/29.9s WIN,20.1s NULL; controls10/20 identity; không full-song hoặc prevalence quality/speedup | H2-Q |
| Stopping policy có tác động phụ thuộc implementation | H3 full16 COMPLETE: AudioSR/Resemble đều NULL raw/aligned; Apollo structural NULL; hai ứng viên runtime giảm | POLICY_CLASS_OBSERVED_QUALITY_MIXED; không có replicated quality benefit; Resemble whole ViSQOL NI FAIL. Giới hạn hai cấu hình/TRAIN tái dùng giữ nguyên | H3 hoàn tất |
| Sensitivity của pad và carry | H4 full16 COMPLETE: NO_RESOLVED_MECHANISM; P/C/I đều UNRESOLVED | Mọi adjusted tail PQ/ViSQOL interval raw/aligned cắt0; chưa phân rã nguyên nhân K1+, không equivalence hoặc chọn cell | H4 hoàn tất |
| K gains chịu kiểm tra multiplicity | Sáu verdict khóa; CI pointwise | H5 target Holm hoàn tất:4/6survive; compound WIN FWER chưa xác lập | H5 secondary, không đổi verdict |
| Kết quả có xác nhận cuối | Reading copy16 trang đã kiểm | G3/final FREEZE/budget/F8 chưa đủ; gói dự thảo đã pin | H6 không execution |
| Metric có miền diễn giải rõ | PQ/ViSQOL + giới hạn đã báo | H7 COMPLETE_SECONDARY64; cả12 đối chiếu dấu cùng H1 raw PQ/ViSQOL; restoration/vocal validity vẫn chưa xác lập | L5/H7 |
| Định vị vocal | Full test60: SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE; primary48 đủ/raw-aligned | Không có tầng trội hoặc causal attribution; không chọn B từ test | v29b hoàn tất; C3 tái tính |

H1 numerical/structural và H2-G descriptive đã ghi riêng tại [H1](H1_REPORT.md), [H2](H2_REPORT.md); H2-G không đổi thành quality verdict. Không rerender reading copy chỉ vì wake; H3 hoàn tất với hai NULL không cung cấp quality replication; official test/F8 còn thiếu nên hồ sơ chưa ready. Các limitation selection TRAIN, nhãn tự động, pseudo-reference, metric không thay người nghe và CI pointwise giữ nguyên.

[Phương pháp bài A](PAPER_METHODS_v30.md) phân biệt input coverage, valid output/native clock và effect của toàn stopping policy; không dùng geometry thay quality evidence.

[Kết quả bài A](PAPER_RESULTS_v30.md) nối H1/H2-G/H3/H4/H5/H7 thành phần Results, giữ các kết quả âm cạnh gain và phân biệt quality với timing. H2-Q và localisation đã có aggregate đủ cohort; các report/receipt đã render giữ nguyên. Method B thuộc C2, baseline/harness thuộc C4 theo v32b.
