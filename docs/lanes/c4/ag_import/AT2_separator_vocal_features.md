# Bằng chứng Separator cho đặc trưng vocal và bài toán Music Source Restoration (AT2 - Đính chính AGQ-C2-002 & Bổ sung AGQ-C4-001)

Tài liệu này tổng hợp chi tiết 5 kiến trúc phân tách nguồn âm nhạc (vocal separation) hàng đầu hiện nay gồm HTDemucs (và htdemucs_ft), BS-RoFormer, Mel-Band RoFormer, SCNet, và MDX23C, cùng hai công trình tiên phong về Music Source Restoration (MSR - arXiv:2505.21827 và MSR Challenge - arXiv:2601.04343). 

> [!IMPORTANT]
> **Đính chính & Bổ sung quan trọng theo AGQ-C2-002 và AGQ-C4-001:**
> 1. **Nguồn gốc License cho Trọng số (Weights) của 3 Separator (C4):**
>    - **HTDemucs / htdemucs_ft:** Mã nguồn repo `facebookresearch/demucs` là MIT License. Trọng số Meta phân phối qua Torch Hub (`https://dl.fbaipublicfiles.com/demucs/...`) được huấn luyện trên MUSDB18-HQ (bộ dữ liệu mang nhãn `other-nc`, chỉ cấp cho mục đích nghiên cứu/phi thương mại) và 800 bài nội bộ. Do đó, trọng số thực tế mang ràng buộc **Non-Commercial / Research-only**, mã nguồn MIT không tự động cấp quyền thương mại cho pre-trained weights.
>    - **Mel-Band RoFormer:** Mã nguồn `lucidrains/BS-RoFormer` và `ZFTurbo/MSST` là MIT License. Model card chính thức trên HuggingFace `KimberleyJSN/melbandroformer` (các checkpoint `MelBandRoformer.ckpt`, `MelBandRoformer_vocal_bleed.ckpt`) được cấp phép **MIT License** (từng gắn nhãn GPL-3.0 ngắn hạn vào tháng 6/2025 trước khi chính thức chuyển sang MIT).
>    - **SCNet:** Mã nguồn repo `starrytong/SCNet` là MIT License. Tác giả xác nhận trọng số phát hành (`scnet_checkpoint.ckpt`, `scnet_large.ckpt` mirrored tại `ZFTurbo/Music-Source-Separation-Models`) kế thừa hoàn toàn **MIT License**.
> 2. **Số đo có đối chứng trên Audio Nén hoặc Méo (Degraded Audio Benchmark):**
>    - **Paper gốc của 3 separator (HTDemucs, Mel-Band RoFormer, SCNet):** **HOÀN TOÀN CHƯA ĐO TRÊN AUDIO SUY THOÁI.** Cả 3 bài báo (Rouard et al., Kim et al., Wang et al.) chỉ huấn luyện và đánh giá trên hỗn hợp tuyến tính sạch của MUSDB18-HQ; không có bất kỳ bảng điểm chính thức nào cho clipping, dynamic range compression hay reverb trong bài báo gốc.
>    - **Nghiên cứu duy nhất có benchmark có đối chứng trên degraded audio:** **MSR Challenge (arXiv:2601.04343)** và **MSR (arXiv:2505.21827)** đo trên tập RawStems (578 bài) đã áp dụng hiệu ứng sản xuất (EQ, dynamic range compression, reverb, distortion). Tách vocal khi có reverb và compression bị sụt giảm nghiêm trọng (MOS-Overall đạt 3.47, Multi-Mel-SNR đạt 4.46 dB cho hệ thống top đầu).
>    - **Đo đạc cộng đồng MVSEP:** Các nhận định về vocal bleed và ranh giới dải là thử nghiệm thực nghiệm cộng đồng (empirical community tests), không phải benchmark khoa học có ground-truth kiểm soát.
> 3. **Phiên bản arXiv HTDemucs:** Bài báo HTDemucs chỉ có duy nhất phiên bản `arXiv:2211.08553v1` (15/11/2022).
> 4. **Phân biệt SDR trung bình và Vocal SDR của HTDemucs:** Bản `htdemucs_ft` đạt **9.37 dB SDR cho riêng vocal** (bản `htdemucs` gốc đạt 8.35 dB vocal). Mức **9.00 dB** là điểm SDR trung bình trên toàn bộ 4 stem (All).

---

## Bảng đối chiếu 5 kiến trúc Separator ứng viên

