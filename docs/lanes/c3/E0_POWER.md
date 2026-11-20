# E0 — chưa có đủ paired DEV_FIT endpoints

Chưa thể báo n thực nghiệm: latent/reference DEV_FIT và scorer đầy đủ đang chạy/chuẩn bị, chưa có contrast S–blend/M1/Cv đủ PQ. Không dùng POOL_TRAIN smoke hoặc các điểm C identity thay E0.

| Endpoint | Mục tiêu | n nguồn có cặp E0 hiện tại | n cần cho80% |
|---|---|---:|---|
| Mel-SSIM | detect+0,03 so với0 | 0 | Chưa ước lượng |
| Multi-Mel-SNR | detect+0,5dB so với0 | 0 | Chưa ước lượng |
| Audiobox PQ | NI margin−0,05, assumed true delta0 | 0 | Chưa ước lượng |

Khóa thiết kế tính trước số: trung bình variant đủ điều kiện trong nguồn, rồi trung bình nguồn; pair theo row/source/reference/scorer. Báo coverage và thiếu riêng từng arm/endpoint. Toàn bộ1050variant không phải1050nguồn độc lập; DEV_FIT có150nguồn. Bảng theo5group/19type và vocal phải có n nguồn/n variant, CI của SD và missingness; những type EQ chỉ có3anchor/source DEV_FIT không cho precision tốt chỉ vì nhiều biến thể.

Với source paired SD=s, bảng detect dùng ceil(((z(1−alpha)+z(0,8))*s/delta)^2), kèm kiểm noncentral-t và CI/sensitivity của s. Báo alpha một phía0,05 để mô tả; bản lập kế hoạch gate dùng0,0125/event và mức bảo thủ0,003125 cho bốn superiority claims. NI dùng distance tới null true_delta+0,05 và giả định rõ. Không gọi các bảng một endpoint là power cho toàn quy tắc GO.

C3-040 đã báo C1: G1 còn đòi mean>=effect target, nên tại true effect đúng target không thể giả định joint GO80% nhờ tăng n. Simulation toàn AND rule sẽ khóa vector true effects và covariance nguồn trước gate. Không thay khoa học để có n đẹp. Điểm matched-PQ phải nội suy lại trong từng bootstrap; actual matched diagnostic frozen alpha có CI conditional riêng. FAD resample cụm nguồn và tính lại functional. Không center một per-source FAD giả.

Seed20261120,10.000 shared source draws, percentile CI95. Chưa phân DEV_GATE thành bốn panel, chưa dùng POWER_RESERVE. C1 là người khóaG1 sau bảng E0; đây không phải authorization mở gate.
