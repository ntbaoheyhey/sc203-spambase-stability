# Hiệu lực v28b

`--ruling outputs/v28/provenance/decision_parity_v28b_ruling.json` thay yêu cầu exact PASS trong mô tả lịch sử bên dưới. Worker/estimator/FAD same-owner và mọi source pins giữ nguyên; vẫn phải đủ64 scores trước aggregate. Không embedding transport.

# K5 — aggregate trên tài khoản sở hữu score

Chuẩn bị theo v28a trước khi đọc chất lượng scale K5. Đây là đường thực thi, không đổi prereg `docs/v26/prereg/K5.md` hoặc `HELDOUT_SCALE_IMPLEMENTATION.md`.

Một job CPU private trên `lquangnhtt` mount trực tiếp bốn scorer pilot và mười hai scorer scale. Không nhúng hay truyền embeddings sang tài khoản khác. Job dùng nguyên `heldout_scalar_worker.py`, `heldout_scale_contract.py`, `heldout_finish_worker.py` và pinned FAD. Giữ confirmation56 ngoài selection8, thứ tự nguồn, 10.000 paired draws, seed20261117, raw quyết định và aligned chỉ sensitivity. Mười block FAD nội bộ dùng cùng khoảng chỉ số và hàm merge cũ; mỗi block lưu kết quả trước khi chuyển tiếp. All64 chỉ mô tả head/tail/whole.

Preparer yêu cầu receipt parity có status COMPLETE_DECISION_PROFILE_PARITY, all_pass=true, một fixture/một nguồn và tolerance0. Audit r4 FAIL hiện tại bị từ chối. Source maps K5 pilot giữ nguyên; map scale chỉ cho phép thay paired_score_worker bằng SHA trong receipt PASS và giữ toàn bộ wrappers K5. Metadata support common được ràng buộc với receipt source diff v28a; worker kiểm lại hashes score, runtime và contracts ngay trên Kaggle. Không release hold trong helper này.

Lệnh sau chỉ dùng khi có parity PASS thật, inference64 và score64 đã COMPLETE/hash verified:

```sh
.qa/v15-remote/bin/python scripts/v28/prepare_k5_owner_aggregate.py --parity-job <job-co-PASS>
```

Entry cũ `scripts/v26/prepare_heldout_analysis.py k5 --parity-job <job-co-PASS>` đi vào cùng preparer; không tự gọi transport. K2/K3 chưa có pilot verdict và chưa được mở route scale từ thay đổi này. K6 oracle đã KILL, không mở deployable hay scale.

Đã kiểm trên Mac: AST, source/contract hashes và metadata/source binding của các package có sẵn. Không numerical test, metric, bootstrap hoặc fixture mới. Chưa tạo package aggregate, chưa submit, chưa có bằng chứng khả thi runtime của một job đủ FAD. Nếu chạy thật không khả thi thì lưu bằng chứng trước khi xem xét transport theo giới hạn một remedy của v28a; không fallback tự động.
