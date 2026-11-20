# Interface C4 → C3 cho baseline D1

Runner sinh waveform và provenance; C3 chấm mọi arm. Code không mở clean reference và không gọi metric. Chưa có DEV_FIT input nên chưa thực thi khoa học.

`v33_fit_worker.py` nhận `spec.input_manifest` schema `sc203-c4-fit-input-v1`, là bản chuyển định dạng của C4 từ hợp đồng dữ liệu C3 đã pin. Các trường gồm study=v33, data_owner=C3, official_split=train, split=DEV_FIT, c3_commit, c3_contract_sha256, cohort_sha256, harness_commit, sm5_commit; `waveform` có sample_rate, channels, frames, export, confirmed_by. `rows` chứa pair_id, source_id, degradations, prompt, seed và `inputs.X/S/V` với path tương đối mount, SHA256, frames, sample_rate, channels. Việc điền `confirmed_by=C3` chỉ hợp lệ sau khi C3 xác nhận trong inbox; không tự coi metadata là chứng nhận.

Common export FLOAT là đề nghị đã nêu trước số; C3 quyết trước run. Runner kiểm shape/hash/finite, lấy đúng common prefix đã pin, không rút support theo file ngắn nhất. BLEND_00 là S, BLEND_10 là X; mỗi cặp còn chín blend và M1. Output từng file có SHA/frames/peak, record từng cặp có input pins và fit record. Peak >1 được giữ trong FLOAT, không normalize. C3 dùng cùng metric transport cho mọi arm và báo ảnh hưởng export SM5 gốc.

DFT0 dùng `validate_budget`: so cùng fields của C2 recipe, bắt thay đổi latent/POOL_TRAIN/lr/loss/batch/checkpoint dù steps giống. Kết quả chỉ xác minh metadata; C2 còn phải kiểm runtime không phụ thuộc X khi latent/prompt cố định. Chưa có pin C2 nên chưa có recipe DFT0 hay checkpoint.

Synthetic controls trên Kaggle bảo vệ phép cộng/endpoint/pha, lỗi shape/nonfinite, FLOAT transport, route M1 và fit gain cố định, thay đúng vocal(S), cách ly split và recipe fairness. AST trên Mac không được báo là numerical test pass.

Giữ scalar/evaluator cũ ở commit bàn giao `20bc5814a7ea85a00acca99336fafef15caab7aa`. Không chỉnh code eval; mọi thiếu metric v33 gửi C3. Mọi package khoa học phải khớp C3 manifest thực; các fixture có source_id=synthetic chỉ dùng unit controls, không đưa vào DEV_FIT.
