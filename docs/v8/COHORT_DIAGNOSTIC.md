# Thành phần cohort R2 — kiểm metadata trước kết quả

Cohort đã khóa gồm 474 clip từ 474 nguồn, so với official test 7000 clip/1000 nguồn. Mỗi nguồn của ta xuất hiện một lần; official test có bảy biến thể/nguồn. Không đọc score/audio mới, không đổi cohort hoặc trọng số phán bảng.

Tỷ lệ dưới đây tính trên clip. Một clip có thể mang nhiều thuộc tính; các tỷ lệ thuộc tính không cộng thành 100%. Chênh lệch thành phần là sai khác protocol đã kiểm, **chưa chứng minh** nó gây ra sai khác metric. Không dùng bảng này làm lý do bỏ qua cổng F nếu R2 không khớp.

## Thuộc tính

| Mục | Official n/7000 | Cohort n/474 | Official % | Cohort % | Chênh điểm % |
| --- | ---: | ---: | ---: | ---: | ---: |
| airy | 222 | 18 | 3.171 | 3.797 | +0.626 |
| big | 389 | 21 | 5.557 | 4.430 | -1.127 |
| boom | 267 | 14 | 3.814 | 2.954 | -0.861 |
| bright | 361 | 21 | 5.157 | 4.430 | -0.727 |
| clarity | 346 | 28 | 4.943 | 5.907 | +0.964 |
| clip | 1143 | 74 | 16.329 | 15.612 | -0.717 |
| comp | 1194 | 85 | 17.057 | 17.932 | +0.875 |
| dark | 372 | 36 | 5.314 | 7.595 | +2.281 |
| mic | 556 | 33 | 7.943 | 6.962 | -0.981 |
| mix | 763 | 61 | 10.900 | 12.869 | +1.969 |
| mud | 382 | 22 | 5.457 | 4.641 | -0.816 |
| punch | 453 | 40 | 6.471 | 8.439 | +1.967 |
| real | 1096 | 75 | 15.657 | 15.823 | +0.166 |
| small | 428 | 32 | 6.114 | 6.751 | +0.637 |
| stereo | 1044 | 66 | 14.914 | 13.924 | -0.990 |
| vocal | 316 | 22 | 4.514 | 4.641 | +0.127 |
| volume | 404 | 27 | 5.771 | 5.696 | -0.075 |
| warm | 414 | 27 | 5.914 | 5.696 | -0.218 |
| xband | 850 | 64 | 12.143 | 13.502 | +1.359 |

## Số degradation theo metadata

| Mục | Official n/7000 | Cohort n/474 | Official % | Cohort % | Chênh điểm % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 4000 | 260 | 57.143 | 54.852 | -2.291 |
| 2 | 2000 | 136 | 28.571 | 28.692 | +0.121 |
| 3 | 1000 | 78 | 14.286 | 16.456 | +2.170 |

## Nhóm metadata

| Mục | Official n/7000 | Cohort n/474 | Official % | Cohort % | Chênh điểm % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Amplitude | 433 | 25 | 6.186 | 5.274 | -0.911 |
| Amplitude+Dynamics | 68 | 4 | 0.971 | 0.844 | -0.128 |
| Amplitude+Dynamics+EQ | 123 | 12 | 1.757 | 2.532 | +0.775 |
| Amplitude+Dynamics+Reverb | 47 | 4 | 0.671 | 0.844 | +0.172 |
| Amplitude+Dynamics+Stereo | 12 | 1 | 0.171 | 0.211 | +0.040 |
| Amplitude+EQ | 305 | 15 | 4.357 | 3.165 | -1.193 |
| Amplitude+EQ+Reverb | 252 | 22 | 3.600 | 4.641 | +1.041 |
| Amplitude+EQ+Stereo | 67 | 3 | 0.957 | 0.633 | -0.324 |
| Amplitude+Reverb | 152 | 10 | 2.171 | 2.110 | -0.062 |
| Amplitude+Reverb+Stereo | 30 | 3 | 0.429 | 0.633 | +0.204 |
| Amplitude+Stereo | 58 | 2 | 0.829 | 0.422 | -0.407 |
| Dynamics | 549 | 34 | 7.843 | 7.173 | -0.670 |
| Dynamics+EQ | 329 | 33 | 4.700 | 6.962 | +2.262 |
| Dynamics+EQ+Reverb | 239 | 18 | 3.414 | 3.797 | +0.383 |
| Dynamics+EQ+Stereo | 70 | 4 | 1.000 | 0.844 | -0.156 |
| Dynamics+Reverb | 128 | 10 | 1.829 | 2.110 | +0.281 |
| Dynamics+Reverb+Stereo | 30 | 2 | 0.429 | 0.422 | -0.007 |
| Dynamics+Stereo | 52 | 3 | 0.743 | 0.633 | -0.110 |
| EQ | 1756 | 114 | 25.086 | 24.051 | -1.035 |
| EQ+Reverb | 608 | 37 | 8.686 | 7.806 | -0.880 |
| EQ+Reverb+Stereo | 130 | 9 | 1.857 | 1.899 | +0.042 |
| EQ+Stereo | 207 | 18 | 2.957 | 3.797 | +0.840 |
| Reverb | 967 | 70 | 13.814 | 14.768 | +0.954 |
| Reverb+Stereo | 93 | 4 | 1.329 | 0.844 | -0.485 |
| Stereo | 295 | 17 | 4.214 | 3.586 | -0.628 |

## Cờ hidden_clipping

| Mục | Official n/7000 | Cohort n/474 | Official % | Cohort % | Chênh điểm % |
| --- | ---: | ---: | ---: | ---: | ---: |
| False | 6547 | 448 | 93.529 | 94.515 | +0.986 |
| True | 453 | 26 | 6.471 | 5.485 | -0.986 |

## Kiểm độc lập và giới hạn

Đối chiếu từng row cohort với catalog gốc; 38 ô đếm thuộc tính được tính lại bằng vòng membership riêng, đồng thời so số đếm cohort với selection.json đã khóa. Không có waveform hay score mới nên replay metric N/A.

- Tập con không thay thế full official test; CI bootstrap không loại bỏ sai khác thành phần.
- Số degradation và hidden_clipping là nhãn metadata, không phải thang mức độ tổn hại đã được kiểm bằng người nghe.
- Không suy ra chất lượng từ tần suất thuộc tính hoặc lựa chọn một biến thể/nguồn.
- Không chọn lại mẫu, reweight kết quả chính hoặc nới ngưỡng sau khi đọc bảng này.
- Chỉ phân tích nguyên nhân cụ thể khi có kết quả được kiểm; giả thuyết chưa kiểm phải ghi là giả định.

Receipt: `outputs/v8_20261107T051659Z/cohort-diagnostic.json`, SHA256 `c75edc01cd2bbd107887b07a796387fd155e7105d0339b561136c7cfdbde8a6f`.
