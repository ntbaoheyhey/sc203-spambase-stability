# Nguồn vocals có target và khả năng mở rộng

Kiểm kê ngày 2026-11-02 các nguồn MSR/MSS công khai liên quan đã kiểm tra;
không tuyên bố đã vét hết mọi dataset tồn tại. Không cộng tổng giữa các
nguồn vì có thể dùng lại cùng bài. Counts từ metadata không chứng minh
vocal luôn hoạt động hoặc clip không chồng lấn.

| Nguồn | Cặp/track vocals có thể kiểm | Bài gốc đã nhận diện | License và khả năng dùng |
|---|---|---|---|
| MSRBench | 250 source clips ×13 điều kiện =3250 cặp; mỗi điều kiện 250 | Chưa xác minh cardinality bài, chỉ nhãn 0–249 | CC BY-NC4.0; raw target đúng MSR; chưa đủ song mapping cho xác nhận |
| Challenge non-blind | 125 cặp vocals | Chưa xác minh | CC BY-NC4.0; thiếu song ID |
| Challenge streaming | 16 cặp vocals | Chưa xác minh | CC BY-NC4.0; dưới tối thiểu30 clip, không nhân bản để bù |
| RawStems archive gốc | 3889 raw vocal tracks, chưa enumerate số clip10s không chồng | 489 thư mục bài; archive có440 official-train và49 official-test | Card ghi see-original-files, theo quyền gốc Cambridge; chưa duyệt license từng bài, không mặc định Apache annotation là license audio |
| RawStems msr_test_set | 1000 cặp synthetic vocals | Không mapping về bài gốc | Quyền audio kế thừa nguồn gốc; không đủ provenance cho xác nhận |
| MoisesDB | Paper240 tracks; benchmark chính thức có235 UUID với vocals target | 235 ID kiểm được từ benchmark;240 là số công bố | CC BY-NC-SA4.0; target MSS không mặc định là dry MSR; X-LANCE học nguồn này |
| MUSDB18-HQ | Công bố150 full tracks với vocals.wav | Tên thư mục bài theo release; chưa tải roster/audio ở lượt này | Educational/non-commercial, license thành phần khác nhau; MSS processed stems, không thay raw-MSR endpoint |
| MedleyDB V1 | 64 bài có nhãn vocals trong122 bài chính thức | 64 tên bài trong roster V1 | CC BY-NC-SA4.0; có mix/stem/raw, cần chọn raw-vocal và kiểm alignment; audio restricted chưa được cấp/tải |
| MedleyDB V2 | 29 bài có nhãn vocals trong74 bài chính thức | 29 tên bài trong roster V2 | Cần kiểm quyền release V2/audio cụ thể trước khi coi usable; chưa tải audio |
| MUSDB25 alpha |149 metadata có vocals,1100 raw files gắn với vocal stems; chưa cắt clip |149 file_id; card nói150, không lấp metadata còn thiếu | Restricted non-commercial research/education; raws.npz là transformed raw tracks, không đảm bảo dry; cùng nền bài MUSDB18, không cộng độc lập |
| DSD100 | Công bố100 tracks có vocals,50 train/50 test | Chưa tải roster ở lượt này | Theo quyền Mixing Secrets từng bài; không license blanket từ phần mềm. Đã nằm trong MUSDB18, không cộng thêm100 |

MedleyDB repository chứa330 YAML nhưng có124 EXTRA/10 Bach10 ngoài V1/V2.
Không gán license MedleyDB V1 cho toàn bộ330 YAML. Có118 EXTRA có nhãn vocal,
nhưng loại khỏi số nguồn hợp lệ nêu trên vì chưa xác minh quyền audio đó.
MUSDB25 nhãn được suy tự động có sửa tay theo dataset card; count là candidate,
không phải đã nghe/chứng minh mọi target đúng. MoisesDB thiếu5 UUID trong
benchmark đã đọc, nên không tuyên bố đã kiểm đủ240.

## Nguồn và lệnh

- [MSRBench](https://huggingface.co/datasets/yongyizang/MSRBench),
  [Challenge](https://huggingface.co/datasets/MSRChallenge/2025TestSet),
  [RawStems](https://huggingface.co/datasets/yongyizang/RawStems).
- [MoisesDB license và track metadata](https://github.com/moises-ai/moises-db),
  [paper 240 tracks](https://arxiv.org/abs/2307.15913).
- [MUSDB18-HQ license](https://zenodo.org/records/3338373),
  [DSD100 rights](https://sigsep.github.io/datasets/dsd100.html).
- [MedleyDB V1 audio/license/access](https://zenodo.org/records/1649325),
  [official track lists](https://github.com/marl/medleydb/tree/537bb7bad0601fc58e4fff8404f71658b86ef60e/medleydb/resources).
- [MUSDB25 card](https://huggingface.co/datasets/kwatcharasupat/musdb25/blob/917b1da58e646a1cbf9f56a1db0cd08950f40cae/README.md).

```bash
python scripts/extract_song_ids.py
python scripts/audit_raw_roster.py
python scripts/catalog_vocal_sources.py
python scripts/refine_source_catalog.py
```

Bảng từng candidate song, URL và hash metadata:
[CSV](../results/v2/source-catalog-20261102/vocal_song_catalog.csv),
[Medley official subsets](../results/v2/source-catalog-20261102/medley_official_subset_ids.csv),
[Moises UUIDs](../results/v2/source-catalog-20261102/moises_vocal_ids.csv).
Không tải audio hàng trăm GB hoặc xin quyền truy cập thay người dùng.

## Power và số bài thực sự dùng được ngay

Đối với cohort MSR đã đăng ký, **0 bài được xác minh ID đầy đủ**, không phải
"dataset không có bài". Do đó chưa đạt tối thiểu15 bài/split/điều kiện;
16 streaming clips cũng dưới mức30. Pilot hiện tại **underpowered cho kết
luận xác nhận**, chỉ được trình bày thăm dò.

PREREGISTRATION quy định mô phỏng power từ phương sai cụm validation và
hiệu ứng +0,5 dB, nhưng chưa chốt một N_power cụ thể hay target power phần
trăm. Không tự đặt80% hoặc một N mới sau khi xem điểm. Vì thiếu cụm bài xác
thực, chưa chạy được power đúng giao thức và chưa thể nói49 hay489 bài
đã đủ power. Đây là giới hạn chưa đo, không phải power=0 hay power đã đạt.

Có các nguồn tiềm năng để mở rộng thật, nhất là RawStems với ID thư mục và
MedleyDB với raw tracks. Cần license, raw-target provenance, đoạn cắt và
manifest mới được commit trước xác nhận. Không trộn target đã xử lý của MSS
vào endpoint khôi phục nguồn thô chỉ để đủ mẫu. Test hiện tại vẫn bị chặn.

Kiểm tra độ phân giải kiểm định: với tối đa4 bài độc lập ở pilot non-blind,
p nhỏ nhất của Wilcoxon exact hai phía là0,125 ngay cả khi mọi chênh lệch
cùng dấu. Vì vậy không thể đạt alpha0,05, kể cả trước Holm. Đây là bound
toán học (power_feasibility.json), không phải mô phỏng power đã đăng ký.
