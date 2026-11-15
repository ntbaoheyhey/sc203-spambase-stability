# Giải phẫu sáu paper mạnh: từ vấn đề đến phép thử

Đọc trong phiên v25i, 15/11/2026; learn note `learn/RESEARCH_METHODS.md`. Sáu bài thuộc ICLR/NeurIPS/ICML/ACM MM, các venue A* trong `VENUE_CHECK.md`. Năm trên arXiv có thể khác năm hội nghị. “Pilot đầu tiên” dưới đây chỉ được ghi khi paper nói rõ; ablation công bố không chứng minh trình tự khám phá thực tế.

| Paper / venue đã xác minh | Vấn đề → insight mới | Thí nghiệm nhỏ / pilot được báo cáo | Baselines, ablations | Evaluation và cách đóng góp được trình bày |
|---|---|---|---|---|
| [BigVGAN](https://arxiv.org/html/2206.04658v2), [ICLR 2023](https://research.nvidia.com/labs/adlr/projects/bigvgan/) | Vocoder yếu ngoài phân bố → periodic activation kết hợp anti-aliasing | Không báo pilot đầu tiên; base 14M là đối chứng nhỏ hơn 112M | HiFi-GAN, WaveGlow/WaveFlow; bỏ Snake/filter, capacity/data diversity | LibriTTS, ngôn ngữ/recording/music OOD; M-STFT, PESQ, pitch/periodicity, MOS/SMOS. Claim universal vocoder được kiểm cả chất lượng lẫn tốc độ. |
| [Improved RVQGAN/DAC](https://arxiv.org/html/2306.06546), [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/58d0e78cf042af5876e12661087bea12-Abstract.html) | Codebook collapse và dropout giảm chất lượng → factorized normalized quantization, losses/sampling | Không báo pilot đầu tiên; ablation 250k steps/batch12, khoảng30h mộtGPU | EnCodec/SoundStream; quantizer, dropout, losses, capacity, balanced sampling | AudioSet/DAPS/MUSDB held-out; mel/STFT, SI-SDR, ViSQOL, bitrate efficiency; MUSHRA-inspired. Claim codec dùng được nhiều miền, không chỉ một metric. |
| [Vocos](https://arxiv.org/html/2306.00814), [ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6db0903efdfe9b1bbafb015c10990b78-Abstract-Conference.html) | Upsampling đắt, phase khó biểu diễn → Fourier head trên unit circle | Không báo pilot đầu tiên | HiFi-GAN/BigVGAN/iSTFTNet cùng LibriTTS; absolute-phase, Snake, ConvNeXt | LibriTTS và MUSDB18 OOD; UTMOS/ViSQOL/PESQ/periodicity/V-UV, MOS/SMOS, speed. Snake không giúp; claim efficiency với quality ngang đối thủ, không ép mọi metric thắng. |
| [AudioLDM](https://arxiv.org/html/2301.12503), [ICML 2023](https://proceedings.mlr.press/v202/liu23f.html) | Paired text/audio tốn và nhiễu → train bằng CLAP audio embedding, infer bằng text embedding | Không báo pilot đầu tiên; bản S/AudioCaps/1GPU là đường nhỏ được công bố | DiffSound/AudioGen; text-vs-audio condition, compression4/8/16, capacity/data | AudioCaps/AudioSet; FD/IS/KL/FAD và human OVL/REL. Claim decoupled conditioning, hiệu quả và manipulation zero-shot. Compression tradeoff là ablation có thể học. |
| [Voicebox](https://arxiv.org/html/2306.15687), [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/2d8911db9ecedf866015091b28946e15-Abstract-Conference.html) | Speech generators chuyên nhiệm vụ → flow-matching infilling dùng past/future context | Không báo pilot đầu tiên; không coi huấn luyện50k+h là pilot rẻ | VALL-E/YourTTS/A3T/Demucs; modeling objective, context length, NFE, data scale | LibriSpeech/MLS và transient-noise removal; WER, speaker similarity/FSD, MOS. Claim generalist; WER thấp không tự đồng nghĩa chất lượng cao. |
| [AudioLCM](https://arxiv.org/html/2406.00356), [ACM MM 2024](https://github.com/Text-to-Audio/AudioLCM) | Sampling nhiều bước chậm → guided consistency distillation, multi-step teacher targets | §4.2 báo preliminary k/CFG analyses; không nói đây là pilot đầu tiên | Teacher/AudioLDM/Tango/ConsistencyTTA; k, guidance, NFE, backbone | AudioCaps/LP-MusicCaps; FAD/KL/CLAP/RTF, MOS-Q/F. Claim tốc độ–chất lượng; không sao chép cách dùng test sweep của paper vào SC203. |

## what an A/A* contribution in our area needs
1. Một vấn đề quan trọng có phạm vi rõ và bằng chứng định lượng.
2. Cơ chế cạnh tranh được phân biệt bằng can thiệp, không chỉ correlation.
3. Novelty so với paper gần nhất, gồm cả preprint mới và baseline đơn giản.
4. Một pilot rẻ có dự đoán và điều kiện bác bỏ trước khi xem kết quả.
5. Baseline cùng dữ liệu, precision, support và ngân sách; runtime cũng là outcome.
6. Ablation chứng minh thành phần nào tạo gain và khi nào nó thất bại.
7. Fidelity, quality, distribution và error-specific metrics; detector phải được kiểm.
8. Split theo source; uncertainty và multiplicity; test khóa đến cuối.
9. Generalization ngoài degradation/model/codec đã dùng thiết kế, không chỉ một benchmark.
10. Claim đúng mức bằng chứng, limitations, reproducible code; human study là việc tương lai.
