# Đo sai lệch giọng với stem thu gốc

**Trước khi thử, 22/11/2026.** Nếu bộ tách cho hai stem khác nhau trước và sau vòng codec, hướng thay đổi so với giọng thu gốc còn chưa biết. Một bản sau codec thậm chí có thể gần giọng gốc hơn dù nó khác bản tách từ phối sạch. MUSDB18-HQ cung cấp cả bản phối stereo lẫn các nguồn gốc, nên có thể đo trực tiếp hai khoảng cách trên cùng một bài. Các đoạn của SC203 đến từ phần `train` của MUSDB18-HQ. Độ chính xác của bộ tách trên nhạc ngoài tập huấn luyện của chính nó là một câu hỏi riêng. [Bản phát hành MUSDB18-HQ](https://zenodo.org/records/3338373)

SigSep ghi nhận tiếng nhạc cụ lọt vào stem giọng của *Hop Along – Sister Cities*. Giữ chú thích này khi đọc kết quả theo bài. Le Roux và cộng sự phân tích việc cho phép biến đổi tham chiếu khi tính SDR có thể đổi cách đánh giá một hệ thống. Với câu hỏi về cả mức âm và hình dạng tín hiệu, C1 giữ khoảng cách stereo ở gain gốc đã dùng trong dự án. [Đính chính của SigSep](https://sigsep.github.io/datasets/musdb.html#errata) · [Le Roux và cộng sự, *SDR – half-baked or well done?*](https://arxiv.org/abs/1811.02508) · [Công thức khoảng cách SC203](../../../../scripts/v29/localisation_metric_helpers.py)

**Sau khi kiểm danh mục, 22/11/2026.** Bảng C3-v35-026 có 40 mã bài, 40 đường dẫn stem gốc, 30 tên nghệ sĩ và một bài mang chú thích của SigSep. Bảng ghi 1.323.000 khung stereo ở 44,1 kHz cho từng đoạn. Độ hoạt động của giọng trên đoạn dùng để chấm phải đo từ stem gốc trên Kaggle. C1-161 vì thế ghi đủ 40 mã bài rồi báo riêng số đoạn có giọng đủ năng lượng và số cặp đo được. Dấu của chênh lệch tới giọng gốc là kết quả thực nghiệm còn mở ở thời điểm đăng ký. [Danh mục đã kiểm](../../../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv) · [Phép so C1-161](../../../v33/EXT_SCOPE.md#c1-161)

## Dữ liệu huấn luyện của ba bộ tách đã khóa

Hai nhà phát hành ghi MUSDB trong dữ liệu huấn luyện của đúng checkpoint SC203 dùng. Bảng đối chiếu dựa trên tên model được nạp và tệp trọng số trong cấu hình v29. [Trình nạp v29](../../../../scripts/v29/separator_adapters.py) · [Các checkpoint đã khóa](../../../../src/lanes/c3/eval/separator_pins.json)

| Bộ tách trong SC203 | Bằng chứng cho đúng trọng số |
|---|---|
| HTDemucs, `955717e8-8726e21a.th` | Cấu hình `htdemucs` ánh xạ tới `955717e8`. Meta mô tả bản này được huấn luyện trên MUSDB-HQ cùng dữ liệu bổ sung. [Ánh xạ của Meta](https://github.com/facebookresearch/demucs/blob/v4.0.1/demucs/remote/htdemucs.yaml) · [Mô tả huấn luyện](https://github.com/facebookresearch/demucs/blob/v4.0.1/README.md) |
| SCNet-small, `scnet_checkpoint_musdb18.ckpt` | Danh mục chỉ đúng tệp trọng số của bản Small. Bản phát hành v.1.0.6 ghi đã huấn luyện trên MUSDB18. [Danh mục trọng số](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/1523206d12a521bdb20673726562524cf0f9635b/docs/pretrained_models.md) · [Bản phát hành](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/tag/v.1.0.6) |
| Mel-Band RoFormer, `MelBandRoformer.ckpt` | Thẻ tại revision SC203 dùng ghi giấy phép MIT. Dữ liệu huấn luyện của checkpoint này còn chưa xác minh. [Thẻ của KimberleyJSN tại ac9b061](https://huggingface.co/KimberleyJSN/melbandroformer/blob/ac9b0614ab3cd7f77219e18ba494dfd93956c348/README.md) |

Danh mục EXT lấy bài từ phần `train` của MUSDB18-HQ. Bằng chứng về hai bộ tách xác định bộ dữ liệu ở cấp bộ sưu tập. Mức độ từng checkpoint đã thấy từng bản thu còn mở. C1 sẽ diễn giải sai số tuyệt đối trên đúng panel và dùng hiệu trong cùng bài, cùng bộ tách để mô tả thay đổi sau vòng codec. [Bản phát hành MUSDB18-HQ](https://zenodo.org/records/3338373)
