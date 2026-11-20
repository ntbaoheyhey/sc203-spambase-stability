# EXT v33 — nguồn và giới hạn sử dụng

MUSDB18-HQ version 1.0.0 đã được tải và kiểm checksum trên Kaggle; 58 nguồn EXT đã có crop sạch và vocal stem thật, phần còn lại đang tiếp tục. Chưa tạo lỗi. EXT chỉ chấm hệ thống đã khóa, không chọn cấu hình, ngân sách, checkpoint hoặc hyperparameter.

Nguồn chính thức: [Zenodo MUSDB18-HQ](https://zenodo.org/records/3338373), DOI 10.5281/zenodo.3338373. Archive `musdb18hq.zip`, MD5 công bố `12d4f2ecd55245a4688754dd76363103`. Dataset có stem thật; điều khoản là giáo dục/phi thương mại, một số bài có license riêng. Lưu attribution, tên bài và xuất xứ trong manifest; không tự suy quyền phát hành audio công khai hoặc demo. Bản nghiên cứu này giữ riêng tư. Đây là bản ghi điều khoản được kiểm, không xác nhận quyền cho một mục đích thương mại.

Chọn toàn bộ 100 bài ở thư mục train gốc, một crop 30 giây mỗi nguồn theo seed 20261120, trước metric/model outputs. Pin danh sách thành viên, offset, license và file hashes trên Kaggle trước tạo arm. Vocal stem thật dùng làm tham chiếu EXT, không trộn với pseudo-reference DEV_FIT. Kiểm trùng danh tính/audio với SonicMaster khi có thể; khác corpus chưa tự chứng minh mọi thành phần mô hình chưa từng thấy bài.

Code tạo lỗi: [AMAAI-Lab, dataset_scripts](https://github.com/AMAAI-Lab/SonicMaster/tree/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts), pin `ab32b2d456e461b6bbc188d666caf2eabefa2f31`, Apache-2.0. `degrade_final.py`, `deg_functions.py`, `compressor.py`, `prompt_functions.py` và bản chunk đã giữ nguyên bytes trong `outputs/lanes/c3/provenance/sonicmaster_degradation_sources_v33.json`. Thiếu asset microphone IR/real RIR, chưa đủ xác nhận 19 loại. Không suy A.4 đủ xác định các asset cụ thể. Thứ tự glob phải pin vì code chọn theo index.

MoisesDB là lựa chọn dự phòng với [CC BY-NC-SA 4.0](https://github.com/moises-ai/moises-db/blob/main/LICENSE); nếu dùng phải giữ attribution, thay đổi và điều kiện tương ứng. Chưa chọn bài, điền form, nhận dữ liệu hay đưa bất kỳ EXT vào training. C3 trực tiếp làm phần nghiên cứu này do Antigravity không sẵn có.

## 2026-11-20: tiếp tục clean staging sau checkpoint58

Archive22,656,664,047bytes đã khớp MD5 và SHA256baac80d0483c61d74b2e5f3be75fa557eec52898339e6aa45c1fa48833c5d21d. Jobr1 giữ58/100 nguồn rồi dừng ở assertion; chưa xác định assertion cụ thể. Nguyên nhân clip ngắn hơn30s là giả thuyết cần metadata từ job tiếp theo, không phải kết luận. Giữ nguyên58 record/file hashes. Trước mọi model/metric outcome, quy tắc eligibility được ghi rõ: chỉ nguồn có mixture/vocal stereo44.1kHz cùng chiều dài và đủ1,323,000frames mới lấy crop30s; nguồn ngắn hơn được liệt kê riêng, không pad/loop/thay nguồn. R2 ghi geometry/stage/title cho failure, tiếp tục qua nguồn thiếu độ dài và báo số eligible thật, có thể dưới100. Dataset vẫn chỉ dùng đánh giá sau freeze; không huấn luyện, không publish audio.

## 2026-11-20: asset identity recovered before degradation

Metadata POOL_TRAIN_20000 xác định duy nhất tên và thứ tự của20 microphone IR và12 real RIR; bằng chứng outputs/lanes/c3/provenance/ext_asset_names_from_train_v33.json. Đã tìm thấy tên file tương ứng cho12 RIR trong thư mục chính thức OpenAIR; một số tên TRAIN thêm tiền tố địa điểm. Đây mới là đối chiếu tên, chưa xác nhận byte tương đương hoặc phép tiền xử lý của tác giả. Directory hashes và URL được giữ trong openair_files_v33.json. Chưa dùng các asset khi license từng địa điểm và xử lý channel/rate chưa kiểm.

Dataset [POLIPHONE v1.0](https://zenodo.org/records/13903412) khai báo CC BY4.0 qua API Zenodo; archive25385529879bytes, MD5 49e576d241c57c0e4bcd6e6bf8fc0760. Điều khoản này tách biệt với [code extraction](https://github.com/polimi-ispl/POLIPHONE) chỉ cho nghiên cứu phi thương mại. Chưa chứng minh20 file NPY của SonicMaster là byte gốc trong archive hay sản phẩm extraction. Không thay tùy ý rồi gọi là tái lập đúng asset.

## 2026-11-20: đã lấy đủ 20 microphone IR gốc

Kaggle đã lấy đủ 20 member NPY của POLIPHONE, giữ nguyên bytes, thứ tự tên/index khớp metadata TRAIN. Kiểm độc lập package, commit, result và 20 record hashes đều qua; result SHA `8ec1994f084790a36e7c22e8a665470a070ba6025821124d10ad8df012f1e1c7`. Mỗi IR có 3.000 mẫu float64, file 24.128 bytes, không tiền xử lý. Tổng 482.560 bytes IR ở Kaggle; Mac chỉ nhận metadata. Worker không gọi model, metric hay tạo lỗi.

Integrity chỉ gồm CRC32 của member ZIP và SHA256 từng file sau lấy; HTTP range tải 6.687.757 bytes gồm directory. Không tuyên bố kiểm MD5 toàn archive. Hash asset gốc của SonicMaster và quy tắc resampling/channel vẫn chưa có, nên đây là bộ IR có nguồn và license xác định, chưa là bằng chứng tương đương byte với dữ liệu tác giả. Receipt: `outputs/lanes/c3/provenance/c3-v33-ext-mic-ir-r1_verified.json`.
