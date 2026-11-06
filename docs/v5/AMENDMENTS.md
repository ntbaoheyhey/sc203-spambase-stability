# Điều chỉnh quy trình SC203 v5

## A1 — tiếp tục liên tục và khôi phục sau gián đoạn

Ngày 2026-11-06, sau khi xem kết quả B0 và CP1, người dùng làm rõ yêu cầu làm việc liên tục vì họ có thể ít theo dõi chat. Lịch hằng giờ được dùng để khôi phục công việc nếu phiên bị ngắt do nguyên nhân khách quan.

Chỉ dẫn mới này thay thế yêu cầu đợi câu duyệt thủ công tại CP1, CP2 và CP3. Agent ghi kết quả và bằng chứng kiểm chứng của mỗi checkpoint vào `docs/v5/CHECKPOINTS.md`, sau đó tiếp tục bước kế tiếp trong phạm vi đã được giao. CP1 đã hoàn tất và kiểm chứng ở commit `d9f6fe4`. B1 được bắt đầu theo chỉ dẫn mới.

Tiền đăng ký khoa học được tham chiếu bằng SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`. Các lựa chọn cấu hình vẫn chỉ dùng validation. Held-out được chấm sau khi khóa cấu hình ở CP3. Trần 12 T4-giờ, điều kiện dữ liệu disjoint và quy tắc báo thiếu capability tiếp tục áp dụng. Khi cần thay đổi thiết kế khoa học hoặc vượt ngân sách, agent ghi blocker và cần quyết định của người dùng.

Lịch `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được cập nhật để gửi yêu cầu tiếp tục làm việc vào đúng chat mỗi giờ. Mỗi lượt khôi phục kiểm tra tiến trình và receipt trước khi chạy, tiếp tục từ trạng thái đã lưu và tuân theo chỉ dẫn mới nhất của người dùng.

## A2 — môi trường metric B1 và kiểm tương thích

Ngày 2026-11-06, trước khi chấm metric B1, chuẩn bị wheelhouse Linux trên Kaggle CPU riêng tư. B1 ghim LAION CLAP 1.1.7 và Audiobox Aesthetics 0.0.4. Phụ thuộc của Audiobox yêu cầu safetensors 0.5.3, nên môi trường B1 dùng phiên bản này thay cho 0.4.5 ở B0. Torch 2.8.0+cu126, NumPy 1.26.4, SciPy 1.14.1, librosa 0.11.0 và scikit-image 0.25.2 được ghim như B0. Hash mọi wheel, checkpoint và tokenizer được khóa trước khi chấm. B1 phải đối chiếu bit-exact waveform baseline trên 32 nguồn trùng với B0 để kiểm ảnh hưởng của môi trường.

Đo thời gian CUDA của các lần gọi transformer trong inference baseline B1 bằng event hooks để dự toán B2. Mọi dự toán phải nêu giả định về scaling, thiết bị và phần chi phí chưa tính. Đường tính waveform tiếp tục dùng adapter frozen đã khóa.

## A3 — trần ngân sách 30 T4-giờ

Ngày 2026-11-06, sau khi nhận bảng CP2 và dự toán B2, người dùng chọn rõ “Giữ 48 điểm × 64 nguồn, nâng trần phase lên 30 T4-giờ”. Trần mới áp dụng cho toàn phase B0–B3, gồm 1.577687185 T4-giờ đã hạch toán đến B1. Thiết kế 48 điểm duy nhất, ba lượt lặp, cohort validation 64 nguồn và held-out 128 nguồn tiếp tục dùng các khóa đã đăng ký. Các ngưỡng khoa học theo SHA256 tiền đăng ký gốc.

Mỗi shard tối đa hai giờ wall. Agent tự theo dõi quota thực, tiếp tục qua thời điểm reset nếu cần và thực hiện các bước đã được cho phép. Giữ hard cap tổng 30 T4-giờ và reserve cho B3 khi dự toán bằng timing mới.

## A4 — preflight triển khai B2 trước sweep

Ngày 2026-11-06, sau B1 và trước khi xem metric của điểm sweep B2, triển khai đường inference cấu hình được từ upstream frozen. Giữ T5 FP32 cho cả nhánh classifier-free guidance, VAE FP32 và transformer autocast FP16. Quy tắc prompt và segment theo tiền đăng ký.

