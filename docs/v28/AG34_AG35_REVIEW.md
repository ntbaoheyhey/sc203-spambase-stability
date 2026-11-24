# AGR34/AGR35 — kiểm độc lập và đóng sau một vòng sửa

Đã đọc nguồn ngày 18/11/2026 UTC. Hai bản nhập giữ nguyên byte tại `docs/v26/ag_import/20261118_v28b/`; SHA256 và cách lấy mẫu được ghim trong `outputs/v28/provenance/ag34_ag35_import.json`. Vòng sửa giao nộp 1/1 đã dùng. Kiểm ba claim đã lấy mẫu cho mỗi file; không mở vòng sửa thứ hai, không coi SELF_CHECK của A là chứng cứ.

## AGR34: chưa có bằng chứng lỗi SkipChunk tổng quát

| Mẫu | Nguồn gốc và phần thực đọc | Kết luận hẹp được giữ | Phần bị loại |
|---|---|---|---|
| C-05, ACE-Step | [Issue 1235](https://github.com/ace-step/ACE-Step-1.5/issues/1235), tạo 04/06/2026; Summary, Failure, Runtime Profiles, Source Findings; người báo ghim `dce621408bee8c31b4fcf4811682eb9359e1bc94` | Có báo cáo stall khi decode trên GPU 6 GB; issue nêu cấu hình chunk qua biến môi trường | Không phải fix đã xác nhận: cả cấu hình offload/CPU VAE được báo vẫn thất bại; issue đóng `not_planned`/stale. Không phải bằng chứng chunk dư như SC203 |
| C-03, MusicGen | [Issue 531](https://github.com/facebookresearch/audiocraft/issues/531), tạo 27/01/2025; toàn body và [comment 2999642816](https://github.com/facebookresearch/audiocraft/issues/531#issuecomment-2999642816) | Có câu hỏi của người dùng về giữ tempo/chords; chỉ là báo cáo cộng đồng | Không thấy đề xuất sửa bằng stateful token trong nguồn đã mở. Tìm issue với `tempo` và `stateful` không cung cấp bằng chứng cho cơ chế/khắc phục mà A ghi; không kết luận nguồn đó không tồn tại |
| C-01, Stable Audio | [autoencoders.py](https://github.com/Stability-AI/stable-audio-tools/blob/main/stable_audio_tools/models/autoencoders.py), blob `76e98d69f0b6e795096d83eeebe1710d95e19e64`; thân và docstring `AudioAutoencoder.decode_audio` | Code cảnh báo overlap bằng 0 có thể gây discontinuity; implementation đang đọc cắt nửa overlap ở các cạnh trong | Không phải bằng chứng một issue Stable Audio Open đã được sửa bằng OLA/crossfade. Không dùng tên mô hình hoặc repo chung thay issue/commit của fix |

Các URL grounding trong A không có issue ID/commit rõ; nguồn canonical phía trên do Codex tự tìm, không xác nhận A đã mở chính các nguồn này. C-02/C-04 không được nhận do chưa kiểm. Không có claim nào trong mẫu chứng minh cùng lỗi chunk dư đã được xác nhận ở model thứ hai; K7 và generality vẫn theo gate.

## AGR35: giữ facts đúng theo edition, loại lịch cũ và claim thiếu nguồn

| Mẫu | Nguồn và phần thực đọc | Kết luận |
|---|---|---|
| ISMIR | [Author Guidelines 2026](https://ismir2026.ismir.net/authors/author-guidelines), Submission Requirements/Paper Length | PASS hẹp: 6 trang nội dung, thêm trang references và các statement được phép. Chỉ đúng edition 2026; không tự chuyển sang 2027. Supplemental code không đồng nghĩa artifact evaluation track |
| WASPAA | [CFP 2025](https://waspaa.com/waspaa25/call-for-papers/), Submission of Papers; [trang 2027](https://waspaa.com/), Welcome/Tentative schedule | PASS hẹp: 4 trang kỹ thuật + trang thứ 5 chỉ references cho 2025; có edition 2027. A chưa đưa lịch kế tiếp dù đã được yêu cầu; không gán page limit 2025 cho 2027 |
| JAES | [Journal Author Guidelines](https://aes.org/publications/journal-author-guidelines/), Publication Policy/Preparing a Manuscript | Không tìm được quy tắc “8 trang recommended” trong phần nguồn chính thức đã mở; loại claim này. Không nhận 8 là hard limit. PDF template không mở được qua công cụ nên không tự coi snippet tìm kiếm là đã đọc PDF |

Không dùng các hàng ICASSP/Interspeech/TASLP chưa được lấy mẫu như facts đã kiểm. Bảng A không đủ làm kế hoạch nộp bài: thiếu URL, thời điểm đọc, timezone và dùng edition đã qua. Tất cả claim artifact “No/N/A” chưa có nguồn trực tiếp đều không được nhận.

## Bổ sung độc lập: cửa sổ nộp được công bố

Đây là metadata kế hoạch, không lựa chọn venue hay lịch chạy thí nghiệm. Mục tiêu xếp hạng vẫn theo `VENUE_EVIDENCE.md`; không suy ranking từ CFP.

| Venue | Thông tin trực tiếp đã đọc | Page limit / artifact còn phải kiểm |
|---|---|---|
| ICASSP 2027 | [CFP](https://2027.ieeeicassp.org/call-for-papers/), Important Dates: full paper 23/09/2026 đã qua; journal presentation 06/01/2027 dành cho bài đã xuất bản/được nhận | Chưa xác nhận trong lần đọc này; không coi journal presentation là cửa nộp bài mới SC203 |
| Interspeech 2027 | [CFP](https://interspeech2027.org/calls/call_for_papers/): paper 09/02/2027, update 16/02, rebuttal 13–20/04; timezone chưa ghi ở phần đã mở | Regular 4+2 trang references/acknowledgments; long 8+2. Artifact evaluation chưa được xác nhận. Scope speech cần cân nhắc riêng |
| ISMIR 2027 | [Trang chính thức](https://ismir2027.ismir.net/), Important dates: abstract 09/03/2027, full 16/03/2027, đều tentative; timezone chưa công bố trong phần đã mở | CFP/page limit/artifact chưa xác nhận; không sao chép quy định 2026 |
| WASPAA 2027 | [Trang chính thức](https://waspaa.com/): abstract 14/04/2027, full 21/04/2027, tentative; timezone chưa ghi | Page limit/artifact chưa xác nhận cho 2027 |
| TASLP | [SPS Information for Authors](https://signalprocessingsociety.org/publications-resources/information-authors/), Manuscript Submission/Length; liên kết từ trang TASLP: nộp journal thông thường, không deadline hội nghị | Đã kiểm độc lập ngoài mẫu: regular initial tối đa 13 trang gồm references, revised 16; supplemental riêng. Có supplementary code/data, chưa chứng minh artifact evaluation track riêng |
| JAES | Hướng dẫn có hệ thống nộp journal trực tuyến; không đưa deadline hội nghị vào hàng này | Không dùng 8 trang từ A; artifact track chưa xác nhận |

Kết luận hồ sơ paper không đổi: cần verdict K scale và bằng chứng tổng quát trước khi cam kết venue. File này đóng việc kiểm AGR34/35, không mở lại correction hoặc thí nghiệm.
