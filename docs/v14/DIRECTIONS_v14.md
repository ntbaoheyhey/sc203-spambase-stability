# Hướng nghiên cứu v14

## Verified - Bằng chứng để chọn hướng

Tổng quan [32 nguồn, 22 nguồn gần đây](LIT_REVIEW_v14.md) đã có toàn văn và phạm vi đọc. Trên cùng 64 nguồn validation, 48 cấu hình inference không đạt gate; M3 pilot 150 trial chỉ tăng PQ 0,052395 so SonicMaster, thấp hơn ngưỡng 0,10. Chưa có R2, test độc lập hoặc kết quả nghe. Những con số này không chứng minh mô hình nói chung thất bại. Nguồn: `outputs/v12_20261107T142957Z/pilot-statistics.csv`, PREREG_v12 và gói F1 trong registry.

## Assumed - Sáu hướng cho vòng tiếp theo

Chi phí dưới đây là khoảng dự toán lập kế hoạch, chưa benchmark; không phải lệnh chạy hoặc ngân sách mới. Novelty được đối chiếu các nguồn đã mở, chưa phải xác nhận ưu tiên tuyệt đối. Cột cơ chế là giả thuyết cần bác bỏ được.

| Hướng | Câu hỏi / đóng góp và novelty đã đối chiếu | Bằng chứng và thí nghiệm tối thiểu | Chi phí dự kiến; rủi ro; venue |
|---|---|---|---|
| M4 - độ tin cậy đánh giá, **ưu tiên chính** | Khi nào metric thưởng copy-input dù output được người nghe thích hơn? Protocol hai trục, kiểm embedding, no-op và uncertainty. MusicPrefs [V14-02], Benchmarking Music [V14-11], Close [V14-16] đã làm metric validity; novelty khả dĩ là restoration có target, baseline không xử lý và lỗi thiết bị được kiểm, chưa chứng minh mới. | Hiện có bất đồng reference/PQ và FAD phụ thuộc embedding. Cần ít nhất hai mô hình, hai tập độc lập, một test nghe, phân tích theo suy giảm đã khóa; lặp lại kết luận trên tập thứ hai. Không tối ưu reward dùng để đánh giá. | 7-14 T4-h cho baseline; 4-12 CPU-h; 20-35 giờ người nghe + 12-24 giờ chuẩn bị. Rủi ro kết quả chỉ do cohort. ISMIR chính/ICASSP dự phòng; hạng chưa xác minh. |
| M3 - residual có kiểm soát, **ưu tiên dự phòng** | Chỉ sửa vùng thực sự hỏng, giữ vùng tốt. ARM scalar đã có prior art; cần gate theo thời gian/tần số có kiểm data consistency, không chỉ đổi tên blend. DDRM [V14-28], RESTORE [V14-09], PASE [V14-03] giới hạn novelty. | Scalar pilot chưa đạt. Chỉ mở sau R2 và oracle-band có headroom theo PREREG_v12; học trên train, chọn bằng val, test một lần. Bỏ gate, bỏ band, bỏ constraint và so copy/model; kiểm cả fidelity và PQ. | 7-12 T4-h, 4-16 CPU-h, 12-24 giờ người nghe. Rủi ro gate suy biến về copy hoặc chọn theo metric. ISMIR/ICASSP, hạng chưa xác minh. |
| M1 - adapter/LoRA | Adapter nhỏ sửa conditional latent để phục hồi đúng nội dung trong khi giữ prior cảm nhận. Miipher-2 [V14-08] có frozen encoder+adapter; LoRA tự thân không mới và speech không chứng minh music. | Chưa chạy. Kiểm gradient/VRAM trên train; thử đối chứng adapter tắt, full/low rank trong vòng mới; giữ dữ liệu tốt qua identity loss và vùng hỏng qua conditional loss; cần nghe để kiểm hallucination. | 12-24 T4-h, 4-12 CPU-h, 12-24 giờ người nghe. Khả năng vượt phần quota thực dùng còn lại; chưa có code tích hợp đáng tin. ICASSP; hạng chưa xác minh. |
| M2 - best-of-N có ràng buộc | Tạo ứng viên đa dạng và chọn reward đa trục dưới ràng buộc fidelity. SCORE [V14-01], Noise Trajectory [V14-18] và flow maps [V14-21] đã có reward/search; áp dụng nguyên dạng không mới. | Recipe SonicMaster hiện tại tất định, đổi seed không tạo lựa chọn. Cần vòng khóa mới chứng minh diversity trước bất cứ sweep; budget-matched baseline, reward ngoài tập đánh giá và counterexample metric gaming. | 14-28 T4-h, 2-8 CPU-h, 12-24 giờ người nghe. Rủi ro chi phí và gaming cao; tạm chưa làm. ICASSP, hạng chưa xác minh. |
| M5 - DSP sửa đúng loại suy giảm | Detector định tuyến EQ/declip/denoise với bypass; target-consistency đo được ở dải không hỏng. Diff-MST [V14-10], Diff2Mix [V14-07], Agentic Post-Production [V14-22] đã có điều khiển effect; novelty chỉ có nếu chứng minh tính bảo toàn trên restoration. | Cần ground truth loại suy giảm và đối chứng DSP chuẩn; holdout nguồn mới, identity-control và ablation detector/DSP. Hiện chưa có kết quả. Cơ chế kỳ vọng giảm méo ngoài vùng hỏng, xử lý artifact để tăng cảm nhận. | 2-6 T4-h, 6-20 CPU-h, 12-24 giờ người nghe. Detector sai hoặc artifact nằm nhiều dải; DAFx/ISMIR, hạng chưa xác minh. |
| M6 - consistency / distillation | Rút số bước nhưng giữ frontier hai trục. Consistency Models [V14-29] là prior art mạnh; chỉ giảm steps không là đóng góp. | Chưa có student. Cần teacher đủ tốt, đối chứng equal-compute và robustness ngoài miền. Cơ chế có thể chỉ tiết kiệm chi phí, **không có căn cứ hiện tại để kỳ vọng tăng cả hai trục**. | 20-40 T4-h, 4-12 CPU-h, 12-24 giờ người nghe. Không phù hợp budget còn lại; chưa làm. ICML/ICLR hạng A* theo khảo sát v11, chưa đủ độ chín. |