Preflight kiểm solver Euler/rk4, guidance, prompt, segment và shape trên các nguồn validation đã khóa. So waveform/hash của đường có cache với đường cùng cấu hình chạy mới, đồng thời đối chiếu baseline 30 giây với adapter lịch sử. Cache chỉ giữ latent VAE và kết quả text encoding xác định bởi input/prompt, model và recipe. Bỏ các phép tính auxiliary roundtrip/prompt-embedding khi caller chỉ dùng waveform. Chỉ dùng đường tối ưu sau khi kiểm tương đương output đạt. Mỗi baseline repeat B2 chạy lại adapter đầy đủ để đo nhiễu pipeline.

RTF của các cấu hình sweep ghi timing inference sau khi chuẩn bị cache. Chi phí chuẩn bị cache và metric được ghi riêng, cùng chi phí toàn session trong ledger. Cấu hình baseline trong sweep cũng chạy đường tối ưu và đối chiếu hash với B1 trên mọi nguồn. Baseline repeat được ghi timing pipeline đầy đủ. Quy tắc chọn cấu hình dùng RTF inference của 48 điểm duy nhất.

## A5 — trần toàn phase 36 T4-giờ

Ngày 2026-11-06, sau khi nhận dự toán sau warmup, người dùng chọn rõ “Nâng trần lên 36 T4-giờ, dự toán lại B3 sau khi chọn cấu hình”. Trần toàn phase B0–B3 là 36 T4-giờ, bao gồm 2.333165972 T4-giờ đã hạch toán cho B0, B1 và hai phiên preflight. Dự phòng B3 ban đầu là ba T4-giờ. Sau khi khóa cấu hình tại CP3, phải tính lại chi phí baseline và các cấu hình được chọn trên 128 nguồn, ba seed, rồi đối chiếu với ngân sách thực còn lại.

Tiếp tục thiết kế đã khóa gồm 48 cấu hình duy nhất, ba lượt baseline lặp và 64 nguồn validation. Mỗi shard tối đa hai giờ wall, tiếp tục từ carry đã kiểm chứng. Theo dõi quota tài khoản và reset theo A3. Các ngưỡng khoa học theo SHA256 tiền đăng ký gốc. Mọi chi phí thực tiếp tục được hạch toán và dự toán cập nhật giữa các shard.

## A6 — triển khai thống kê seed của FAD ở B3

Ngày 2026-11-06, trong lúc shard B2 đầu tiên đang chạy và trước khi chấm held-out, làm rõ cách triển khai quy tắc trung bình theo seed cho FAD. Tính FAD riêng trên 128 nguồn cho từng generation seed 203, 1203, 2203, rồi lấy trung bình ba giá trị. Mỗi lượt bootstrap dùng cùng chỉ số nguồn lấy lại cho cả ba seed và cả baseline/cấu hình so sánh. Mỗi FAD riêng dùng covariance mẫu ddof=1 theo recipe đã khóa. Cách tính này giữ toàn bộ embedding của một nguồn trong cùng đơn vị bootstrap và giữ ba lượt inference thật cho mỗi nguồn.

Bootstrap dùng dạng SVD tương đương của công thức Fréchet trên ma trận sample để giảm chi phí CPU, bao gồm cả hai ngưỡng cắt trị riêng và số chiều embedding trong tolerance của recipe đã khóa. Trước phân tích, đối chiếu với hàm covariance đã khóa với dung sai 1e-7. Đã chuẩn bị phép kiểm trên dữ liệu tổng hợp và embedding validation B1. Wilcoxon áp dụng cho metric theo nguồn, FAD dùng phân phối bootstrap null-centered hai phía, Holm gộp toàn bộ so sánh hợp lệ. Ngưỡng FAD tại B3 là max(0.01, 10% FAD baseline held-out), áp dụng cùng công thức tiền đăng ký.

Mã B3 yêu cầu khóa lựa chọn CP3 đã kiểm chứng và đủ 128 nguồn cùng ba seed trước khi cho chấm hoặc phân tích. Cấu hình B3 và chi phí dự toán được lập sau CP3. Mã chuẩn bị và kiểm thử local được ghi riêng với kết quả GPU thực nghiệm.

## A7 — tạm dừng theo yêu cầu người dùng

Ngày 2026-11-06 khoảng 08:20 UTC, người dùng yêu cầu “lưu handoff và tạm dừng”. Chỉ dẫn này tạm ngưng quy trình tiếp tục liên tục ở A1 cho tới khi người dùng yêu cầu tiếp tục. Lịch `sc203-v5-nh-c-ti-p-t-c-m-i-gi` ở trạng thái PAUSED.

