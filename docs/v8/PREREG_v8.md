# Tiền đăng ký SC203 v8-AUTO

Khóa trước mọi GPU v8 và trước mọi metric mới trên cohort R2. Dữ liệu đã biết: F1 v7b (0/48 điểm đủ điều kiện), chi phí 23.693539570463336 T4-giờ, bảng bài gốc trong REPRO_MATRIX. Không dùng kết quả R2 để thay ngưỡng hoặc cấu hình.

## H — giới hạn vận hành

Áp dụng H1–H9 của yêu cầu nguyên văn đã lưu. Riêng H1 được người dùng thay bằng trần toàn phase 60 T4-giờ, dự phòng 2, gate 58; receipt `outputs/v8_20261107T051659Z/cap-amendment.json`. Trước mọi GPU đọc ledger, dự toán thêm 25% và tính tất cả session đã cấp GPU, gồm lỗi/retry. Không vượt gate 58. R2 vẫn có giới hạn riêng 7. Shard tối đa 2 giờ wall, timeout có export reserve, resume chỉ từ receipt đã kiểm. STOP trước mọi giai đoạn/shard và giữa các clip. Không thay output/baseline/lock cũ. Registry append-only; mọi output mới trong thư mục v8 đã khóa. Không tự train ngoài E. Không chia sẻ/publish/merge; chỉ nhánh research-v5-panel và draft PR #4.

## A — cohort và ngân sách R2

Official test 7000 clip/1000 nguồn. Dự toán full test 101.8056 T4-giờ, vượt 7. Lấy mẫu phân tầng lớn nhất theo cost model: 474 clip từ 474 nguồn, đủ 19 thuộc tính, ít nhất 14 nguồn/thuộc tính (tối thiểu yêu cầu 8). Mẫu mang nhãn **tái lập một phần**. Chọn bằng SHA256 với seed 8203: cấp tối thiểu 8 nguồn/thuộc tính theo độ hiếm, sau đó fill thứ tự hash, một biến thể/nguồn. Không lọc bằng score hoặc thuận tiện dữ liệu đã tải. Manifest, số đếm và công thức ở selection.json/r2-projection.json; 475 clip dự toán vượt 7. Hai shard 237 clip, 20 giây/clip, 300 giây setup/shard, charge cả hai T4, margin 25%. 20 giây là 13.618 đo ở B1 + 6.382 headroom cho original CLAP/thuộc tính; phải đối chiếu throughput thực sau shard đầu. Mọi clip/metric còn thiếu được báo thiếu, không tự bỏ clip hoặc đổi cohort khi lỗi.

## B — cấu hình và metric

Euler 10, guidance 1, seed 0, original prompt, segment 30 s, không audio condition cho snippet. Dùng model/VAE/T5 và adapter frozen đã kiểm ở v5; không lặp generation seed. B0 và ba repeat B2 đã cho hash bất biến trên validation; không khẳng định đã kiểm tất định riêng cho từng clip R2.

Baseline + copy-input + target; lưu waveform baseline và roundtrip VAE như artifact chẩn đoán nhưng không chạy thêm cấu hình. Paired metric v5: mel-SSIM, MR-STFT, LSD, SI-SDR, cùng FAD v5 và Audiobox PQ. Thêm đúng KL upstream (normalize mean log-mel theo bin), đủ 19 metric thuộc tính theo code upstream/A.5, và FAD upstream/default CLAP riêng biệt. FAD original dùng HTSAT-tiny `630k-audioset-best.pt`, repo revision `b3708341862f581175dba5c356a4ebf74a9b6651`, SHA256 `8053c9775516af2f4902e1e8281e356cc1bf7a85e8b761908170767b77c3f037`, laion-clap 1.1.7. Dùng mono48k/int16 quantization và rand_trunc của filelist; seed crop = 32 bit đầu SHA256([8203,clip-id]); cùng seed giữa các role. Target được crop với cùng seed; report deviation RNG so bài. Lưu embeddings cho cả hai FAD. Dùng covariance ddof=1, định nghĩa PSD float64 đã pin; đối chiếu công thức scipy.sqrtm độc lập. File-list compatibility qua FLAC PCM16 chỉ là analysis diagnostic nếu cần, không lặng lẽ thay waveform chính.

## C — tiêu chí tái lập khóa trước

Đơn vị phán chính: bảng 1 snippet (10 thuộc tính), bảng 2 snippet (9 thuộc tính), bảng 3 snippet (FAD original/KL/SSIM/PQ trong single, multi và all). So hai phương án SonicMaster và input; không suy rộng sang các baseline chưa chạy. Mỗi ô hợp lệ: sai lệch tuyệt đối ≤ 20% |số bài| + 0.5 đơn vị chữ số cuối được in. Với clip/KL áp đúng hệ số ×1000. CI percentile 95%, 10000 bootstrap nguồn, seed 9203; CI là mô tả độ bất định chứ không dùng nới dung sai. FAD tái tính từ embedding cho từng mẫu bootstrap.