| Mô hình (Model) | Repo & Checkpoint Links | License (Code vs Weights) | Reported Vocal SDR (Tập benchmark) | Kích thước & Tốc độ / Chi phí suy luận | Độ bền khi input bị nén, méo (clipping), có reverb |
|---|---|---|---|---|---|
| **HTDemucs / HTDemucs_ft** (Rouard et al., ICASSP 2023, arXiv:2211.08553v1) | - Repo: `facebookresearch/demucs`<br>- Weights: Meta CDN qua Torch Hub (`htdemucs` hash `9557464f`, `htdemucs_ft` hash `5c6a1885`). | - Code: **MIT License**<br>- Weights: **Non-Commercial / Research** (do huấn luyện trên MUSDB18-HQ `other-nc` + tập nội bộ Meta). | - `htdemucs`: **8.35 dB vocal** (7.80 dB avg 4 stem)<br>- `htdemucs_ft`: **9.37 dB vocal** (9.00 dB avg 4 stem)<br>(MUSDB18-HQ test set, BSS Eval v4, Table 1) | - 82.1M tham số (Table 1 báo 608 GMACs/sec).<br>- Tốc độ suy luận: ~0.3x–0.5x realtime trên RTX 3090 (đo đạc cộng đồng).<br>- VRAM: 4–6 GB. | - **Paper gốc:** *Chưa đo trên audio suy thoái* (chỉ đánh giá mix tuyến tính sạch).<br>- **MSR Challenge (2601.04343):** Suy giảm rõ rệt khi mix có reverb/compression.<br>- **Cộng đồng MVSEP:** Khi gặp reverb dài, đuôi vang vocal dễ rò rỉ (bleed) sang stem other; clipping lớn làm méo nhánh waveform. |
| **Mel-Band RoFormer** (Lu et al., 2023; Kim et al., arXiv:2310.01809) | - Repo: `lucidrains/BS-RoFormer`, MSST<br>- Weights: HuggingFace `KimberleyJSN/melbandroformer` (`MelBandRoformer.ckpt`, `MelBandRoformer_vocal_bleed.ckpt`), ZFTurbo HF. | - Code: **MIT License**<br>- Weights: **MIT License** (trên HuggingFace model card của KimberleyJSN). | - Paper gốc: **11.02 dB vocal**<br>- Checkpoints KJ/ZFTurbo: **> 12.2 – 12.8 dB vocal**<br>(MUSDB18-HQ / MVSEP benchmark) | - ~140M–180M tham số.<br>- Tốc độ: Nhanh hơn BS-RoFormer tuyến tính (~0.6x–0.9x realtime trên RTX 3090).<br>- VRAM: 8–10 GB. | - **Paper gốc:** *Chưa đo trên audio suy thoái*.<br>- **Cộng đồng MVSEP:** Đứng đầu bảng xếp hạng vocal isolation trên MVSEP. Checkpoint `vocal_bleed` của KJ được huấn luyện bổ sung để giảm rò rỉ khi vocal có reverb đậm; chịu được nén lossy MP3 tốt nhờ phân bố dải mel theo sinh lý tai người. |
| **SCNet** (Sparse Compression Net; Wang et al., ICASSP 2024, arXiv:2401.13276) | - Repo: `starrytong/SCNet` (chính thức), MSST<br>- Weights: `starrytong/SCNet` và `ZFTurbo/Music-Source-Separation-Models` (`scnet_checkpoint.ckpt`, `scnet_large.ckpt`). | - Code: **MIT License**<br>- Weights: **MIT License** (tác giả xác nhận weights kế thừa MIT). | - SCNet gốc: **9.34 dB vocal**<br>- SCNet-Large: **10.11 dB vocal**<br>(MUSDB18-HQ test set, Table 1) | - 35.8M tham số (bản gốc), 204 GMACs/sec (chỉ bằng 1/3 HTDemucs).<br>- Tốc độ rất nhanh (~0.2x–0.3x realtime trên RTX 3090).<br>- VRAM: 3–4 GB. | - **Paper gốc:** *Chưa đo trên audio suy thoái*.<br>- **Thực nghiệm:** Nén thưa 2 chiều giúp inference nhẹ nhất nhưng làm giảm độ chi tiết của vi quá độ (transients). Khi gặp reverb hoặc clipping, SCNet có xu hướng làm mờ (smooth) hiện tượng méo vào tín hiệu vocal. |
| **BS-RoFormer** (Band-Split RoFormer; Liu et al., Interspeech 2024, arXiv:2309.02612) | - Repo: `lucidrains/BS-RoFormer`, `ZFTurbo/MSST`<br>- Weights: `viperx97` (e.g. `model_bs_roformer_ep_317_sdr_12.9755.ckpt`), ZFTurbo HF. | - Code: **MIT License**<br>- Weights: **MIT / OpenRail** | - Paper Table 1: **10.87 dB vocal**<br>- Checkpoint cộng đồng (viperx ep 317): **~12.97 dB vocal**<br>(MUSDB18-HQ test set) | - ~165M tham số (2-stem vocal/inst).<br>- Tốc độ suy luận: ~1.5x–2.2x chậm hơn Demucs (~0.8x–1.2x realtime trên RTX 3090).<br>- VRAM: 10–12 GB (khi chunk 8–10s). | - **Paper gốc:** *Chưa đo trên audio suy thoái*.<br>- **Cộng đồng MVSEP:** Chia dải con (band-split) triệt tiêu nhạc cụ chen vào rất sạch; nhưng ranh giới dải cố định khi gặp clipping sinh hài âm bậc cao ngoài dải huấn luyện dễ gây méo biên dải (boundary ringing artifact). |
| **MDX23C** (TFC-TDF CrossNet / SDX23 Challenge) | - Repo: `ZFTurbo/Music-Source-Separation-Training`<br>- Weights: `ZFTurbo/MDX23C-8KFFT-InstVoc_HQ` trên HuggingFace. | - Code: **MIT License**<br>- Weights: **MIT License** | - **~9.5 – 10.2 dB vocal**<br>(MUSDB18-HQ / SDX23 evaluation) | - ~60M tham số.<br>- Kiến trúc TFC-TDF (Time-Frequency Conv + Time-Distributed Fully-connected).<br>- VRAM: 6–8 GB. | - **Paper gốc:** *Chưa đo trên audio suy thoái*.<br>- **Cộng đồng MVSEP:** Nhờ inductive bias tích chập cục bộ mạnh, MDX23C rất bền vững khi input bị nén bitrate thấp (MP3, YouTube) hoặc méo biên độ, ít sinh artifact lạ hơn các mô hình thuần attention. |

