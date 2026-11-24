# Điều chỉnh quy trình SC203 v5

## A14 — tiếp tục v8 từ handoff sau lỗi kết nối chat

Ngày 07/11/2026, người dùng yêu cầu “tiếp tục công việc từ handoff”. Yêu cầu này kết thúc tạm dừng A13 và tiếp tục phạm vi R1–R4 đã khóa theo A12. Chat trước đã gỡ STOP sau yêu cầu “tiếp tục” nhưng bị lỗi kết nối; downloader vẫn sống. Đã kiểm process, khóa và receipt trước khi nối, không khởi động trùng hoặc nâng ngân sách. Reconcile upload s1 bằng tài khoản đúng owner, private control và complete owner inventory; một recovery cùng ref giữ nguyên intent cũ. Chi tiết và hash tại `outputs/v8_20261107T051659Z/resume-current-session.json` và `docs/v8/HANDOFF.md`. Không bật driver B3 hoặc lịch cũ.

## A13 — tạm dừng v8-AUTO theo người dùng, 07/11/2026 05:58 UTC

Người dùng yêu cầu “lưu handoff và dừng”. Tạm ngưng mọi bước tự nối tới khi có chỉ thị tiếp tục. STOP đã tạo ở gốc worktree; driver, hai helper, uploader và downloader v8 đã kết thúc, kiểm PID không còn. Không gửi GPU v8; ledger giữ 23.693539570463336/60 T4-giờ, dự phòng 2. Có 305/474 receipt input. Upload dataset s1 bị ngắt trước response, phải reconcile cùng ref trước mọi upload lại; giữ nguyên dữ liệu, partial và intent. Handoff hiện hành: `docs/v8/HANDOFF.md`; receipt `outputs/v8_20261107T051659Z/pause-20261107T055812Z.json`. Các heartbeat và chỉ dẫn tự chạy trước đây không được gỡ STOP hoặc khôi phục công việc khi chưa có yêu cầu mới. Không bật lịch cũ.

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

## A11 — tiếp tục theo v7b với checkpoint thủ công F1, F2, F3

Ngày 07/11/2026, người dùng gửi yêu cầu SC203 v7b. Bắt đầu hoàn tất F1 trên nhánh `research-v5-panel` và draft PR #4. F1 gồm thu hồi/kiểm a6, hạch toán, importance, so sánh mọi cấu hình với baseline và copy-input, cùng phân tích hợp lệ metric trên validation. Kết thúc F1 phải ghi bằng chứng và dừng chờ “F1: OK”. Sau F1, F2 lập cổng quyết định và dự toán, rồi dừng chờ quyết định bằng văn bản. B3 chỉ được chạy khi nhóm trả lời “F2: OK — chạy B3”. F3 và nhánh nghe thử theo checkpoint mới. Các driver tự chuyển B3 của v5 thuộc quy trình cũ. Lịch khôi phục hiện PAUSED.

Người phê duyệt trần 36 T4-giờ là người dùng trong chính chat SC203, qua câu trả lời nguyên văn “Nâng trần lên 36 T4-giờ, dự toán lại B3 sau khi chọn cấu hình”. Câu trả lời có định danh mục hỏi `["request_user_input_async","call_a2888298e57f458fbff186db49a5cbdd",0]`, nhận ngày 06/11/2026. Context hiện có cung cấp định danh mục hỏi, chưa cung cấp message ID riêng hay tên cá nhân của người trả lời. A5 đã ghi quyết định này trước khi chạy sweep. Trần áp dụng chung cho toàn phase và mọi tài khoản, gồm chi phí kiểm chứng/retry.

V7b yêu cầu B3 một lượt mỗi cấu hình, bao gồm baseline, copy-input, phương án blend khóa trên validation và tối đa hai cấu hình được chọn. Bằng chứng seed bất biến hiện có áp dụng cho cấu hình B0 đã đo. Phạm vi tất định của các cấu hình khác được báo theo bằng chứng thực tế. Thiết kế B3 rút gọn và dự toán chi tiết sẽ khóa tại F2 trước khi chấm held-out.

Ngưỡng thực tiễn và quy tắc chọn cấu hình tiếp tục lấy từ PREREG_v5 đã khóa. Diễn giải importance ở F1 dùng biên độ so với ngưỡng thực tiễn theo v7b. Dữ liệu B0/B1 đã kiểm được tái dùng. Các phân tích bổ sung F1 và phép chấm blend trên 64 validation thuộc phạm vi v7b. Phép chạy Kaggle private dùng các quyền tài khoản đã được người dùng cho phép trong chat. File phương pháp `docs/v5/F1_METHOD_v7b.md` khóa các chi tiết triển khai trước khi tính phân tích bổ sung.


## A12 — v8-AUTO và trần phase 60 T4-giờ

Ngày 07/11/2026, yêu cầu SC203 v8-AUTO thay quy trình dừng F1/F2/F3 bằng tự chạy R1–R4 trong các quy tắc đã khóa. Việc gửi prompt là F1: OK. Không khởi động lại driver B3 v5/v7b; không bật lịch hằng giờ cũ. Bằng chứng nguyên văn ở `outputs/v8_20261107T051659Z/user-request.md`, SHA256 `2bc74edae5b90bfa2625658142aedff65f0c5f7afdad4a645128362eef49b3a4`.

Người dùng trả lời nguyên văn “Nâng trần toàn phase lên 60 T4-giờ, giữ 2 giờ dự phòng”, định danh mục hỏi `["request_user_input_async","call_9ea63751835c4c26b81cccab00f54cfd",0]`. Trần khoa học chung mọi tài khoản là 60; gate dự toán là 58; giữ 2 giờ dự phòng; margin 25% và giới hạn riêng R2 7 T4-giờ vẫn áp dụng. Ledger mở đầu v8 kế thừa 23.693539570463336 T4-giờ từ F1; receipt `outputs/v8_20261107T051659Z/cap-amendment.json`. Quota tài khoản là thông tin vận hành riêng, không cộng thêm vào trần.

Đọc `docs/v8/SESSION.json`, `docs/v8/HANDOFF.md`, `docs/v8/CHECKPOINTS.md`, `docs/v8/DECISIONS.md` và status/receipt hiện có để tiếp tục. Mọi dữ liệu mới ở `outputs/v8_20261107T051659Z/`; giữ nguyên baseline/lock/kết quả cũ. R1 đã khóa; R2 đang chuẩn bị input theo cohort 474 nguồn. Chưa chạy GPU v8 tại thời điểm amendment này. Chỉ chuyển bước theo các gate và kiểm độc lập của PREREG_v8; STOP và H9 tiếp tục có hiệu lực.
