# AudioGAR, VoiceBridge và giới hạn tính mới

Kết luận: fine-tune decoder đã có; đóng góp cần là thông tin X bổ sung cho phục hồi nhạc, không claim decoder audio đầu tiên nhìn input.

Nguồn: [AudioGAR](https://arxiv.org/html/2610.05691), [repo AudioGAR](https://github.com/ml-maple-monk/Audio-GAR), [VoiceBridge](https://arxiv.org/html/2509.25275), [DisCoder](https://arxiv.org/html/2502.12759).

AudioGAR perturb E(C), denoise bằng generator đóng băng rồi adapt decoder bằng objective codec gốc gồm reconstruction/adversarial/feature matching. TangoMusic cập nhật cả VAE decoder và vocoder. Bài chỉ chấm tự động, không có listening study; không tìm thấy phát biểu overfit metric trong bài này. Đã đọc exp_train_decoder.py: đóng băng VAE, mở decoder, compile decoder; discriminator mới được seed vì weights critic gốc không được phát hành. loss_function.py dùng cả SumAndDifferenceSTFTLoss lẫn MultiResolutionSTFTLoss theo kênh, EnCodec discriminator nhiều scale với hinge/adversarial/feature matching; nhánh vocoder dùng mel L1 và MPD/MSD HiFi-GAN. Vì vậy không gọi loss waveform L1 + MR-STFT của C2 là tái lập AudioGAR. Bản nguồn đã đọc và hash được giữ tại outputs/lanes/c2/literature/v33/.

VoiceBridge post-train đồng thời bridge và decoder, encoder cố định. §4.4 báo loss PESQ/UTMOS làm điểm mục tiêu tăng nhưng metric khác giảm; GAN bổ sung giảm hiện tượng này. Không suy kết quả speech sang music hoặc coi GAN luôn cần thiết. Chưa tìm được implementation huấn luyện VoiceBridge chính chủ từ trang demo đã mở; không thay bằng repo trùng tên.

DisCoder là vocoder nhạc dùng DAC và skip encoder–decoder; C1 xử lý G0. C2 phải nêu khác biệt về input bị degradation, latent SonicMaster cố định, base decoder đóng băng và Pareto theo nhóm lỗi.

Áp dụng: báo cả E2 và E3; không tối ưu PQ/ViSQOL/PESQ trực tiếp. Dữ liệu TRAIN đã được SM nhìn thấy là giới hạn, EXT chỉ đánh giá.

Đối chiếu lại ngày20/11: [VoiceBridge v5](https://arxiv.org/html/2509.25275v5), ngày10/03/2026, có tên mới *General Speech Restoration with One-step Latent Bridge Models*. §3.4/4.4 vẫn xác nhận joint bridge–decoder post-training và overfit PESQ/UTMOS khi chỉ thêm perceptual loss. [Demo chính chủ](https://voicebridgedemo.github.io/) chỉ hiện hai nhóm demo, chưa cung cấp liên kết training code trong trang đã đọc; đây là giới hạn truy xuất, không chứng minh code không tồn tại. Không đổi recipe C2 từ quan sát này.
