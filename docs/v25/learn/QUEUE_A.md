# Hàng đợi Phase A — kiểm tra 15/11/2026

Đã mở tài liệu [GPU usage](https://www.kaggle.com/docs/efficient-gpu-usage) và [MCP](https://www.kaggle.com/docs/mcp); trình đọc web không trả nội dung, nên không gán nguyên nhân queue từ chúng. Đã đọc mã SDK cài trong `.qa/v15-remote/lib/python3.11/site-packages/kagglesdk/kernels/`: status chỉ có `status/failure_message`; get_kernel có metadata/source, không trả session identity; output listing trả file/log/page token. `ApiCancelKernelSessionRequest` đòi `kernel_session_id` và không nhận kernel ref.

[Issue 1169 trên repository Kaggle](https://github.com/Kaggle/kaggle-cli/issues/1169), phần API boundary, mô tả cùng giới hạn; đây là báo cáo issue chứ không phải đặc tả đảm bảo. Issue1172 nói versionNumber là session id, nhưng `version=1` trong manifest hiện tại là số phiên bản và chưa được liên kết với session toàn cục. Không dùng 1 hoặc kernel_id để cancel thử. Bằng chứng thực nghiệm của dự án: `outputs/v25/jobs/k1-long-infer-r1/manifest.json` bị server từ chối với `Maximum batch GPU session count of 2 reached.` trước compute.

Áp dụng: quota-hours còn lại không chứng minh còn slot. Đọc status/quota/output counts và metadata của đúng ba job SC203 đã biết; không tải audio, không in signed URL/token, không submit bản sao. Nếu không xác minh được session cũ đã terminal/cancelled, không migrate. A projection chỉ chạy sau result timing COMPLETE đã được hash-verify; không dùng quality để chọn subset. Chưa biết nguyên nhân hàng đợi; API hiện tại không đủ để kết luận thiếu GPU hay một job bị kẹt.

## Cập nhật16/11 VN
Đã mở thành công bản Markdown chính thức [notebooks](https://www.kaggle.com/docs/notebooks.md), [GPU usage](https://www.kaggle.com/docs/efficient-gpu-usage.md), [MCP](https://www.kaggle.com/docs/mcp.md). GPU usage nói quota thay đổi theo demand/resources và cùng notebook có thể tạo nhiều batch sessions; MCP cancel yêu cầu session ID. Không suy weekly quota thành concurrent capacity. Giới hạn2batchGPU đang áp dụng có bằng chứng server rejection riêng của dự án, không gán con số đó cho đoạn docs không nêu.

Snapshot16:56UTC: A RUNNING, T5/K1long QUEUED, output/log vẫn0. Lquang còn16,6569h, aaj29,1436h; phải đọc lại trước GPU launch. Không migrate A đang chạy. Nguyên nhân queue ban đầu chưa xác định; không ghi thiếu tài nguyên như fact. CPU cũng submit tuần tự; nếu API từ chối capacity thì giữ package và chờ slot, không tạo bản sao.

Orchestrator thêm guard metadata trước GPU submit: refresh mọi v25 SC203 job cùng account đang queued/running/submitted/cancel-requested, đếmqueued vào limit2 rồi đọc quota. Chỉ xét notebooks đã biết trong scope; server vẫn quyết định quota/slot cho session khác. Guard này không thay scientific code hoặc parameters đã khóa.

17:12UTC: audit hết3trang aaj/118SC203 refs chỉ thấy K1long QUEUED; đây là latestversions, không phải mọi historicalsession. Audit lquang gặpHTTP429 khi đọc status; dừng audit rộng, không retry flood. Lưu failure riêng, không coi là scientific/code attempt. Chỉ poll8jobs đãbiết sau backoff; nguyên nhân queue vẫn chưa được xác minh.

17:18UTC: a-projection-r1 bịserver reject `Maximum batch CPU session count of 5 reached.` trênlquang trướccompute. Năm method/comparator CPU đangRUNNING. Giữ rejection trongmanifest; chỉ đổiaccount/ref của projection inputless sangaajayagh vàcommit exactrun.py trướcsubmit. Khôngcancel/migrate job đangchạy;0scientificattempt. Giới hạnCPU5 là server-observed, không áp choGPU.

Dispatcher A chỉ thực thi13packages thuộc projectionSHA đãcommit: refreshknownGPU, queued tínhslot,≤2/account; job.py tựkiểm exactHEAD/run/manifest,fullbudget vàfreshquota trướcsubmit. Đọc implementation `job.py`, `registry.py` và `kaggle_access.py`; dùngfcntlLOCK_EX chống2dispatcher. Một vòng60s; collectterminal metadata+registry; error/unknownsubmission dừng đểkiểm, khôngretry/duplicate. `poll_v25i.py --methods-only` tránh ghiđèmanifestGPU khi dispatcherhoạtđộng. Không scientificcompute/tests trênMac.
