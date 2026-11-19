# D11 — ba mẫu nguồn không xác minh được

Nhập nguyên bytes SHA256 `77538d4f1f2a76899c4282330d29d9fedba43426bc9a1ed046244b79fc0f061c`; mẫu4/9/3 bằng `random.Random(fileSHA).sample(range(1,11),3)`. [Bản A](imports/D11_GENERALITY_CANDIDATES_FACTS.md). Kiểm19/11/2026 UTC.

| Claim | Exact source đã mở | Kết quả |
|---|---|---|
| 4 python-audio-separator | [commit0937a0e](https://github.com/nomadkaraoke/python-audio-separator/commit/0937a0e1c258f7004f141ae9178ad8dbcc393d28), raw README cùng SHA | Cả hai404; chưa xác minh pin, command, weight licence hoặc T4 claim. |
| 9 MP-SENet | [commit7cb4c3d](https://github.com/yxlu-0102/MP-SENet/commit/7cb4c3d4212ecb8b3dbef9e8f17a9420015ce0cf), raw README cùng SHA | Cả hai404; chưa xác minh command, licence, VRAM hay support. |
| 3 MDX-Net | [commit04a11f2](https://github.com/kuielab/mdx-net/commit/04a11f2d59cfdf9c7c258d46fb5ccf8664b4c731), raw predict.py cùng SHA | Cả hai404; chưa xác minh loop/quote hoặc VRAM. |

Không suy404 là repo/model không tồn tại. Không nhận bảng HIGH, self-check hoặc câu tất cả10model chạy T4 làm evidence. Caption/README không chứng minh checkpoint licence hoặc actual hardware fit; input coverage không tự chứng minh redundant valid output. Giao đúng correction1/1, giữ ba mẫu, yêu cầu exact nguồn truy cập được hoặc UNKNOWN. Không đổi ba model H3 đã khóa bằng nguồn độc lập; D11 không chọn model.
