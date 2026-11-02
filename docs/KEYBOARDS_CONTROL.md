# Kiểm tra keyboards với mẫu đối chứng validation

Đã chạy `python scripts/run_keyboard_control.py` trên CPU fp32, 4 threads,
chunk 5 giây, overlap 50%, với checkpoint giữ nguyên. Thời gian thực:
56,709185 giây. Commit mã tại lúc chạy: `3f96a73`.

## Stem gốc và hỗ trợ của mô hình

Mẫu đối chứng được chọn trước khi nghe hoặc đo: filename target đầu tiên
trong archive MSRBench, `Keyboards/target/0.flac`, mixture `0_DT0.flac`.
Target có RMS −28,601835 dBFS ở 48 kHz; sau resample về 44,1 kHz là
−28,600192 dBFS. Vì vậy target của **mẫu đối chứng** có tín hiệu.

Upstream đã pin hỗ trợ keyboards: `ans.py` dùng `key_mss.pth`, config có
`target_stem: Kbs`, code chuyển mô hình chọn head index 5. Adapter nạp
weights với strict=True. SHA256 checkpoint:
`09ec2bcde2f2cbc0001ef444c4854562bdebd8cf62e34d09311da8fc594090a3`.

| Nhánh đối chứng | RMS dBFS | SI-SDR dB | Peak |
|---|---:|---:|---:|
| Target | −28,600192 | Không áp dụng | 0,28411630 |
| key_mss trực tiếp | −23,467943 | −5,242081 | 0,48927611 |
| denoise rồi key_mss | −23,476236 | −5,233779 | 0,48920405 |

Hai output đều hữu hạn, đúng 441.000 mẫu và không gần im lặng. Điều này
bác bỏ khả năng adapter/checkpoint luôn trả về im lặng trên mọi input.
**SI-SDR vẫn âm**, nên không dùng output không im lặng để kết luận đã tách
keyboards chính xác. Không thay weights, gain hoặc ngưỡng để cải thiện điểm.

## Giới hạn với demo gốc

Demo `nb_Vocals_054` vẫn có keyboards RMS −102,309422 dBFS. Metadata không
cung cấp reference keyboards được xác minh cho chính mixture đó. Kiểm tra
189 keyboard-mixture LFS entries không tìm được encoded input trùng hệt;
không loại trừ cùng PCM được encode khác. Đây chỉ là tra cứu tệp đầu vào,
không dùng hash để suy song ID.

Chưa phân biệt được keyboards không có trong demo với lỗi bỏ sót/rò rỉ của
mô hình. Positive control không thay thế ground truth của demo. Giữ nguyên
WAV gần im lặng; E2 ghi nhận lỗi có số liệu, còn E1 vẫn FAIL.

Nguồn: [measurements.csv](../results/v2/keyboards-control-20261102/measurements.csv),
[selection.json](../results/v2/keyboards-control-20261102/selection.json),
[run.json](../results/v2/keyboards-control-20261102/run.json),
[demo reference lookup](../results/v2/keyboards-control-20261102/demo_reference_search.json).
