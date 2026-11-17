# K6 — input/self-reference sau oracle gate

17/11/2026; chi tiết triển khai trước khi có aggregate oracle hoặc metric input/self. Giữ cohort64, pilot16, arms/guidance và margins trong `K6.md`. Chỉ tạo package GPU khi oracle aggregate đủ16/hash verified ghi `RUN_INPUT_SELF_REF_PILOT`; nếu KILL không chạy nhánh này.

Tái dùng nguyên FLOAT `zero_g1` từ oracle job làm pass1 cho self-ref và comparator, giữ `zero_g2` làm diagnostic. Mỗi nguồn chạy đúng bốn arms mới input_g1/input_g2/self_g1/self_g2. Input lấy X đầu10s; self lấy saved zero_g1 đầu10s; hook/engine/model/config giữ nguyên. Không đọc C để tạo reference. Scorer vẫn dùng C làm đích như mọi phép đánh giá. Hai GPU kiểm None-hook bằng saved zero_g1 trên nguồn đầu của mình, bitwise identity và restore method; barrier trước bốn arms mới. Identity overhead riêng, không gọi là rerun pilot.

Runtime self-ref gồm thời gian pass1 đã đo ở oracle job, reference encode, pass2 và export; không trừ pass1 vì đã có artifact. Model load/identity và chi phí job thật ghi riêng. Lưu provenance waveform SHA và parent run_id của pass1. Registry chỉ thêm bốn arms mới và hai identity probes; zero/oracle đã DONE không submit lại.

Khóa lựa chọn trước số liệu: trên first8 chọn trong input_g1/input_g2/self_g1/self_g2 bằng ΔViSQOL raw whole, tie ΔPQ, tie thứ tự vừa liệt kê (input và guidance1 ưu tiên khi bằng). Báo thêm guidance tốt nhất của riêng self theo cùng rule. Trên second8, nếu cả hai primary của arm đã chọn≤0 thì KILL nhánh chọn; không đổi sang arm khác dựa trên second8. Self-ref có KILL riêng theo guidance self đã chọn nếu cả hai primary≤0. Thiếu bất kỳ primary/source cần thiết → INCONCLUSIVE, không scale. Oracle chỉ là headroom, không đưa vào lựa chọn deployable.

Nếu arm đã chọn có ít nhất một primary point>0 trên second8, scale48 nguồn còn lại và giữ nguyên arm/guidance. Tổng64 báo mô tả; phép xác nhận cuối dùng56 nguồn ngoài first8 dùng chọn variant, cùng source-bootstrap10000/seed20261117 và whole non-inferiority. Raw quyết định, aligned chỉ sensitivity. Đây là triển khai tách selection/confirmation theo REQUEST §5.1, giống K2/K3/K5. Chưa có WIN hay package scale K6 tại thời điểm viết.
