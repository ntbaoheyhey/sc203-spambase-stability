# Tiếp nhận harness v33

C3 đã tiếp nhận 24 file evaluator nguyên bytes từ C4 sau khi C1 merge; cả 83 mục inventory bàn giao khớp hash tại hai commit. Đây là kiểm chứng source và provenance, chưa phải chứng nhận đầy đủ các metric.

- C4 pin: `20bc5814a7ea85a00acca99336fafef15caab7aa`.
- C1 merge: `212b6b0a21c238a053232a8c2e1780177e3aa76b`.
- Code thuộc C3: `src/lanes/c3/eval/`; receipt: `outputs/lanes/c3/provenance/harness_intake_v33.json`.

Giữ phạm vi đã có: 60 scalar fixture rows/two TRAIN sources; C3 độc lập kiểm Mel30/KL30; saved-vector FAD12 comparisons/seven controls; MMSNR five và SI-SNR six controls. PQ/ViSQOL độc lập, embedding/bootstrap/vocal và coverage 19 loại lỗi còn mở. Không chạy lại v32 hoặc guard v32 để cấp quyền v33. Các phép tính mới chỉ chạy trên Kaggle, với support và transport của LATENT_CONTRACT_v33.
