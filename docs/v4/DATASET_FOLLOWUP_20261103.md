# Dataset gần SonicMaster — tìm bổ sung theo góp ý TA

Ngày kiểm tra: 03/11/2026 (Asia/Ho_Chi_Minh). Sources mở trong lượt search UTC 14:34–14:40; receipts với thời điểm thu thập ở `sources/dataset_followup_20261103_web.json` và `sources/dataset_followup_20261103_extra.json`. Chỉ đọc paper, metadata, README và code downloader; không chạy downloader, không tải audio/checkpoint, không inference/train.

## Quyết định hiện hành

Theo screenshot người dùng cung cấp, TA đề nghị không dùng MUSDB để train và hỏi dataset tương tự SonicMaster. **Bỏ phương án MUSDB 86/14 làm adaptation train/validation trong đề xuất tiếp theo. MUSDB chỉ còn là ứng viên evaluation bổ sung.** Đây là amendment về vai trò dữ liệu; chưa phê duyệt một dataset train mới hoặc cấp phép chạy thí nghiệm. Các mô tả train MUSDB trong proposal/YAML trước ngày này là lịch sử, không được dùng để chạy.

**Khuyến nghị [ASSUMED judgment]:** ưu tiên subset theo song/source ID thuộc official train của SonicMasterDataset; giữ official test tách biệt và tạo adaptation validation trong train nếu không có official validation. Audit mọi variants và checkpoint exposure trước chọn IDs. Nếu cần nguồn tạo paired data mới, MTG-Jamendo là ứng viên gần nguồn gốc nhất, FMA là nguồn khác để đánh giá bổ sung. DeepAFx có cặp mastering thật nhưng cần giải quyết access/rights và protocol trước khi chọn. Chưa có bằng chứng một dataset thay thế nào ở đây tương đương toàn bộ SonicMasterDataset.

## Cần nói chính xác về domain

[VERIFIED source] SonicMaster Section 3.1 mô tả chọn nhạc Jamendo/JamendoMaxCaps theo Audiobox production quality rồi tạo degradation nhân tạo; không mô tả thu thập mọi cặp trước/sau do mastering engineer xử lý. [REPORTED] 25,000 excerpts 30s, bảy variants mỗi excerpt, 175,000 pairs; đây không phải 175,000 bài độc lập. Nguồn: https://arxiv.org/html/2508.03448#S3.SS1 .

[VERIFIED source] SigSep EUSIPCO2019 tutorial, mục “The MUSDB18 dataset”, ghi “Mastered with pro. digital audio workstations”; MedleyDB mô tả mixes có thể đã hoặc chưa mastered. Vì thế không khẳng định tất cả MUSDB là unmastered chỉ từ việc mixture là tổng stems. Khác biệt cần kiểm tra là nguồn nhạc, phân bố chất lượng, processing/reference semantics và protocol degradation. Việc giữ MUSDB evaluation-only vẫn tuân theo góp ý TA.

Nguồn: https://sigsep.github.io/eusipco2019_tutorial/ ; https://sigsep.github.io/datasets/musdb.html ; https://medleydb.weebly.com/description.html .

## Shortlist có kiểm chứng

