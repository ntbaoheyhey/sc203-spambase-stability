# E3: chuyển dữ liệu native và DFT0 đối xứng

E3 phải giữ sampling native và checkpoint gốc của C2; việc đổi output trong transport không được làm đổi recipe khoa học.

Nguồn đã đọc: (1) C2 `scripts/lanes/c2/iad_sonic_worker.py` tại f1cb9334fef88612b663ec59b70c29e1c16e4e76, cho Namespace và thứ tự mechanics/bind/train; (2) C2 `src/lanes/c2/iad/train.py`, `chunked_data.py`, `checkpoint.py` tại dae668e5c6314fb41081e9305cefb302917c974b, cho native sampling, no-X và resume; (3) C3 release `train_prefix147_v33.json` tại76f472851afe396660902e5dc0397a653b55b1af cùng LATENT_CONTRACT_v33, cho selected COMPLETE147 và parent PARTIAL147/200; (4) C2 consumer147 privatev1/result04d02d75e31f80d071406552d8d7ed861ae50089526fe2634c6c88b6b5450256, đã C4 kiểm độc lập.

Áp dụng: chỉ z_hat cho DFT0; giữ source→variant→native window, không flatten các chunk thành nguồn mới, không dùng z_x. `main_sonic` hardcode iad-train nên C4 cần thin transport riêng, giữ nguyên module train và binder; kiểm Namespace trước GPU. Chỉ restore checkpoint DFT0 cùng recipe, optimizer/scaler/RNG/fixed probes; không coi smoke hoặc checkpoint IAD là warm start hợp lệ. Giữ nguyên parent metadata và toàn bộ147 identity/file hashes. Không có waveform hay tensor nào tải về Mac; controls và số liệu chạy trên Kaggle.
