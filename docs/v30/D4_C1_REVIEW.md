# D4-C1 — đóng vòng sửa duy nhất, giữ phần có nguồn

Đã nhập nguyên bytes, SHA256 `ef447054820f9380ad858b1a4c8538e947ebf5639be858bd450a6e7eeaaffe06`; kiểm lại mẫu1/2/4. Không nhận SELF_CHECK làm evidence.

| Claim | Kiểm độc lập | Kết luận sử dụng |
|---|---|---|
| 1 | [Demucs4.0.1 separate.py](https://github.com/facebookresearch/demucs/blob/v4.0.1/demucs/separate.py#L200), dòng200–215: lấy vocal ra, cộng các native stems còn lại. [README](https://github.com/facebookresearch/demucs/blob/v4.0.1/README.md#separating-tracks) cũng nói trộn sau khi tách đầy đủ. | Bác attribution residual cho cấu hình được dẫn. Đại số mixture−vocal vẫn đúng cho chế độ SC203 đã định nghĩa; không chứng minh Demucs mặc định như vậy. |
| 2 | Exact [revision a1b2c3d của MSS](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/a1b2c3d/README.md) trả404. A không cung cấp nguồn cụ thể khác cho yêu cầu clamp input. | UNSUPPORTED, loại. Không suy amplitude>1 gây saturation của STFT. |
| 4 | Demucs README4.0.1, phần Separating tracks, và [audio.py](https://github.com/facebookresearch/demucs/blob/v4.0.1/demucs/audio.py#L220) mô tả rescale/clamp khi lưu output. Path htdemucs/inference.py A nêu không là nguồn đã xác minh. | PARTIAL: chỉ nhận xử lý clipping khi export output, không khẳng định bắt buộc clamp trước inference hoặc quan hệ causal với native resum/DC. |

Claims3/5/6 thiếu nguồn đầy đủ và không được dùng. Native vocal, residual ruling, floor, diagnostic1592523 và mọi gate không đổi. Correction1/1 CLOSED, không C2. [Receipt và SHA nguồn đã mở](../../outputs/v30/provenance/d4_c1_review.json). Hàng tiếp của A là D6→D7→D9→D10→D8→D5.
