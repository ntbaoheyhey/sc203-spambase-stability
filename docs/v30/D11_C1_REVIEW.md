# D11-C1 — đóng một vòng sửa, giữ exclusions

Nhập nguyên bytes SHA256 `b7565a6d1af8f819836bfb287530019de725eba490d0fc4ffdaafd07c552a874`; giữ mẫu4/9/3 của bản gốc. [Bản A](imports/D11_GENERALITY_CANDIDATES_FACTS_CORRECTED.md), [receipt](../../outputs/v30/provenance/d11_agr48_c1_review.json). Kiểm trực tiếp ngày19/11/2026 UTC; nguồn HTTP200 và hash bytes được lưu trong receipt. Không nhận self-check làm bằng chứng.

| Mẫu | Nguồn đã kiểm tại pin A giao | Kết luận sử dụng |
|---|---|---|
| 4 | [python-audio-separator README, 4dd3477](https://github.com/nomadkaraoke/python-audio-separator/blob/4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e/README.md) | Có model_filename, tải model tự động và package MIT. Không suy licence riêng của mọi checkpoint hoặc VRAM tối thiểu từ README. Chỉ nhận phạm vi này. |
| 9 | [MP-SENet README, 89932cf](https://github.com/yxlu-0102/MP-SENet/blob/89932cfe90d1dacb8e170e4a331d762462c21792/README.md), [LICENSE cùng pin](https://github.com/yxlu-0102/MP-SENet/blob/89932cfe90d1dacb8e170e4a331d762462c21792/LICENSE) | Command với best_ckpt/g_best_vb và dữ liệu16kHz được hỗ trợ. Câu A nói repository không có licence là sai: tree không truncated có LICENSE, nội dung MIT. Không tự suy quyền từng weight hoặc khả năng chạy T4. |
| 3 | [MDX-Net separate.py, bbd46db](https://github.com/kuielab/mdx-net/blob/bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0/src/evaluation/separate.py), [README](https://github.com/kuielab/mdx-net/blob/bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0/README.md) | Nhánh ONNX trim phần pad, nhánh checkpoint crop về input length. README có prerequisite bốn GPU; không dùng làm inference VRAM. Trimming không chứng minh mọi call là cần thiết hoặc mọi window policy không ảnh hưởng chất lượng. |

Đóng1/1, khôngC2. Các claim ngoài ba mẫu, checkpoint licence/VRAM, chi tiết support không có nguồn trực tiếp và nhãn generality chưa đo đều không dùng làm fact. Các mẫu đã hết404 nhưng không biến toàn bảng HIGH thành verified. H3 giữ AudioSR/Resemble/Apollo theo prereg và pins đã khóa; không chọn lại model từ D11.
