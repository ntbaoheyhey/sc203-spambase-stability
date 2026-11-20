# C3-v33 learning index

C3 performs the research directly while Antigravity is unavailable. Each item records primary sources, implementation and concrete application under learn/.

D.2: `learn/D2_latents.md`. D.3: `learn/D3_harness.md`; intake source giữ nguyên bytes, numerical validation còn mở.

## DEV_FIT32 và matched-PQ ngày 21/11

Cùng một mẫu nguồn phải xác định lại vị trí giao PQ. Giữ cố định đoạn nội suy quan sát được có thể đếm nhầm một giao ở đoạn bên cạnh thành draw ngoài miền. Trên bốn nguồn E2, w=1 có đủ 10.000 giao khi dựng lại mọi đoạn. W=0,50 và 0,75 vẫn có draw nằm ngoài cả đường. Báo hai loại khoảng riêng và giữ số draw không xác định. [Kết quả K4](../../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

Công suất để vượt riêng một biên PQ và công suất để đồng thời vượt blend, DFT0 và các safeguard khác là hai câu hỏi. Cận dưới của err(X) − err(S) quyết định biên NI riêng cho mỗi thuộc tính ở đúng mask loại đơn. E0 lấy hợp các hàng trước khi cân đều nguồn. [Bốn biên NI](../../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv) · [Kịch bản power](../../../outputs/lanes/c3/devfit32_v34/matched_power.csv)

Tệp Parquet ở revision SonicMaster đã khóa mang đúng ID và ordinal theo shard metadata. Khi stage gate trên Kaggle, kiểm định danh và split của hàng trước khi đọc cột FLAC và chỉ giải mã C/X của các hàng đã chọn. Mỗi record giữ prompt, nhãn lỗi và hai waveform. [Staging 28 nguồn đầu](../../../outputs/lanes/c3/gate_v34/sc203-c3-v34-gate-stage-p000-r1/result.json)
