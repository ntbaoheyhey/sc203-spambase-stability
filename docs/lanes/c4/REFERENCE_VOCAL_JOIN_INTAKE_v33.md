# Reference đã ghép được điểm main và vocal

C4 đã xác minh độc lập bảng ghép X/S/Cv gồm 84 hàng trên 28 cặp của bốn nguồn DEV_FIT. Mọi giá trị main và vocal giữ nguyên từ kết quả C3; đây là bổ sung coverage reference, chưa phải điểm full của IAD, DFT0 hoặc D3.

| Thành phần | Nguồn | Cặp | Hàng | CI95 |
|---|---:|---:|---:|---|
| Main X/S/Cv | 4 | 28 | 84 | Chưa có trong delivery từng hàng |
| Vocal X/S/Cv | 4 | 28 | 84 | Chưa có trong delivery từng hàng |
| Bảng ghép theo cùng identity | 4 | 28 | 84 | Không tự tạo CI hoặc tăng n |

C4 đọc lại private version 1, source và trạng thái COMPLETE của hai kernel; hash cả hai result và request, source tại submission, từng audio/reference pin và từng row đều khớp. Bảng ghép chỉ thay trường vocal bị thiếu bằng giá trị đã chấm, giữ original_main_vocal và provenance riêng cho hai thành phần. Không cộng 84+84 thành 168 quan sát độc lập.

Vocal là Multi-Mel-SNR trên pseudo-reference của cùng HTDemucs được pin: shifts 0, seed 20261118, segment 7.8 giây, FP32, TF32 false/false. Không coi đây là stem thật hoặc nhãn nghe. Recipe khác generator D3; kết quả reference này không là verdict của SEP_SM hoặc SEP_SM_V.

Giữ trạng thái MAIN_AND_VOCAL_JOINED_DISTRIBUTION_FAD_PENDING. Delivery lịch sử ghi MISSING_CLEAN_REFERENCE_EMBEDDINGS; bản bổ sung C3 `02b035a9cd` nay đã được C4 xác minh đủ clean CLAP bốn nguồn, xem CLEAN_CLAP_INTAKE_v33.md. Chưa có FAD hoặc CI; không sửa các giá trị hay provenance của bảng ghép gốc. C4 không tính lại thống kê, không đọc audio/tensor và không lưu embedding vectors. Raw alignment và gain_fit=false giữ nguyên. Không chọn alpha/w hoặc mở gate.

Pin C3: 75b972039aef167e921b1d7bb7c67442c2789db8. Main result eb5a058571c903109227de027f3d902540fe09bb4478292dabfe4908881ca628; vocal result 53f7e8833c965bed5c1b1f1c5cf25eecc9835701baed409267cbf1d7252bc072; joined rows SHA ed42e42728700a789819710c52af4dcd5db1907caff909cec16e35f67c1be49e.

Bằng chứng: outputs/lanes/c4/scores/v33_reference_full_vocal_join/{intake.json,join_result.json,rows.jsonl}. Bản reference main trước đó ở v33_reference_full_p001 được giữ nguyên. Script intake_v33_reference_join.py chỉ kiểm metadata và identity bindings; lỗi API429 ban đầu được khắc phục bằng đọc lại có giới hạn, không submit hoặc đổi source.
