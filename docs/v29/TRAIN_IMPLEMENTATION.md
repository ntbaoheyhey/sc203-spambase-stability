# Triển khai TRAIN v29 — khóa trước outcome separator

Đây là ánh xạ của `PREREG_LOCALISATION.md` vào package, không đổi cohort, screen, estimator hoặc gate. Chưa có separator outcome khi lập file. Chỉ TRAIN24; mọi waveform/model/screen trên Kaggle.

## Dữ liệu và assets đã kiểm

Stage `lquangnhtt/sc203-v29-train-stage-r1` COMPLETE. Bốn output metadata đã đối chiếu hash với manifest. `outputs/v29/provenance/separator_assets_observed.json` ghi lineage C/X của đủ 24 nguồn, SHA của result và assets. SCNet checksum quan sát trên Kaggle là `1bc0d1abb20bfdf966dcd07637bafd03e4bc13653d09ef18bc9b3e342eafe2aa`; không gọi là author checksum. Receipt này phải commit trước load checkpoint. Mel checkpoint trùng digest upstream đã pin. Chưa khẳng định strict-load tương thích cho đến runtime.

Code upstream giữ byte/Git-blob SHA trong `outputs/v29/provenance/separator_sources/source_index.json`. Đã đọc SCNet config/inference/utils/apply và MSST model/config/demix/inference. Config model SCNet-small của release wrapper có cùng các dimensions, STFT và band parameters với official config; chọn chính official inference segment 20 s, overlap 0,5, shifts 0 theo prereg, không dùng wrapper inference 11 s để thay thiết kế.

HTDemucs code MIT; weights chỉ dùng cho mục đích khoa học theo phát biểu tác giả đã lưu trong `outputs/v28/provenance/demucs_weights_permission.json`. Không suy weights là MIT. Chỉ dùng một pretrained `htdemucs` đã pin, không ensemble mới.

## Adapter và math flags

- Mỗi model một job, hai worker độc lập trên hai T4; mỗi worker chạy batch 1. Chia cùng 24 ID theo vị trí chẵn/lẻ để tận dụng hai GPU, không thay estimator hoặc số nguồn.
- FP32; seed 20261118, shifts 0, không TTA, TF32 tắt, cudnn benchmark tắt. HTDemucs segment đọc từ model đã pin. Normalization HTDemucs/SCNet theo mono mean/std và inverse sau native four outputs; std clamp tối thiểu 1e−8 chỉ để tránh chia 0.
- Mel dùng model/config đã pin, chunk 352800, step 176400, fade 35280, reflect border 176400; giữ tất cả offsets và boundary padding của hàm MSST `demix`. Batch 1 và AMP tắt theo prereg. Config không bật normalize. Accompaniment là residual, native resum ghi NOT_APPLICABLE_IDENTITY. Adapter từ chối NaN thay vì CLI `nan_to_num`; không biến lỗi coverage thành output 0.
- Checkpoint phải strict-load đủ tensor. Chỉ tháo các container đã biết (`best_state`, `state`, `state_dict`, `model_state_dict`) và prefix wrapper `module.`/`_orig_mod.`; không bỏ tensor, load partial hay đổi checkpoint theo score.

## Screen và evidence

C/X cắt prefix 1320960 trước biến đổi. H=C+0,5(X−C), C_gain=0,5C, C_shift pad trái 4410. Output shift crop về cùng C clock trước lưu; gain được inverse đúng khi so với C. Lưu riêng vocal/accompaniment FLOAT WAV trên Kaggle, hash input array và từng output, nguồn, support, wall và peak allocated VRAM. Không đưa waveform/weights về Mac.

Distance tính float64 sau output FP32, đúng công thức prereg. Giữ NA khi cả hai RMS dưới 1e−5; vocal reference silent hoặc thiếu primary làm coverage FAIL. Native resum dùng đủ 24 nguồn cho model native. Consistency và monotonicity dùng đúng 12 vocal; leakage dùng đúng 12 no-vocal. Không đổi nhãn bằng model đang xét. Cost median trên 120 calls, gồm probes dài 30,1 s; đo sau đồng bộ CUDA, gồm separation và chuyển output về CPU, không gồm load/export/metric. Peak allocated gồm weights đang resident. Không lấy source metric đẹp để bỏ một call chậm.

Mỗi job chỉ báo PASS/FAIL riêng; chưa chọn cho test. Sau đủ ba kết quả, aggregate chọn tất cả candidate qua toàn bộ screen và chỉ mở test khi có ít nhất hai, cùng hardware/config và calibration receipt đã commit. Nếu dưới hai, verdict bảo thủ với subreason TRAIN_SELECTION_INSUFFICIENT; không search thêm model/ngưỡng. Các thất bại kỹ thuật giữ nguyên bằng chứng và tối đa ba remedies theo quy tắc hiện hành.

Runtime model tái dùng bootstrap đã pin (librosa 0.11.0 ở môi trường separator). Feature pYIN/flatness của test vẫn phải dùng librosa 0.10.2 đúng prereg trong môi trường riêng; chưa có feature execution và không thay evaluator binding của bộ metric chính. Không dùng install toàn cục 0.10.2 để làm lệch evaluator đã pin.

Kiểm trên Mac chỉ AST, bytes, source hashes, manifest, cohort IDs và review mã. Không chạy fixture số học hoặc model ở Mac, không thêm comparator/parity K.
