# Học trước kiểm cơ chế sau pilot — 16/11 VN

Câu hỏi: hiệu ứng ViSQOL rất nhỏ của M02 có đi cùng can thiệp waveform gần identity, hay đã thay đổi đáng kể nhưng metric ít nhạy? Đây là phân tích **exploratory sau khi đã thấy M02/M03**, không đăng ký hồi tố primary prediction hoặc chọn lại constants.

Nguồn đã mở: [OA2024 §III-B/IV](https://arxiv.org/html/2404.14860) tách tín hiệu/cơ chế bằng reference subspaces, không suy từ một mean; [NoLACE §4](https://arxiv.org/html/2309.14521) tách quality/ASR outcomes; `method_v25i_worker.py:18–40` cho coherence/edit-veto/RMS cap thực; `method-m02-r1`/`method-m03-r1` necessary gates đã thu. Hàm ý: CI nhỏ có thể tương ứng intervention nhỏ, nhưng chưa có số energy nên không được khẳng định nguyên nhân.

Áp dụng: đọc lại **output PCM16 đã sinh** có SHA và X/V/S baseline đãhash-bound trênKaggle; đo RMS(Y−S)/RMS(S), RMS(X−V)/RMS(S), RMS(S−V)/RMS(S), coherence gate và edit veto theo đúngcôngthứcM02 đãkhóa. Báo per-source, descriptive source-bootstrap, quantization/support/clamp limitations. Không chấm lạiPQ/ViSQOL, khôngre-render outputs, khôngtruy cậpreserve/test, khôngđổigate hoặcalpha. Nếu mức canthiệpM02 khôngnhỏhơnM03, bác bỏ cáchgiảithích “an toàn vì gầnidentity”; khônggọiđó làcausalproof.

Cap1800sCPU,0GPU, dùngcùng24dev chỉđểgiảithíchkếtquả đãcó. Ưu tiênfullaggregate khiđủblends; không trì hoãnmethodgates. Outputdiagnostic chỉtạo giảthuyết cho nguồn mới, khôngrescuesetdev. Macchỉpackage/AST/metadata.