Shard B2 đầu tiên đã gửi lúc 07:56:53 UTC được giữ tới timeout tối đa hai giờ để bảo toàn bằng chứng. Collector hiện có chỉ chờ kết thúc, tải output và hạch toán ngân sách. Việc kiểm kết quả, dự toán lại và gửi shard tiếp theo chờ chỉ dẫn tiếp tục. Khi khôi phục, đọc `docs/v5/HANDOFF.md` và đối chiếu receipt, tiến trình thực.

## A8 — tiếp tục sau handoff

Ngày 2026-11-06, người dùng yêu cầu “tiếp tục công việc nhé”. Quy trình liên tục ở A1 được khôi phục. Lịch dự phòng hằng giờ đã được xác nhận ACTIVE qua công cụ Automations. Collector của shard `sweep-a1` vẫn hoạt động khi kiểm lúc 09:29 UTC. Agent tiếp tục thu hồi, kiểm chứng và dự toán từ shard này trước lần gửi kế tiếp.

Trần toàn phase áp dụng theo A5 là 36 T4-giờ. Sau lựa chọn validation tại CP3, dự toán lại B3 theo cấu hình đã khóa. Chỉ dẫn này cho phép tiếp tục những bước đã đăng ký và kiểm chứng checkpoint tự động theo A1.

## A9 — tài khoản cá nhân qua API/SDK, dừng chia sẻ

Ngày 2026-11-06, người dùng bổ sung tài khoản `lquangnhtt`, sau đó yêu cầu dừng bước chia sẻ và áp dụng cách API/SDK trong ảnh, không dùng group trong ảnh. Chỉ dẫn mới thay thế phép cấp quyền xem private đã trả lời trước đó. Không thực hiện lời mời hoặc thay đổi quyền chia sẻ. Credential giữ riêng ngoài repo; trước mỗi tiến trình API, xác thực và đối chiếu username với tài khoản được chọn.

Các asset cần thiết được tạo thành bản private trong tài khoản cá nhân tương ứng, gồm model frozen, archive development, wheelhouse offline và carry đã kiểm. Mọi byte khoa học tiếp tục đối chiếu hash gốc. Bản đóng gói `.bin` phục vụ vận chuyển được giải nén và kiểm hash nội dung trước inference; không thay đổi inference hay metric. Notebook tạo bằng API thuộc tài khoản cá nhân, private, Internet tắt. Mã điều khiển từ chối source của tài khoản khác. Dataset được đọc lại owner, quyền private và danh mục file sau tạo; hash nội dung được kiểm tại local và bắt buộc kiểm lại trong GPU transport.

Quota theo từng tài khoản, còn ngân sách khoa học dùng chung một ledger toàn phase với trần 36 T4-giờ. Mỗi shard vẫn tối đa hai giờ wall, tuần tự từ carry đã kiểm; không chạy trùng inference. CP3 và B3 tiếp tục theo A1/A5. Receipt triển khai và kiểm tài khoản nằm dưới `outputs/v5_panel_20261106T025157Z/accounts/`.

## A10 — tạm dừng và lưu handoff ngày 07/11

Khoảng 06 giờ 40 Việt Nam ngày 07/11/2026, người dùng yêu cầu “dừng và lưu handoff”. Tạm dừng quy trình liên tục A1/A8 và lịch khôi phục hằng giờ cho tới khi có yêu cầu tiếp tục. Đã dừng các driver B2/B3 cùng helper và downloader a6, kiểm PID đã thoát, giữ tệp hoàn tất và partial để resume. Lịch đã xác nhận PAUSED qua công cụ Automations. Heartbeat cũ đã xếp hàng phải tuân theo yêu cầu dừng mới nhất.

B2 đã xác minh 2850/3264 clip. Carry a6 ghi đủ 3264, còn 414 clip chờ thu hồi đầy đủ và kiểm. Inventory local có 1980/2296 tệp, cùng 15 partial. Ledger đã chốt 21.646902677/36 T4-giờ, session a6 còn chờ collector hạch toán. CP3/B3 chờ tiếp tục. Snapshot tạm dừng ở `outputs/v5_panel_20261106T025157Z/pause-20261107T0640.json`, các bước khôi phục ở `docs/v5/HANDOFF.md`.
