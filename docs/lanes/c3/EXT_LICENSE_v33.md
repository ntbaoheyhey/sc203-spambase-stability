# EXT v33 — nguồn và giới hạn sử dụng

Chọn MUSDB18-HQ version 1.0.0 làm nguồn dự kiến cho 100 nguồn EXT; chưa tải audio hoặc tạo lỗi. EXT chỉ chấm hệ thống đã khóa, không chọn cấu hình, ngân sách, checkpoint hoặc hyperparameter.

Nguồn chính thức: [Zenodo MUSDB18-HQ](https://zenodo.org/records/3338373), DOI 10.5281/zenodo.3338373. Archive `musdb18hq.zip`, MD5 công bố `12d4f2ecd55245a4688754dd76363103`. Dataset có stem thật; điều khoản là giáo dục/phi thương mại, một số bài có license riêng. Lưu attribution, tên bài và xuất xứ trong manifest; không tự suy quyền phát hành audio công khai hoặc demo. Bản nghiên cứu này giữ riêng tư. Đây là bản ghi điều khoản được kiểm, không xác nhận quyền cho một mục đích thương mại.

Chọn toàn bộ 100 bài ở thư mục train gốc, một crop 30 giây mỗi nguồn theo seed 20261120, trước metric/model outputs. Pin danh sách thành viên, offset, license và file hashes trên Kaggle trước tạo arm. Vocal stem thật dùng làm tham chiếu EXT, không trộn với pseudo-reference DEV_FIT. Kiểm trùng danh tính/audio với SonicMaster khi có thể; khác corpus chưa tự chứng minh mọi thành phần mô hình chưa từng thấy bài.

Code tạo lỗi: [AMAAI-Lab, dataset_scripts](https://github.com/AMAAI-Lab/SonicMaster/tree/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts), pin `ab32b2d456e461b6bbc188d666caf2eabefa2f31`, Apache-2.0. `degrade_final.py`, `deg_functions.py`, `compressor.py`, `prompt_functions.py` và bản chunk đã giữ nguyên bytes trong `outputs/lanes/c3/provenance/sonicmaster_degradation_sources_v33.json`. Thiếu asset microphone IR/real RIR, chưa đủ xác nhận 19 loại. Không suy A.4 đủ xác định các asset cụ thể. Thứ tự glob phải pin vì code chọn theo index.

MoisesDB là lựa chọn dự phòng với [CC BY-NC-SA 4.0](https://github.com/moises-ai/moises-db/blob/main/LICENSE); nếu dùng phải giữ attribution, thay đổi và điều kiện tương ứng. Chưa chọn bài, điền form, nhận dữ liệu hay đưa bất kỳ EXT vào training. C3 trực tiếp làm phần nghiên cứu này do Antigravity không sẵn có.

## 2026-11-20: tiếp tục clean staging sau checkpoint58

Archive22,656,664,047bytes đã khớp MD5 và SHA256baac80d0483c61d74b2e5f3be75fa557eec52898339e6aa45c1fa48833c5d21d. Jobr1 giữ58/100 nguồn rồi dừng ở assertion; chưa xác định assertion cụ thể. Nguyên nhân clip ngắn hơn30s là giả thuyết cần metadata từ job tiếp theo, không phải kết luận. Giữ nguyên58 record/file hashes. Trước mọi model/metric outcome, quy tắc eligibility được ghi rõ: chỉ nguồn có mixture/vocal stereo44.1kHz cùng chiều dài và đủ1,323,000frames mới lấy crop30s; nguồn ngắn hơn được liệt kê riêng, không pad/loop/thay nguồn. R2 ghi geometry/stage/title cho failure, tiếp tục qua nguồn thiếu độ dài và báo số eligible thật, có thể dưới100. Dataset vẫn chỉ dùng đánh giá sau freeze; không huấn luyện, không publish audio.
