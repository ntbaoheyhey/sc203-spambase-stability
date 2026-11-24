# Dựng dữ liệu DEV_FIT

Lần r1 giữ được 28 cặp C/X của bốn nguồn đầu rồi dừng vì HTTP429 từ dataset viewer; chưa phát hành đủ DEV_FIT150/1050. Không có model hoặc metric call. C3 đã xác minh metadata, hash, identity và C nhất quán giữa bảy biến thể của mỗi nguồn; audio vẫn trên Kaggle.

Nguồn: 1184762, 1290444, 1492585, 1683638. Đây đúng shard đầu của kế hoạch C4, chọn theo thứ tự anchor trước outcome. Job `vanthinhh/sc203-c3-v33-stage-fit-r1`, private v1; result SHA256 `fd2ef8476f92c1668a2c5ddde0880b9708b102e5d2a03c8ca2f278bfd6e96587`. Receipt `outputs/lanes/c3/provenance/c3-v33-stage-fit-r1_verified.json`.

Bốn lần retry ngắn (2/5/10giây) đều gặp429 ở hàng1810489_deg1. Remedy1: lấy metadata theo page100hàng (tối đa chính thức), giữ pin revision/row ID/source/prompt; tôn trọng Retry-After, backoff429 dài hơn và giới hạn sáu lần. Resume từ result hash đã khóa: đối chiếu mọi trường identity và hash C/X trên Kaggle trước copy, giữ nguyên record cũ; không tải lại28cặp đã hoàn tất. Ba infrastructure tests PASS về retry, paging và từ chối resume sai identity. Chưa biết kết quả r2.

Tài liệu: [Hugging Face rows](https://huggingface.co/docs/dataset-viewer/en/rows). URL audio có thời hạn và phải lấy lại metadata nếu cache asset không còn; không lưu URL ký vào repo. Không bỏ qua item lỗi hoặc thay source khác.
