# Chẩn đoán ca 215 DT0

Đã chạy `python scripts/diagnose_failure.py --pilot-root <original-pilot>`
trên WAV pilot giữ nguyên; không suy luận mới trong phép chẩn đoán này,
không dịch waveform, fit gain, thay metric hoặc sửa ngưỡng.

## Bước nào gây mức giảm

| So sánh | Δ SI-SDR dB | Δ SNR dB | Δ LSD dB |
|---|---:|---:|---:|
| pre−base | −0,006648 | +0,005019 | −0,004169 |
| post−base | −11,458911 | +4,900561 | −0,140141 |
| full−pre | −11,438436 | +4,896914 | −0,136260 |
| full−post | +0,013826 | +0,001371 | −0,000289 |
| full−base | −11,445084 | +4,901932 | −0,140430 |

**Trong bốn nhánh cố định của clip này, mức giảm SI-SDR đi cùng bước dereverb
sau tách**, cả khi có và không có denoise. Denoise trước tách gần trung tính.
Đây là đối chứng theo module của clip, không chứng minh dereverb luôn hại.

## Vì sao SI SDR giảm trong khi SNR và LSD tốt lên

Tương quan zero-lag với target giảm từ0,150355 (base) xuống0,040688 (full).
Năng lượng phần chiếu lên target giảm241,689→3,186, trong khi năng lượng
phần dư giảm10449,404→1921,092. Thành phần tương quan target giảm mạnh hơn
phần dư, nên tỷ lệ SI-SDR giảm. SNR và LSD lại cải thiện khi tổng năng lượng
sai lệch/biên độ phổ giảm. SI-SDR bất biến gain, nên không thể giải thích chỉ
bằng giảm volume.

RMS base −19,164465 dBFS, full −26,612008 dBFS: giảm7,447543 dB, chưa vượt
ngưỡng guard10 dB. Guard vì vậy không bỏ đầu ra dereverb; không sửa ngưỡng
sau khi thấy ca xấu.

Dải2000–8000Hz: công suất base cao hơn target8,216549 dB, full thấp hơn
4,645724 dB; cosine pha có trọng số giảm0,934967→0,787271. Dải8000–22050Hz:
+3,686517→−12,064093 dB. Điều này phù hợp với mất thành phần phổ và mất
khớp pha/tương quan, nhưng không phân biệt chắc chắn xóa backing vocals,
loại room/reverb, hay lệch pha do xử lý. Không gọi đó là mất11,4dB chất lượng
nghe khi chưa có thí nghiệm nghe.

Peak cross-correlation trong cửa sổ±100ms ở lag15 mẫu cho base/pre và14 mẫu
cho post/full (khoảng0,34/0,32ms). Chỉ ghi diagnostic; không áp dụng độ trễ
để sửa điểm. Một thông số lag không chứng minh đã giải thích hết sai pha.

Nguồn: [metrics.csv](../results/v2/failure-diagnostics-20261102/metrics.csv),
[contrasts.csv](../results/v2/failure-diagnostics-20261102/contrasts.csv),
[bands.csv](../results/v2/failure-diagnostics-20261102/bands.csv).
Phổ Welch giữ trong results/v2/pilot-reanalysis/215_DT0_spectrum.png.
Ablation đảo thứ tự mới được báo riêng sau khi đủ12clip, không thay pilot.
