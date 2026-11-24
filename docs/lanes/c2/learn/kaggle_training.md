# Kaggle T4, mixed precision và resume

Kết luận: session phải kết thúc được bằng checkpoint hợp lệ; test CPU không thay smoke T4 trên tám nguồn TRAIN.

Nguồn: [PyTorch AMP](https://docs.pytorch.org/docs/2.15/notes/amp_examples.html), [checkpoint implementation/docs](https://docs.pytorch.org/docs/2.15/checkpoint.html), [saving/loading](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html), [Kaggle notebooks](https://www.kaggle.com/docs/notebooks). Trang Kaggle không trả text qua công cụ; giới hạn/quota hiện hành phải đọc API, không suy lịch reset.

Áp dụng: batch 1, accumulation 4; FP32 là smoke đầu, FP16+GradScaler tùy chọn; STFT/log/norm luôn FP32. Checkpoint non-reentrant từng block giữ gradient qua decoder đóng băng. Không deepcopy module weight_norm. Ba phương án khi CUDA lỗi: FP32/crop nhỏ, checkpoint/giảm accumulation hoặc crop, rồi tắt cuDNN ở một run chẩn đoán riêng; không retry vô hạn.

Lưu learned state, optimizer, scaler, RNG, step, recipe/hash và elapsed time bằng temp+fsync+replace. Resume chỉ từ checkpoint hash đã biết, cùng recipe; sampling theo seed và step không lệ thuộc thứ tự DataLoader. Chừa 120 giây, session tối đa 11 giờ trong trainer, server vẫn áp quota thực.

Dữ liệu đọc từ Kaggle input mount; verify hash một lần và LRU nhỏ. Không đưa audio/latent/checkpoint về Mac. Tính cả GPU được cấp nhưng không sử dụng; ngân sách P1 100 GPU-giờ bao gồm các run thất bại, theo manifest session chứ không chỉ thời gian train.

Đọc triển khai collector C3 tại75b972039a và C4 tại49e146910c ngày20/11: authenticate dùng state toàn process, nên mỗi owner status chạy bằng process riêng. C2 áp timeout120s cho status/900s cho collect; collect-only ghi deferred và tiếp tục nguồn khác khi read lỗi, không suy remote state từ lỗi. Admission gặp unknown vẫn dừng. Sáu test metadata kiểm recovery, STOP, timeout, giữ evidence và không lặp save mơ hồ; không gọi Kaggle hoặc numerical code. Không đổi trainer FP32/TF32 hay16 science hashes.
