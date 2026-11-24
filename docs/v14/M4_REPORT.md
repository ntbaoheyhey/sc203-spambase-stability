# M4 - phân tích trên dữ liệu hiện có

## Verified - Đã chạy

375 dòng trung bình, 312 dòng frontier, 95 dòng nhóm. v5-64, v7b-F1-48 và M3-pilot dùng cùng 64 nguồn, được báo riêng; 48 là số cấu hình, không phải số nguồn. CI bootstrap nguồn 10.000 lần seed13007. Frontier raw mean không tương đương vượt gate Pareto đã khóa.

Không dùng test83 hoặc test cũ để chọn. Oracle/target dùng target chỉ là cận trên; SI-SDR target tự so sánh không hữu hạn nên để trống, không đặt100 dB.

## Toàn bộ nhóm, không chọn nhóm đẹp

Mỗi ô: số nguồn copy thắng / n; Δ có hướng dương là copy tốt hơn. CI đầy đủ ở CSV đã ghim; n<8 chỉ mô tả. Cụm group/specific có thể chồng nhau, không cộng thành n độc lập.

|Nhóm|n|mel↑|MR↓|LSD↓|SI↑|PQ↑|
|---|---:|---|---|---|---|---|
|all|64|64/64; Δ=0.2928|48/64; Δ=0.2102|53/64; Δ=5.8390|47/64; Δ=5.1008|28/64; Δ=-0.0923|
|bin:0.1_to_0.3|12|12/12; Δ=0.3006|12/12; Δ=0.4983|12/12; Δ=8.1890|12/12; Δ=11.2961|4/12; Δ=-0.2482|
|bin:0.3_to_1|48|48/48; Δ=0.2920|35/48; Δ=0.1610|38/48; Δ=5.3831|32/48; Δ=2.0547|21/48; Δ=-0.0666|
|bin:ge_1|3|3/3; Δ=0.2818|0/3; Δ=-0.2606|2/3; Δ=3.0175|2/3; Δ=23.4535|2/3; Δ=0.0594|
|bin:lt_0.1|1|1/1; Δ=0.2664|1/1; Δ=0.5241|1/1; Δ=7.9828|1/1; Δ=21.9108|1/1; Δ=0.0919|
|group:Dynamics|32|32/32; Δ=0.3018|18/32; Δ=0.0934|24/32; Δ=4.6080|26/32; Δ=6.9494|14/32; Δ=-0.1265|
|group:EQ|32|32/32; Δ=0.2837|30/32; Δ=0.3269|29/32; Δ=7.0699|21/32; Δ=3.2522|14/32; Δ=-0.0581|
|specific:airy|1|1/1; Δ=0.2517|1/1; Δ=0.4671|1/1; Δ=9.3247|1/1; Δ=12.5464|1/1; Δ=0.0596|
|specific:boom|3|3/3; Δ=0.3867|3/3; Δ=0.3977|3/3; Δ=8.6559|2/3; Δ=2.0105|1/3; Δ=-0.1183|
|specific:bright|4|4/4; Δ=0.2920|4/4; Δ=0.3778|4/4; Δ=6.9871|4/4; Δ=15.0515|1/4; Δ=0.0029|
|specific:clarity|1|1/1; Δ=0.0844|1/1; Δ=0.0641|0/1; Δ=-2.5008|1/1; Δ=2.7605|0/1; Δ=-0.4465|
|specific:comp|24|24/24; Δ=0.3057|10/24; Δ=-0.0451|16/24; Δ=3.1862|18/24; Δ=6.7827|11/24; Δ=0.0036|
|specific:dark|3|3/3; Δ=0.3190|3/3; Δ=0.4047|3/3; Δ=8.1817|3/3; Δ=12.9788|3/3; Δ=0.0880|
|specific:mic|3|3/3; Δ=0.2844|2/3; Δ=0.2871|2/3; Δ=6.5573|2/3; Δ=-2.9638|2/3; Δ=0.0510|
|specific:mud|4|4/4; Δ=0.3053|3/4; Δ=0.1527|4/4; Δ=6.0622|0/4; Δ=-3.9100|1/4; Δ=-0.2845|
|specific:punch|8|8/8; Δ=0.2902|8/8; Δ=0.5090|8/8; Δ=8.8736|8/8; Δ=7.4496|3/8; Δ=-0.5166|
|specific:vocal|3|3/3; Δ=0.1596|3/3; Δ=0.2794|2/3; Δ=3.1984|1/3; Δ=-1.1578|1/3; Δ=0.0123|
|specific:warm|4|4/4; Δ=0.2710|4/4; Δ=0.4416|4/4; Δ=10.1164|3/4; Δ=2.0248|3/4; Δ=0.0591|
|specific:xband|6|6/6; Δ=0.3035|6/6; Δ=0.3225|6/6; Δ=7.8286|4/6; Δ=0.5823|1/6; Δ=-0.1136|

SonicMaster có mean MR-STFT tốt hơn trong specific:comp, nhưng CI chênh lệch chứa zero; nhóm severity≥1 có ba nguồn, nên không gọi xác nhận. Các nhóm nhỏ clarity/mud/mic/vocal cũng có trục model tốt hơn; tất cả được hiển thị ở bảng. Nhóm punch có PQ model tốt hơn, không suy fidelity hoặc generalization. Nhãn severity dựa RMS(input-target)/RMS(target), độc lập về định nghĩa với metric nhưng cùng target nên không độc lập thống kê.

## FAD và kiểm độc lập

FAD-CLAP vẫn **P13 FAIL** do lệch embedding 0,000107280921027 > 0,0001. CLAP cache cho Copy tốt hơn, MFCC diagnostic cho SonicMaster tốt hơn; không lấy MFCC thay metric khóa hoặc gọi nó là predictor cảm nhận đã được xác nhận. FAD theo n={16,24,32,48,64}, 200 paired bootstrap/size là độ nhạy empirical có replacement, không sửa bias quần thể.

`fad-stability/result.json`: 200/4000 giá trị (5%) được tính lại bằng SciPy centered SVD, sai số tối đa 3,638e-11 <1e-7. `independent-m4/result.json`: 16/312 dòng mean metric paired (5,13%), 14/95 dòng no-op (14,74%), 4/63 dòng FAD (6,35%), gồm đầy đủ thống kê trong từng dòng chọn. Scalar math.fsum/percentile riêng đạt sai số tối đa1,777e-15; FAD tối đa6,662e-16. Không shared fitting, nhưng cùng input/cache/learned weights; chỉ kiểm phần thống kê, không chữa P13 hay xác thực perception. Coverage không phải 5% waveform mới; audit waveform/PQ kế thừa v12 được ghi riêng.

Bootstrap empirical của 64/64 thắng mel cho CI[1,1]; đó là suy biến do không có thất bại trong sample, không bảo đảm xác suất quần thể bằng1. Khi chỉ một nguồn trong nhóm, CI suy biến cũng không chứng minh chắc chắn.

## Assumed - Diễn giải còn cần kiểm

No-op thắng có thể do phần lớn input đã gần target, metric phạt biến đổi hợp lệ hoặc model làm sai nội dung. Bảng hiện tại không phân biệt nguyên nhân. Cần dữ liệu mới và [nghe thử](LISTENING_DESIGN.md). Không có người nghe, R2 đầy đủ hay method improvement trong v14. Mọi nhóm là exploratory; CI pointwise, không claim subgroup significance sau multiple testing.
