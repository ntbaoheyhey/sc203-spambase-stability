# Interface C4 → C3 cho baseline D1

Runner sinh waveform và provenance; C3 chấm mọi arm. Code không mở clean reference và không gọi metric. Chưa có DEV_FIT input nên chưa thực thi khoa học.

`v33_fit_worker.py` nhận `spec.input_manifest` schema `sc203-c4-fit-input-v1`, là bản chuyển định dạng của C4 từ hợp đồng dữ liệu C3 đã pin. Các trường gồm study=v33, data_owner=C3, official_split=train, split=DEV_FIT, c3_commit, c3_contract_sha256, cohort_sha256, harness_commit, sm5_commit; `waveform` có sample_rate, channels, input_frames=1323000, frames=1320960, export=FLOAT, confirmed_by. `rows` chứa pair_id, source_id, degradations, prompt, seed và `inputs.X/S/V` với path tương đối mount, SHA256, frames, sample_rate, channels, subtype. Việc điền `confirmed_by=C3` chỉ hợp lệ sau khi C3 xác nhận trong inbox; không tự coi metadata là chứng nhận.

C3-027 đã xác nhận S PCM16 làm endpoint, S_FLOAT chỉ internal parity, Cv FLOAT và output baseline FLOAT. Runtime kiểm subtype thật, không chỉ nhãn manifest. Runner kiểm shape/hash/finite, lấy đúng common prefix đã pin, không rút support theo file ngắn nhất. BLEND_00 là S, BLEND_10 là X; mỗi cặp còn chín blend và M1. Output từng file có SHA/frames/peak, record từng cặp có input pins và fit record. Peak >1 được giữ trong FLOAT, không normalize. C3 dùng cùng metric transport cho mọi arm và báo ảnh hưởng export SM5 gốc.

DFT0 dùng `validate_budget`: so cùng fields của C2 recipe, bắt thay đổi latent/POOL_TRAIN/lr/loss/batch/checkpoint dù steps giống. Kết quả chỉ xác minh metadata; C2 còn phải kiểm runtime không phụ thuộc X khi latent/prompt cố định. C2-033 đã sửa cùng lr1e-4 trước outcome; vẫn cần code pin và full E2 recipe, chưa có checkpoint.

Synthetic controls trên Kaggle bảo vệ phép cộng/endpoint/pha, lỗi shape/nonfinite, FLOAT transport, route M1 và fit gain cố định, thay đúng vocal(S), cách ly split và recipe fairness. AST trên Mac không được báo là numerical test pass.

Giữ scalar/evaluator cũ ở commit bàn giao `20bc5814a7ea85a00acca99336fafef15caab7aa`. Không chỉnh code eval; mọi thiếu metric v33 gửi C3. Mọi package khoa học phải khớp C3 manifest thực; các fixture có source_id=synthetic chỉ dùng unit controls, không đưa vào DEV_FIT.

Precision nằm trong sm5_precision: dtype=float32, autocast=false, matmul_allow_tf32=true, cudnn_allow_tf32=true, c1_ack_message và c3_ack_message. Authority là B.1 cấu hình tác giả, C1 ACK C4-023 theo canonical C3, contract C3 241fd9c2ed và C3-027/032; C4-033 rút diễn giải false/false trước mọi run khoa học. v33_sm5_observer compile nguyên AST tác giả, ghi executed_ast_unchanged=true, overrides={} cùng upstream/effective hashes. Không điền ACK giả. Hàm override cũ chỉ giữ làm evidence, không được validator nhận như recipe. Synthetic fixture không là authority science.

POST/D3 nhận full1323000, giữ context và chunk cuối, rồi chỉ crop output để chấm prefix1320960. D3 SM5-stem output vẫn PCM16 theo exporter tác giả; mix xuất FLOAT. SM5 giữ author precision true/true đã pin; POST và separator ghi cờ runtime thực theo smoke recipe, không tự áp override mới. Historical smoke và observer cũ giữ nguyên.