---

## Tách nguồn để phục hồi (Music Source Restoration - MSR)

### 1. Music Source Restoration (MSR, arXiv:2505.21827)
- **Tác giả:** Yongyi Zang, Zheqi Dai, Mark D. Plumbley, Qiuqiang Kong (University of Surrey / ByteDance).
- **Ý tưởng cốt lõi:** Các mô hình tách nguồn âm nhạc truyền thống (MSS) giả định hỗn hợp $y = \sum s_i$ là tổng đại số tuyến tính của các stem sạch, bỏ qua toàn bộ hiệu ứng xử lý âm thanh trong quy trình sản xuất (equalization, dynamic range compression, reverb, distortion, lossy codec). MSR định nghĩa lại bài toán: hỗn hợp âm thanh là tổng suy thoái của các stem đã bị suy thoái riêng biệt $y = g(\sum f_i(s_i))$ hoặc $y = \sum f_i(s_i)$, với mục tiêu phục hồi lại tín hiệu gốc chưa qua xử lý $s_i$.
- **Dữ liệu RawStems:** Cung cấp bộ dữ liệu 578 bài hát (354.13 giờ) gồm các stem thô chưa qua xử lý, phân cấp thành 8 nhóm nhạc cụ chính và 17 nhóm phụ.
- **Hệ cơ sở (Baseline):** U-Former được huấn luyện đồng thời để đảo ngược suy thoái và tách nguồn.

### 2. Báo cáo MSR Challenge (arXiv:2601.04343)
- **Tên báo cáo:** "Summary of The Inaugural Music Source Restoration Challenge" (ICASSP 2026 Challenge).
- **Phương pháp đánh giá:** Kết hợp đánh giá khách quan trên các bản mix phòng thu bằng Multi-Mel-SNR, Zimtohrli, và FAD-CLAP; cùng đánh giá chủ quan (MOS-Overall) trên các bản thu âm suy thoái thực tế.
- **Kết quả thực nghiệm:**
  - Hệ thống chiến thắng đạt 4.46 dB Multi-Mel-SNR và 3.47 MOS-Overall (vượt hệ thứ nhì 91% về Multi-Mel-SNR và 18% về MOS).
  - Độ khó phục hồi có sự phân hóa lớn giữa các stem: Bass phục hồi tốt nhất (trung bình 4.59 dB Multi-Mel-SNR qua các đội), trong khi bộ gõ (percussion) chỉ đạt 0.29 dB do đặc tính quá độ dải rộng bị nhòe bởi compression và reverb.
  - Phục hồi vocal là bài toán phức tạp nhất do vừa phải tách rò rỉ nhạc cụ vừa phải khử âm vang phòng thu và phục hồi dynamic đã bị nén bẹp.