| Dataset | Nội dung và cặp target | Dung lượng/quy mô nguồn báo cáo | Vai trò đề xuất và điều kiện |
| --- | --- | --- | --- |
| SonicMasterDataset | Có `input_flac`, `gt_flac`, prompt, degradation metadata, `meta.source_id`, `meta.split`; paired đúng task | [REPORTED] 25k source excerpts, 175k pairs. Metadata audit trước: khoảng 505.60 GB full release, không phải lượng bắt buộc tải | **Ưu tiên train head trên subset đúng official train**; validation song-disjoint; test lock. Chưa chọn IDs hoặc dung lượng subset. HF top-level `train` không thay thế `meta.split` |
| MTG-Jamendo | Full music tracks và artist/album/track metadata; không có sẵn degraded–clean pairs hoặc restoration instructions | [REPORTED] hơn 55k tracks; full-quality audio 508 GB, mood/theme subset 152 GB. Đây là sizes của full releases, không phải budget đề xuất | Gần nguồn gốc nhất để tự tạo degradation/prompt theo recipe paper, nhưng phải quality-filter và kiểm overlap với SonicMaster qua Jamendo IDs. Cùng Jamendo không tự là dataset độc lập |
| FMA | Nhạc hoàn chỉnh, artist/album/track metadata và splits; không có sẵn restoration pairs | [REPORTED] FMA-small: 8,000 clips 30s, 7.2 GiB; medium: 25,000 clips, 22 GiB | Nguồn khác để tạo paired **external evaluation**, hoặc train riêng sau amendment. MP3, chất lượng không đồng nhất; cần sàng lọc và không gọi là lossless/mastered ground truth đã được xác nhận |
| DeepAFx mastering / Mixing Secrets | Pair unmastered–mastered theo cùng artist/project, downloader có alignment | [REPORTED] paper Section 3.3 PDF p3: 138 tracks với bản unmastered/mastered; train/val/test 429.3/51.1/50.3 phút. Current archive size chưa xác minh | Gần mastering thật; có thể làm evaluation hoặc small-data study. Không tương đương synthetic 19-degradation prompt task. Source access hiện 403; chưa xác minh số pairs còn tải được/license từng track. Không chọn làm main train ngay |
| JamendoMaxCaps | Instrumental tracks, captions và metadata; là một upstream source được SonicMaster trích dẫn | [REPORTED] paper/card hơn 362k tracks; HF viewer ước tính ~344k rows, không đồng nhất với count paper; release khoảng 1.07 TB theo HF | Không ưu tiên: lớn, lệch về instrumental, dễ overlap với SonicMaster; chưa có restoration pairs và caption mô tả nhạc không phải restoration instruction |

### Link và license

**SonicMasterDataset:** https://huggingface.co/datasets/amaai-lab/SonicMasterDataset ; paper https://arxiv.org/abs/2508.03448 . Card CC-BY-2.0, underlying Jamendo per-track provenance/rights cần audit. Top-level dataset split `train` chứa cả records có split riêng trong metadata. Chọn subset theo manifest/source IDs trước scores; chưa khẳng định streaming chỉ tải đúng dung lượng audio đã chọn vì còn parquet shard layout.

**MTG-Jamendo:** https://mtg.github.io/mtg-jamendo-dataset/ ; repository https://github.com/MTG/mtg-jamendo-dataset ; DOI https://doi.org/10.5281/zenodo.3826813 . Zenodo 34.9 MB là **metadata**, không phải full audio. Official site giới hạn noncommercial research/academic use; audio theo individual Creative Commons licenses, metadata CC-BY-NC-SA-4.0. Không suy từ Apache code sang audio rights. [VERIFIED source] DeepAFx-ST dùng MTG-Jamendo cho music style-transfer experiments: https://github.com/adobe-research/DeepAFx-ST ; hệ thống remastering khác cũng dùng dataset: https://github.com/jhtonyKoo/e2e_music_remastering_system . Đây là bằng chứng từng dùng cho audio production, không chứng minh target từng track đạt chất lượng mastering chuẩn.

**FMA:** https://github.com/mdeff/fma ; paper https://arxiv.org/abs/1612.01840 . Audio theo license mỗi artist/track; metadata CC-BY-4.0, code MIT. README nói dataset dành nghiên cứu. FMA khác website nguồn nhưng vẫn phải audit duplicates/fingerprints và pretraining uncertainty; không khẳng định zero leakage từ tên dataset.

**DeepAFx:** https://github.com/adobe-research/DeepAFx ; paper https://arxiv.org/abs/2105.04752 ; PDF https://njb.github.io/research/icassp2021_deepafx.pdf . Source code đã mở: https://raw.githubusercontent.com/adobe-research/DeepAFx/main/deepafx/download/download_dataset_mastering.py . Script lọc cả `Mstr` và `Full` theo artist/project, có alignment và resampling. Official config có sample rate 22050; listening test mastering của paper là mono. Không bê protocol đó sang stereo44.1k của SonicMaster mà không khai báo. README báo dataset được dựng on-the-fly và có thể thay đổi theo ngày; số 138 là số paper, không phải số download đã verify hôm nay. Cambridge library/search endpoints trả403, nên access và data rights vẫn unresolved; code public không cấp quyền tự động cho audio.