M4 không phải phương pháp tạo audio nên không thể tự nâng fidelity/PQ; đóng góp của nó là kiểm tính hợp lệ của lời khẳng định cải thiện. Hai trục ở M1/M2/M3/M5 là giả thuyết, không được đổi gate khóa để biến chúng thành kết quả dương.

## Rubric 0-3, tổng 21

Thứ tự: hỗ trợ tài liệu; không trái dữ liệu; khả thi ngân sách; novelty; TA1-TA4; ít rủi ro; viết được trong 4-8 tuần. Điểm là đánh giá chủ quan của nhóm, không phải đo thực nghiệm. Mọi hướng chưa thử nhận điểm novelty thận trọng.

| Hướng | Tài liệu | Dữ liệu | Ngân sách | Novelty | TA | Ít rủi ro | Viết được | Tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|M4|3|3|3|1|3|2|3|18|
|M3|3|1|2|1|3|1|2|13|
|M5|2|1|3|1|2|1|2|12|
|M1|2|1|1|1|2|1|1|9|
|M2|2|0|1|1|2|0|1|7|
|M6|2|1|0|0|1|0|0|4|

Giữ M4 chính, M3 dự phòng theo khóa hiện tại. M5 chỉ là đề xuất vòng sau; không thay selection bằng rubric mới. Nguồn venue và giới hạn deadline ở [PAPER_ROADMAP](PAPER_ROADMAP.md).
