# Song ID và kiểm tra không trùng bài

## Kết luận

**Mục 1 FAIL cho validation/test đang dùng. Không mở test xác nhận.**
Đã tìm được ID bài chính thức cho RawStems, nhưng chưa có ánh xạ từ các clip
MSRBench/challenge của pilot đến những ID đó. Không suy từ hash audio,
không gán hai namespace số khác nhau rồi kết luận không trùng.

## Nguồn chính thức và cách trích

- MSRKit commit `70b715d9f543993d458a6f5fa1600c8b9b2b1c35`, data/README.md
  mô tả file_list là đường dẫn thư mục bài. Hai file
  [Voc_train.txt](https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/data/data_split/Voc_train.txt)
  và [Voc_test.txt](https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/data/data_split/Voc_test.txt)
  cung cấp tên Artist|Title. Trích basename của mỗi dòng, đối chiếu nguyên
  văn với thư mục gốc trong sáu archive RawStems tại revision
  `df8b2289f38a82c37a7ca04944fc2deaf52fb62e`.
- RawStems: đếm 576 thư mục audio thực trong archive (paper mô tả 578),
  489 thư mục có vocals và 3889 raw vocal tracks. Roster vocals có 444 train,
  49 test; không trùng ID chính thức. Archive hiện có 440 train và đủ 49 test;
  bốn tên train chưa tìm thấy trong phần vocals. Đây là đối chiếu roster
  **train/test của RawStems**, không phải chứng minh val/test MSR của pilot.
- [MSRBench README](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md)
  gọi trường filename là song_id nhưng giải thích thành 250 song clips.
  Archive có 250 nhãn clip × 13 điều kiện. Không có bảng clip→bài gốc hoặc
  xác nhận các đoạn đến từ những bài khác nhau. Giữ nhãn nguồn trong
  official_clip_label, không nâng nó thành ID bài đã kiểm độc lập.
- [Challenge metadata](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl)
  chỉ có file_id và instrument/subset/augmentation/path/has_target; không
  có song_id. Website challenge và MSRKit không cung cấp mapping nối số này
  sang tên bài. Metadata thiếu không phải bằng chứng các bài khác nhau.
- RawStems msr_test_set.zip có 1000 cặp vocals số thứ tự, không metadata bài
  trong central directory. Không đoán thứ tự xuất file từ roster.

## Lệnh đã chạy

```bash
python scripts/extract_song_ids.py
python scripts/audit_raw_roster.py
python scripts/check_song_ids.py
```

Lệnh cuối trả exit1 đúng vì chưa xác minh 20/20 dòng pilot. Các file snapshot,
source URL và SHA256 cho truy vết nằm trong results/v2/song-ids-20261102.
Hash chỉ bảo toàn file nguồn, không tạo song ID. Script không truy cập hoặc
chấm điểm test mới.

## Bảng clip đến bài của pilot

| Split | Clip | Nhãn do dataset cấp | Song ID bài gốc |
|---|---|---|---|
| validation | `65_DT0` | `65` | chưa xác minh |
| validation | `65_DT4` | `65` | chưa xác minh |
| validation | `65_DT6` | `65` | chưa xác minh |
| validation | `169_DT0` | `169` | chưa xác minh |
| validation | `169_DT4` | `169` | chưa xác minh |
| validation | `169_DT6` | `169` | chưa xác minh |
| validation | `215_DT0` | `215` | chưa xác minh |
| validation | `215_DT4` | `215` | chưa xác minh |
| validation | `215_DT6` | `215` | chưa xác minh |
| validation | `223_DT0` | `223` | chưa xác minh |
| validation | `223_DT4` | `223` | chưa xác minh |
| validation | `223_DT6` | `223` | chưa xác minh |
| test | `nb_Vocals_054` | `nb_Vocals_054` | chưa xác minh |
| test | `nb_Vocals_101` | `nb_Vocals_101` | chưa xác minh |
| test | `nb_Vocals_095` | `nb_Vocals_095` | chưa xác minh |
| test | `nb_Vocals_013` | `nb_Vocals_013` | chưa xác minh |
| test | `str_Vocals_012` | `str_Vocals_012` | chưa xác minh |
| test | `str_Vocals_000` | `str_Vocals_000` | chưa xác minh |
| test | `str_Vocals_006` | `str_Vocals_006` | chưa xác minh |
| test | `str_Vocals_005` | `str_Vocals_005` | chưa xác minh |

Bảng đầy đủ mọi track/clip được kiểm: [clip_to_song.csv](../results/v2/song-ids-20261102/clip_to_song.csv).
Bảng RawStems giữ tên bài thật và nguồn archive: [rawstems_vocal_tracks.csv](../results/v2/song-ids-20261102/rawstems_vocal_tracks.csv).
Bảng pilot: [pilot_clip_to_song.csv](../results/v2/song-ids-20261102/pilot_clip_to_song.csv).
Kết quả chống rò rỉ: [split_check.json](../results/v2/song-ids-20261102/split_check.json).

## Điều kiện gỡ chặn

Cần mapping clip→bài gốc và đoạn cắt có nguồn chính thức cho split hiện tại,
hoặc một cohort mới có bài/target/license đã xác minh và manifest đăng ký
trước. RawStems có ID tốt hơn nhưng license theo tệp gốc và pretraining
contamination cần giải thích; không đổi tên cohort rồi coi như test cũ.
Giữ nguyên ≥30 clip và ≥15 bài mỗi split/điều kiện. Dừng mục xác nhận ID của
pilot tại đây, không bịa tên bài hoặc gửi yêu cầu cho tác giả thay người dùng.
