# Bố trí compute và lưu output v33

Chia job theo nguồn để giữ output nhỏ trên Kaggle và tránh chạy lại clip đã xong. Đây là ước tính metadata trước mọi số DEV_FIT, không phải GPU runtime đo được.

DEV_FIT C3 có 150 nguồn, 1.050 biến thể. Nếu common support là 1.320.960 frames stereo float32, một waveform khoảng 10,57 MB chưa tính header. Runner blend/M1 hiện xuất 12 waveform/cặp, nên toàn tập khoảng 133,2 GB; giữ trên Kaggle private. Không tải về Mac. Con số thay đổi theo support cuối C3.

Đề nghị shard cố định tối đa bốn nguồn (28 cặp): khoảng 3,55 GB waveform blend/M1, 38 shard cho toàn DEV_FIT. Không dựa vào giới hạn disk Kaggle chưa đọc lại; trước mỗi job dùng quota và dung lượng thực của session. Thứ tự nguồn theo manifest C3; giữ cả bảy biến thể cùng shard, ghi đủ expected pair IDs và hash trước submit. Endpoint X/S có thể alias cache sau khi C3 xác nhận scorer hỗ trợ; hiện giữ output riêng để không ngầm đổi interface.

POST một output/cặp; D3 giữ native stems, SM5 stems và hai mix để chẩn đoán, do đó shard tối đa một nguồn lúc đầu. D3 chỉ panel vocal đã pin (84 nguồn theo metadata C3); thời gian/chi phí đo trên shard đầu, không ngoại suy thành kết quả đã chạy. Nếu triển khai toàn panel không kịp một tuần, báo C1 phương án trước khi thay coverage; không tự chọn clip tốt hoặc giảm n sau quality.

Inference có thể tiếp tục từ những shard đã COMPLETE: không resubmit ref tồn tại, không ghi đè output. Mỗi checkpoint training DFT0 phải gồm optimizer/scaler/RNG/sampler state theo code C2, resume cùng recipe. C4 chưa chạy train khi code/recipe/data chưa pin.

Private outputs cần được C1/C3 đọc qua viewer quyền tối thiểu do account_pool guard; không đổi IAM trực tiếp. Dùng dataset private cho artifact lớn lâu dài. RUNS.csv ghi worker wall time và GPU-giờ đo/không biết riêng; không đổi quota delta hay elapsed CLI thành GPU-giờ.

Đã dựng dev_fit_shards_v33.json từ hai metadata blob ở C3 commit6a6e384768, đối chiếu272 shard metadata: BLEND/M1 38, POST150, D3 84. Preparer kiểm từng source/row/label/prompt/vocal flag và giữ nguyên thứ tự; không mở waveform hoặc coi plan là delivery sẵn sàng.