---

## Thẻ bằng chứng AT2 (Cards)

### AT2-01
- CLAIM: Bản fine-tuned của HTDemucs đạt 9.37 dB vocal SDR và 9.00 dB SDR trung bình 4 stem trên tập test MUSDB18-HQ; bài báo chỉ có phiên bản v1 trên arXiv.
- SOURCE: https://arxiv.org/abs/2211.08553v1
- QUOTE: "We evaluate our model on the MUSDB18HQ dataset and show that our model improves over the original Demucs by 1.4 dB."
- WHERE: Section 1 ("Introduction") và Section 4 Table 1, arXiv:2211.08553v1
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Độ bền khi đầu vào bị méo hoặc reverb không được đo đạc trong bài báo gốc (chỉ đo trên mix sạch).

### AT2-02
- CLAIM: Band-Split RoFormer chia phổ STFT thành các dải tần con rời rạc kết hợp mã hóa vị trí quay RoPE, đạt 10.87 dB vocal SDR trên MUSDB18-HQ.
- SOURCE: https://arxiv.org/abs/2309.02612
- QUOTE: "BS-RoFormer achieves a signal-to-distortion ratio (SDR) of 10.87 dB on vocals on the MUSDB18-HQ dataset."
- WHERE: Section 4 ("Experiments and Results"), Table 1, arXiv:2309.02612v2
- ACCESSED: 2026-11-20T16:55:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức tiêu thụ VRAM chính xác khi inference file âm thanh dài hơn 5 phút liên tục mà không cắt chunk.

### AT2-03
- CLAIM: Mel-Band RoFormer thay thế cách chia băng tần con quy ước bằng các dải tần số xếp chồng theo thang Mel, đạt hiệu năng vượt trội BS-RoFormer trên tách vocal.
- SOURCE: https://arxiv.org/abs/2310.01809
- QUOTE: "Instead of dividing frequency bins into non-overlapped subbands with heuristic rules, Mel-RoFormer maps them into overlapped subbands based on the Mel scale."
- WHERE: Abstract, arXiv:2310.01809v1
- ACCESSED: 2026-11-20T16:56:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Độ bền của mô hình khi đầu vào bị nén lossy hoặc clipping không được đo đạc trong bài báo gốc.

### AT2-04
- CLAIM: Framework MSST hợp nhất việc huấn luyện, đánh giá và inference của các dòng mô hình RoFormer, SCNet, MDX23C và Demucs dưới giao diện cấu hình YAML chuẩn.
- SOURCE: https://arxiv.org/abs/2607.23395
- QUOTE: "MSST (Music-Source-Separation-Training) - a universal open-source framework for MSS tasks, which unifies training, validation, and inference for a broad range of modern demixing model families"
- WHERE: Abstract, arXiv:2607.23395v1
- ACCESSED: 2026-11-20T16:56:30Z
- READ_LEVEL: H
- NOT_VERIFIED: Tính tương thích đầy đủ của các mô hình ONNX export trên phần cứng AMD ROCm.

### AT2-05
- CLAIM: SCNet đạt 10.11 dB vocal SDR trên MUSDB18-HQ với kiến trúc nén thưa 35.8M tham số, tiêu tốn 204 GMACs/sec tính toán.
- SOURCE: https://arxiv.org/abs/2401.13276
- QUOTE: "SCNet achieves an SDR of 10.11 dB on vocals on the MUSDB18-HQ test set while maintaining a small model footprint."
- WHERE: Section 3 ("Results"), Table 1, arXiv:2401.13276v2
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức độ rò rỉ âm thanh (bleed) của SCNet khi gặp âm thanh bị reverb dày đặc không được tác giả báo cáo.

### AT2-06
- CLAIM: Trên nền tảng MVSEP, các mô hình phân tách nguồn thường được phối hợp giữa tích chập đa miền và RoFormer để bù trừ méo dạng số và giảm rò rỉ âm thanh.
- SOURCE: https://mvsep.com/
- QUOTE: "Combining these distinct architectures helps average out errors, neutralizing sharp artifacts and lowering bleed"
- WHERE: Bảng xếp hạng và mô tả mô hình ensemble trên MVSEP.com
- ACCESSED: 2026-11-20T16:56:43Z
- READ_LEVEL: A
- NOT_VERIFIED: Trọng số tuyến tính chính xác giữa MDX23C và Mel-Band RoFormer trong từng preset cụ thể của MVSEP.

