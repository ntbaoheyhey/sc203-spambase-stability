# Sửa pin tài liệu trước admission core còn lại

2026-11-19T19:08:08.934020+00:00

Dispatcher7600 thoát sau khi thu p08, với lỗi Metadata command failed; stderr gốc không được dispatcher lưu nên không gán nguyên nhân độc nhất từ log. Audit admission cục bộ xác nhận chín PREPARED cùng pin bản LOCALISATION_IMPLEMENTATION trước phụ lục export/renderer16:59; tài liệu hiện tại đã thêm phụ lục, khiến assert hash trước submit thất bại. Exact-ref audit xác nhận chín ref chưa tồn tại,12 ref RUNNING và2 COMPLETE; không SUBMITTING hoặc duplicate. Remedy kỹ thuật duy nhất: lưu nguyên bytes tài liệu ở commit5e18edd106, giữ nguyên SHA ca7807e3…, đổi riêng input ref của chín PREPARED sang snapshot bất biến. Không nới so khớp hash, không đổi run.py/kernel metadata/cohort/owner/source map/metric/estimator/gate hoặc ref, không hủy hay submit lại job đã chạy. Commit/push snapshot và manifest trước khi khôi phục đúng một dispatcher. Audit bindings90 trước chỉ kiểm các binding được nêu, không chứng minh mọi admission input vẫn khớp tài liệu mutable.

[Receipt](../../outputs/v31/provenance/localisation_prepared_doc_pin_remedy_20261119T190808Z.json), [đối soát exact refs](../../outputs/v31/provenance/dispatcher_recovery_exact_refs_20261119T190631Z.json).