**JamendoMaxCaps:** https://huggingface.co/datasets/amaai-lab/JamendoMaxCaps ; paper https://arxiv.org/abs/2502.07461 . Card CC-BY-SA-3.0 nhưng metadata example có `license_ccurl` BY-NC-ND; phải xem license từng track, không coi top-level card là quyền toàn bộ underlying audio. Không dùng pool này như independent test của SonicMaster khi chưa loại nguồn pretraining/training overlap.

## Những candidate không chọn

- MixCheck/RoEx, DOI https://doi.org/10.5281/zenodo.13683186 : release công khai được mở chỉ có `dataset.csv` 24.8 MB với analyses, không cung cấp paired waveform training trong record.
- Mixology: https://sdx-workshop.github.io/papers/Clemens.pdf mô tả 114 mixes/34 songs cùng tracks/plugin settings; là mixing dataset, không xác minh được một release restoration–mastered ready-to-train từ tài liệu đã mở.
- Sony historical music restoration: https://github.com/SonyResearch/historical_music_restoration public archive là unpaired historical orchestral test set; thiếu clean targets và khác domain contemporary mastering, không dùng supervised train chính.
- XIM paired production sets: https://ximaudio.com/data/paired-sets mô tả delivered-on-request pairs. Không có public ready-download/licensing/budget package đã kiểm chứng; trang có mô tả coverage không nhất quán, không đưa vào shortlist open academic default, không liên hệ nhà cung cấp.
- MagnaTagATune mirror đã mở nhưng chưa đủ bằng chứng về stereo/full-band mastering target, nên không đề xuất thay thế chính.

## Protocol đề nghị đưa TA duyệt

1. Main train/validation của **head** lấy từ SonicMaster official train, freeze backbone; song-level held-out validation trong train không đồng nghĩa backbone chưa từng thấy bài đó. Disclose checkpoint exposure; official test mới là final in-domain evaluation sau audit.
2. Chọn subset stratified theo song/genre/degradation từ metadata, giữ mọi variants của một song trong cùng split; không chọn theo scores, không lấy vài shard đầu rồi gọi representative. Quy mô/budget cần tính lại, chưa giữ mặc định 92GPU-h từ MUSDB plan.
3. Main in-domain test dùng official test theo `meta.split` và canonical source IDs đã kiểm chứng. Nếu cần tạo validation/test mới hoặc official split có leakage, ghi amendment trước chạy; không âm thầm bỏ qua.
4. Dataset thứ hai: ưu tiên FMA subset đã quality-filter hoặc DeepAFx khi đủ access/rights, với protocol phù hợp. MUSDB có thể là bổ sung; tất cả external test chỉ dùng sau khóa cấu hình, không tuning theo test scores.
5. MTG-Jamendo là phương án **tạo thêm training pairs** nếu cần, không bắt buộc tải500GB. Phải đo được subset bytes/shards và excluded IDs trước xin budget. Stereo/sample rate/codec, processing, prompt generation và mọi defaults phải log.

## Errors, giới hạn và trạng thái

Một lệnh `rg` đọc `sonic_final_published.txt` không tồn tại trả exit2; đã chuyển sang nguồn HTML chính thức. Một URL DeepAFx downloader đoán sai trả404 rồi được thay bằng file thực theo import. Cambridge endpoints trả403. Một arXiv ID tra nhầm `2105.13970` dẫn tới paper không liên quan, đã loại, không được đưa vào reference list/SOTA; DeepAFx đúng là `2105.04752` lấy từ official README. Script validation inline cũng trả exit1 do quoting, đã chạy lại với actual multiline. Các web failures nằm trong receipts; hai shell failures nằm trong command ledger.

Đã tìm và đối chiếu nguồn; chưa tải audio/checkpoint, chưa đo model, chưa chọn subset, chưa kiểm fingerprint overlap. Đây là shortlist và amendment đề xuất để nhóm/TA chọn dữ liệu; không tuyên bố protocol training đã được phê duyệt.