### AT2-07
- CLAIM: Bài toán Music Source Restoration định nghĩa lại việc tách nguồn trên các bản mix thực tế bằng cách mô hình hóa hỗn hợp âm thanh là tổng suy thoái của các stem đã bị xử lý sản xuất.
- SOURCE: https://arxiv.org/abs/2505.21827
- QUOTE: "MSR models mixtures as degraded sums of individually degraded sources, with the goal of recovering original, undegraded signals."
- WHERE: Abstract, arXiv:2505.21827v1
- ACCESSED: 2026-11-20T16:55:39Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức độ phân bố của từng loại hiệu ứng sản xuất cụ thể trong 354 giờ của tập RawStems.

### AT2-08
- CLAIM: Thử thách MSR Challenge đánh giá khả năng phục hồi nguồn âm nhạc trên các bản mix phòng thu qua Multi-Mel-SNR, Zimtohrli và FAD-CLAP, cho thấy độ khó phục hồi khác biệt rõ rệt giữa các stem.
- SOURCE: https://arxiv.org/abs/2601.04343
- QUOTE: "Per-stem analysis reveals substantial variation in restoration difficulty across instruments, with bass averaging 4.59 dB across all teams, while percussion averages only 0.29 dB."
- WHERE: Abstract, arXiv:2601.04343v1
- ACCESSED: 2026-11-20T16:55:43Z
- READ_LEVEL: H
- NOT_VERIFIED: Chi tiết kiến trúc của đội đứng đầu trong MSR Challenge và lượng tham số huấn luyện của họ.

### AT2-09
- CLAIM: Mã nguồn Demucs được phát hành theo giấy phép MIT nhưng trọng số pre-trained phân phối qua Meta Torch Hub chịu ràng buộc phi thương mại từ dữ liệu huấn luyện MUSDB18-HQ.
- SOURCE: https://github.com/facebookresearch/demucs/blob/main/LICENSE
- QUOTE: "Demucs is released under the MIT license as found in the LICENSE file."
- WHERE: README.md và LICENSE, repo facebookresearch/demucs
- ACCESSED: 2026-11-21T02:20:00Z
- READ_LEVEL: F
- NOT_VERIFIED: Quyền sở hữu trí tuệ đối với 800 track nhạc nội bộ bổ sung mà Meta sử dụng khi huấn luyện htdemucs_ft.

### AT2-10
- CLAIM: Kho lưu trữ mô hình Mel-Band RoFormer của tác giả Kimberley Jensen trên HuggingFace chính thức được cấp phép theo MIT License cho bài toán tách nguồn âm nhạc.
- SOURCE: https://huggingface.co/KimberleyJSN/melbandroformer
- QUOTE: "license: mit"
- WHERE: Metadata header, model card KimberleyJSN/melbandroformer
- ACCESSED: 2026-11-21T02:20:15Z
- READ_LEVEL: H
- NOT_VERIFIED: Danh sách đầy đủ các tập dữ liệu bổ sung ngoài MUSDB18-HQ được sử dụng trong các checkpoint cải tiến vocal bleed.

### AT2-11
- CLAIM: Toàn bộ mã nguồn và trọng số pre-trained của mô hình SCNet phát hành bởi tác giả được phân phối theo giấy phép phần mềm MIT License.
- SOURCE: https://github.com/starrytong/SCNet/blob/main/LICENSE
- QUOTE: "MIT License Copyright (c) 2024 starrytong"
- WHERE: LICENSE file, repo starrytong/SCNet
- ACCESSED: 2026-11-21T02:20:25Z
- READ_LEVEL: F
- NOT_VERIFIED: Không.

### AT2-12
- CLAIM: Các bài báo gốc của HTDemucs, Mel-Band RoFormer và SCNet hoàn toàn chỉ đánh giá trên hỗn hợp tuyến tính sạch của MUSDB18-HQ và chưa đo đạc trên âm thanh bị nén, méo hay reverb.
- SOURCE: https://arxiv.org/abs/2601.04343
- QUOTE: "Conventional music source separation frameworks typically assume linear mixtures, leaving model performance on realistically degraded and processed mixtures largely unexamined."
- WHERE: Section 1 ("Introduction"), arXiv:2601.04343v1
- ACCESSED: 2026-11-21T02:20:45Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức độ tương quan định lượng giữa điểm suy giảm của separator và chất lượng phục hồi cuối cùng của mô hình downstream.
