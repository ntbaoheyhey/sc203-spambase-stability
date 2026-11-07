# Quyết định v12 và tự phản biện

Ghi lúc 2026-11-07T15:03:03.822745+00:00; đối soát sau phase từ receipt, không giả làm nhật ký đồng thời. Khóa áp dụng: PREREG_v12 SHA256 `fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359`, commit d81e0a0, cùng PREREG_v11.

## A0/B-offline
Bằng chứng `outputs/v12_20261107T142957Z/a0-audit-20261107T142957Z.json`, SHA256 `e4107910d4b978fa8a8f081b6f00fb273b9be29c80a471d79f7acc0e84451007`.
Kiểm hash, gate theo tài khoản, giữ khóa; cho phép L2, chưa gửi GPU.
Điều có thể sai / giới hạn:
- Archive local không chứng minh remote hoàn chỉnh.
- PID v8 biến mất: nguyên nhân chưa xác minh.
- Quota tuần khác ledger tích lũy; áp cap bảo thủ.
- Quyền aajayagh không mở tài khoản thứ hai.
- Attestation mới không tái tạo hash executor v11 đã thiếu.

## L2
Bằng chứng `docs/v12/LIT_REVIEW_v12.md`, SHA256 `3fceed8bba7484f088bf5e12881fe306dd1aa67b15e76507661b9ffb0030da3e`.
G-L2 PASS: M4 14/18 chính, M3 12/18 thử; M1/M2 không đủ căn cứ.
Điều có thể sai / giới hạn:
- Rubric là đánh giá thiết kế, không số thực nghiệm.
- 10 nguồn toàn văn không đồng nghĩa thẩm định toàn bộ.
- Nguồn speech không tự chuyển giao sang music.
- Không có pilot memory LoRA trên T4.
- Mục tiêu Pareto quan sát không phải biên lý thuyết.

## B1/R2/R3/R4
Bằng chứng `outputs/v12_20261107T142957Z/remote-reconcile.json`, SHA256 `775cbccd1493a686cd3c0341da11bdba74bb9a9924283a2411fdc84728538b4b`.
403 đầu tiên đóng toàn bộ remote account; R2/R3/R4 NA, chuyển CPU.
Điều có thể sai / giới hạn:
- s2 chưa được truy vấn sau403.
- Không có upload/verified local cho cả hai shard.
- Quota gate riêng cũng từ chối whole R2.
- Không chạy nửa cohort hoặc đổi ref/account.
- Không suy kết luận F từ pilot64.

## M3 pilot
Bằng chứng `outputs/v12_20261107T142957Z/PILOT_SELECTION.json`, SHA256 `b43e9954cbd72168dc8546a0857272bb0dfe193afffe7b7a007fc70038e46196`.
G-pilot PASS trên validation; 150 trial, chọn số1 ARM-G; full/test vẫn đóng vì R2.
Điều có thể sai / giới hạn:
- OOF dùng cho HPO nên có selection bias.
- Family/CLAP trong trial G không active.
- PQ mask dùng predictor trên candidate, không miễn phí khi triển khai.
- G không có loss trajectory của neural training.
- Không đồng nhất G-pilot PASS với thành công Pareto/test.

## Ablation/importance
Bằng chứng `outputs/v12_20261107T142957Z/ablation-summary.json`, SHA256 `b246fdb465690a43ccd02a904622085af7ae25090789a6e1b357d5336d32680d`.
10 seed cấu hình chọn,3 ablation áp dụng×5 seed;6 factor NA; importance chỉ mô tả.
Điều có thể sai / giới hạn:
- G tất định nên seed không tăng n nguồn.
- Factor inactive không có hiệu ứng ước lượng hợp lệ.
- Cùng cache không là xác nhận model mới.
- Surrogate CV R² âm ở MR-STFT, cần hạn chế diễn giải.
- fANOVA/PED có confounding do search có điều kiện.

## M4/statistics
Bằng chứng `outputs/v12_20261107T142957Z/analysis-summary.json`, SHA256 `e8db06fd5842ab2b827f441892757f9d92e5f6b09c1282cec3d4754945c2a127`.
Không đạt Pareto success pilot; giữ kết quả âm và các CI/Holm.
Điều có thể sai / giới hạn:
- Không có số held-out83.
- PQ không thay nghe thử người.
- FAD chỉ ở cấp tập, không FAD mỗi nguồn.
- COHORT_DIAGNOSTIC mô tả, không nhân quả.
- Oracle dùng target không là phương pháp triển khai.

## P6/P7/audit
Bằng chứng `outputs/v12_20261107T142957Z/independent-audit.json`, SHA256 `a6ca4ec07fd5429646df676241a1e49320d42cc063203495d0e911991f1c2bec`.
Xuất hình/bảng/PDF, kiểm độc lập tổng hợp và phổ; P13 full-scope còn FAIL.
Điều có thể sai / giới hạn:
- 875 mean không phải875 nguồn độc lập.
- 10 FAD kiểm covariance từ embedding cache.
- Chưa rescore độc lập learned PQ/CLAP.
- Chưa tái triển khai độc lập end-to-end GBM/MLP.
- Paper là pilot nội bộ, chưa sẵn sàng A/A*.