Mức gốc “khớp” khi tất cả ô input/baseline trong bảng đạt dung sai. Nếu không, “khớp định tính” khi dấu baseline−input của tất cả metric/subgroup cùng dấu bài; tie tuyệt đối ≤1e-12 chỉ khớp tie của bài. Còn lại “không khớp”. Báo số ô đạt và vector dấu, tránh che khuất trade-off. Thiếu capability/metric/nhóm → “chưa đủ dữ liệu để phán bảng”, không tự gán khớp hoặc không khớp. Protocol deviation hạ mức “khớp” xuống “khớp định tính”; mức “khớp định tính” ghi rõ chỉ khớp xu hướng và không hạ thêm vì deviation đã giải thích, mức “không khớp” giữ nguyên. Đây là hạ tối đa một mức như yêu cầu C. Full song, piano, ablation chưa chạy được đánh dấu riêng và không có số giả.

## D — rubric scale-up

Năm tiêu chí, 0–3 điểm mỗi tiêu chí: (1) độ mới đã xác minh, (2) bằng chứng F1/R2 ủng hộ, (3) khả thi trong ngân sách còn lại, (4) đáp ứng TA, (5) rủi ro thấp. 0 = chưa có/không khả thi/rủi ro không kiểm soát; 1 = yếu hoặc phụ thuộc chưa giải quyết; 2 = có bằng chứng nhưng còn giới hạn; 3 = mạnh, nguồn trực tiếp và kiểm tra phù hợp. Điểm tối đa 15. Hòa ưu tiên rủi ro thấp, rồi ít GPU, rồi mã S tăng dần. Không tự công nhận novelty chỉ từ việc chưa tìm được bài.

## E — phạm vi scale-up được phép

Nếu F không kích hoạt: chọn điểm cao nhất, chỉ thực hiện phần không train: oracle-blend alpha {0,0.25,0.5,0.75,1,1.25} trên toàn cohort đã tái lập và kiểm, mâu thuẫn metric, Spearman giữa các metric theo nguồn (FAD là metric tập nên N/A), phân nhóm 19 thuộc tính và mức suy giảm theo số degradation 1/2/3 cùng cờ hidden_clipping trong metadata. Không lấy LSD hoặc metric đang đánh giá làm định nghĩa severity. Oracle dùng target chỉ để lập cận trên; không chọn config deploy hoặc claim tổng quát.

Oracle chính chọn alpha tối đa mel-SSIM từng nguồn, hòa chọn alpha nhỏ; báo oracle riêng cho mỗi metric theo nguồn và best-global alpha cho FAD. Learned metric trên blend phải có dự toán trước submit; nếu vượt H1 thì ghi blocker phần ấy, tiếp tục analysis không GPU. Gói nghe thử 24 clip, stratify 5 nhóm, single/multi và hidden_clipping; chọn hash seed 8204, không chọn theo chất lượng. Hoán vị baseline/input/target/oracle; khóa đáp án tách khỏi thư mục người nghe. Chỉ tạo file, không tự nghe/thu người/gửi.

Training là future work trừ khi đủ cả ba điều kiện: dự toán toàn bộ trong H1, pilot ≤1 T4-giờ chứng minh memory/time/loss giảm, và train/val/heldout disjoint cùng rule chọn đã khóa trước. R2 không dùng để chọn mô hình train.

## F — dừng scale-up theo kết quả

Nếu ít nhất 50% trong ba bảng snippet chính kết luận “không khớp” và nguyên nhân còn chưa giải thích bằng bằng chứng: không chạy E; phân tích dữ liệu đã có, ưu tiên CPU, viết báo cáo. Bảng chưa đủ dữ liệu không đếm thành thất bại, nhưng không cho phép khẳng định reproduction hoàn tất. Mọi giả thuyết không được kiểm gọi là giả định. Không cấp GPU mới chỉ để thử cho tới khi khớp bài.

## Kiểm độc lập và audit

Sau R2/R4, chọn ngẫu nhiên không hoàn lại ceil(5% số clip) bằng seed 8205/8206, kiểm tất cả hash waveform và tính lại các scalar metric của các clip này bằng CPU với đường tính riêng. Attribute/KL/SSIM đối chiếu hàm upstream nạp qua AST với implementation v8; MR-STFT/LSD/SI-SDR dùng đường CPU độc lập. Sai số tuyệt đối paired/attribute/KL/SSIM ≤1e-7 (kể cả sau scale report); PQ/embedding CPU-vs-GPU abs ≤1e-4 do FP32 hardware; FAD giữa hai công thức float64 ≤1e-7. Không thay tolerance khi thấy số; sai thì giữ mismatch receipt, chưa công nhận giai đoạn, không dùng kết quả làm quyết định. Learned model CPU replay dùng weights/version đã pin; thiếu môi trường là blocker, hash/aggregate check không thay thế replay.

R1/R3 không tạo metric mới nên kiểm lại ≥5% ô trích số/score bằng nguồn khác hoặc đường đọc độc lập; ghi N/A waveform mới, liên kết hash bằng chứng cũ. Sau mỗi stage ghi checkpoint, ledger, quyết định, năm dòng tự phản biện. Trạng thái kết thúc chỉ khi đủ bằng chứng R1–R4 hoặc phần bị chặn được nêu trung thực theo H9; không chạy thí nghiệm ngoài danh sách.
