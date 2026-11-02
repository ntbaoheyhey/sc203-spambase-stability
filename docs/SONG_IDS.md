# Song ID và kiểm tra không trùng bài

## Kết luận T002 — 2026-11-02

**Pilot: 0 VERIFIED, 20 UNVERIFIED (12 validation + 8 test). Nghiên cứu CHƯA DONE;
cổng song ID vẫn BLOCKED, không mở test xác nhận.** Mỗi dòng dưới đây là clip,
không phải một bài độc lập. Chưa xác định được số bài thật hoặc mức trùng bài
giữa validation/test; giá trị overlap là **unknown**, không phải 0.

Kiểm tra lại nguồn sơ cấp tại revision đã pin và revision hiện hành cho thấy
MSRBench, challenge, RawStems và MSRKit chưa đổi revision. Kết luận chỉ áp dụng
cho các nguồn đã kiểm tra, không khẳng định tác giả không có mapping riêng.
Các nhóm MSRB-65/169/215/223, CH-NB và CH-STR là **nhóm yêu cầu metadata**,
không chứng minh cùng bài hoặc khác bài. Hành động con người cho từng nhóm:
[BLOCKERS.md](BLOCKERS.md#t002--song-id-pilot-hành-động-con-người).

## Nguồn sơ cấp và giới hạn bằng chứng

- **B — [MSRBench README][bench], Folder Structure:** ghi “250 song_ids,
  corresponding to 250 song clips”, mỗi nhãn có 13 degradation types. Nhãn
  số nhận diện clip/biến thể trong release; chưa có crosswalk tới bài gốc,
  đoạn cắt hoặc danh tính dùng chung với challenge. Danh sách file release
  chỉ có README, .gitattributes và các ZIP theo stem; không có bảng mapping
  rời. Không tải ZIP/audio trong T002.
- **C — [Challenge README][challenge-card], Metadata fields** và
  [metadata.jsonl][challenge-meta]: 1496 hàng, tám trường `file_id`,
  `mixture_file_name`, `target_file_name`, `has_target`, `subset`, `instrument`,
  `augmentation_type`, `augmentation_code`. README định nghĩa `file_id` là
  stable identifier của organizer archives, không phải bài gốc. Cả tám clip
  test có metadata Vocals/target, nhưng không có song ID hay crop interval.
  Mỗi hàng bảng bên dưới liên kết đúng dòng metadata. File listing không
  có crosswalk rời ngoài README/metadata/audio.
- **K — [MSRKit data README][kit-data]** định nghĩa `file_list` là đường dẫn
  thư mục bài. [Voc_train.txt][train] có 444 tên Artist|Title, và
  [Voc_test.txt][test] có 49; hai roster không trùng tên chính thức.
  Roster này thuộc namespace **RawStems**, không nối các số MSRBench hoặc
  `nb_`/`str_` tới tên bài. Không dùng thứ tự dòng/số thứ tự làm mapping.
- **R — [RawStems release][raw]** có license `see-original-files`.
  Đối chiếu roster tải lại với
  [inventory archive kế thừa](../results/v2/song-ids-20261102/rawstems_vocal_tracks.csv)
  cho 440 train + 49 test có vocals; bốn tên train thiếu được ghi trong
  [roster_completeness.json](../results/v2/song-ids-20261102/roster_completeness.json).
  Đây là xác minh tên trong RawStems, **không** xác minh pilot. Inventory
  central directory là bằng chứng từ lượt trước, không tải lại archive
  trong T002. `msr_test_set.zip` với tên `mixture_N`/`target_N` cũng không
  được nối tới roster theo thứ tự. Tên bài trong roster không tự chứng minh
  test độc lập với dữ liệu pretrained X-LANCE.

## Bảng quyết định cho từng clip pilot

`—` nghĩa là chưa có ID bài được xác minh; chỉ trạng thái **VERIFIED** mới
được đưa vào phép kiểm split theo bài. “B” và “C” trỏ tới giới hạn nguồn nêu
trên. Nhãn dataset được giữ nguyên ở cột riêng, không chuyển sang `song_id`.

| Split | Clip | Nhãn do dataset cấp | Trạng thái | Song ID đã xác minh | Nhóm blocker | Nguồn / lý do |
|---|---|---|---|---|---|---|
| validation | `65_DT0` | `65` | UNVERIFIED | — | MSRB-65 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `65_DT4` | `65` | UNVERIFIED | — | MSRB-65 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `65_DT6` | `65` | UNVERIFIED | — | MSRB-65 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `169_DT0` | `169` | UNVERIFIED | — | MSRB-169 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `169_DT4` | `169` | UNVERIFIED | — | MSRB-169 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `169_DT6` | `169` | UNVERIFIED | — | MSRB-169 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `215_DT0` | `215` | UNVERIFIED | — | MSRB-215 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `215_DT4` | `215` | UNVERIFIED | — | MSRB-215 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `215_DT6` | `215` | UNVERIFIED | — | MSRB-215 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `223_DT0` | `223` | UNVERIFIED | — | MSRB-223 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `223_DT4` | `223` | UNVERIFIED | — | MSRB-223 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| validation | `223_DT6` | `223` | UNVERIFIED | — | MSRB-223 | [B: clip label, thiếu crosswalk](https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md#folder-structure) |
| test | `nb_Vocals_054` | `nb_Vocals_054` | UNVERIFIED | — | CH-NB | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1394) |
| test | `nb_Vocals_101` | `nb_Vocals_101` | UNVERIFIED | — | CH-NB | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1441) |
| test | `nb_Vocals_095` | `nb_Vocals_095` | UNVERIFIED | — | CH-NB | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1435) |
| test | `nb_Vocals_013` | `nb_Vocals_013` | UNVERIFIED | — | CH-NB | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1353) |
| test | `str_Vocals_012` | `str_Vocals_012` | UNVERIFIED | — | CH-STR | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1493) |
| test | `str_Vocals_000` | `str_Vocals_000` | UNVERIFIED | — | CH-STR | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1481) |
| test | `str_Vocals_006` | `str_Vocals_006` | UNVERIFIED | — | CH-STR | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1487) |
| test | `str_Vocals_005` | `str_Vocals_005` | UNVERIFIED | — | CH-STR | [C: file_id, thiếu song/crop](https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl#L1486) |

## Bằng chứng và lệnh thực chạy

[Audit T002](../results/v3/t002-song-ids-20261102T1104Z/summary.json) và
[CSV từng clip](../results/v3/t002-song-ids-20261102T1104Z/pilot_clip_status.csv)
được tạo từ manifest pilot đã có và metadata sơ cấp. [sources.json](../results/v3/t002-song-ids-20261102T1104Z/sources.json)
ghi URL, thời điểm lấy, bytes và SHA256; [run.json](../results/v3/t002-song-ids-20261102T1104Z/run.json)
ghi commit, command, hardware, phiên bản Python và thời lượng từ clock.
Tổng tải metadata 793894 bytes; không tải audio/ZIP, không suy luận/chấm điểm
hay mở test xác nhận. Hai roster và challenge metadata tải lại giống nguyên
byte với snapshot cũ. Hash chỉ xác minh tính toàn vẹn nguồn, không tạo ID bài.

```sh
PYTHONPATH=src .venv/bin/python .codex-orchestrator/verification/T002-20261102T1103Z/audit_sources.py --out results/v3/t002-song-ids-20261102T1104Z
```

Bản script được lưu cùng evidence dưới tên `audit_sources.py`; khi tái lập,
chạy bản đó với `--out results/v3/<fresh-id>`. Không chạy lại các script cũ
`extract_song_ids.py`, `audit_raw_roster.py`, `check_song_ids.py` trong T002
vì chúng ghi cố định vào v2. [Kết quả gate cũ](../results/v2/song-ids-20261102/split_check.json)
được giữ nguyên. Manifest test cũ có `group_id` là hash target và ghi rõ
`not_verified_song`; đó vẫn chỉ là nhóm byte-identical, không phải song ID.

## Điều kiện gỡ chặn

Con người cung cấp mapping chính thức có dataset/revision, clip_id, ID bài
bền vững dùng chung qua release/stem/codec, nguồn bài, đoạn cắt và biến thể;
hoặc chọn cohort mới có license/identity/target được xác minh. Ba lựa chọn
và yêu cầu riêng cho từng nhóm được ghi trong [BLOCKERS.md](BLOCKERS.md).
Không bịa ID, không suy từ hash/audio similarity, không trộn namespace,
không gửi yêu cầu cho tác giả thay người dùng. Mapping pilot chỉ giải quyết
identity: chưa giải quyết sample size, license, contamination hoặc locks.
Các điều kiện preregistration v3 giữ nguyên (bao gồm loại bài pilot test
khỏi test mới và yêu cầu max(50, N_power) bài hợp lệ cho mỗi endpoint).

[bench]: https://huggingface.co/datasets/yongyizang/MSRBench/blob/1b7087548d99cda8cec39be8525532bf67cce2af/README.md
[challenge-card]: https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/README.md
[challenge-meta]: https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/03537c31013126c7f6426f2966a4e9edc66c6ecc/metadata.jsonl
[kit-data]: https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/data/README.md
[train]: https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/data/data_split/Voc_train.txt
[test]: https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/data/data_split/Voc_test.txt
[raw]: https://huggingface.co/datasets/yongyizang/RawStems/tree/df8b2289f38a82c37a7ca04944fc2deaf52fb62e
