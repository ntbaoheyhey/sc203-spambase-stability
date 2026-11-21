# Loss huấn luyện decoder audio

Kết luận: vòng đầu dùng L1 waveform + MR-STFT; GAN và mel loss là lựa chọn có lý do, chưa phải mặc định.

Nguồn: [HiFi-GAN](https://arxiv.org/abs/2010.05646), [code train](https://github.com/jik876/hifi-gan/blob/master/train.py), [DAC](https://arxiv.org/abs/2306.06546), [code loss DAC](https://github.com/descriptinc/descript-audio-codec/blob/main/dac/nn/loss.py), [MSR Challenge](https://arxiv.org/html/2601.04343#S5), [config Stable Audio](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/configs/model_configs/autoencoders/stable_audio_2_0_vae.json).

HiFi-GAN cộng adversarial, feature matching và mel L1. DAC cung cấp waveform, multi-scale STFT, mel và GAN losses. Stable Audio config có MR-STFT, adversarial/feature matching, KL; waveform L1 có trọng số 0 trong cấu hình đó. Không được gọi loss C2 là tái lập loss codec.

MR-STFT C2 lấy trung bình spectral convergence và log-magnitude L1 qua FFT 512/1024/2048, hop n/4, Hann, center=False. Waveform L1 giữ phase/gain; STFT kiểm nhiều thang. Hai stereo channel giữ riêng, không fit gain hoặc lag theo C.

Hai đội đầu MSR Challenge dùng reconstruction không GAN; đây là quan sát giữa các hệ thống khác nhau, không ablation nhân quả chứng minh GAN vô ích. Với ngân sách nhỏ, ưu tiên ổn định và fidelity trước; nếu PQ tụt, ghi thất bại và dùng vòng thiết kế còn lại theo G1, không âm thầm đổi loss.

Với đối chứng DFT0 thực dụng, ghép loss của hai mô hình trên cùng nguồn, biến thể, chunk và cửa sổ. Tổng loss gồm L1 waveform và MR-STFT nên hiệu của từng thành phần cho biết phần nào tạo ra chênh lệch. Các probe lấy một cửa sổ cố định của mỗi nguồn trong tám nguồn TRAIN đầu tiên theo thứ tự loader. Khoảng lấy mẫu lại theo nguồn mô tả độ phân tán của panel chẩn đoán này. Loss ghi ở từng bước huấn luyện lại là trung bình bốn microbatch trước cập nhật, trên các cửa sổ thay đổi. Các trung bình theo giai đoạn mô tả quá trình tối ưu. Phép so E3 với DFT0 trên DEV_FIT dùng waveform ở checkpoint hoàn tất. [Đánh giá probe và vòng lặp AdamW](../../../../src/lanes/c2/iad/train.py) · [Chọn cửa sổ TRAIN cố định](../../../../src/lanes/c2/iad/chunked_data.py)
