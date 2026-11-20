# D.1 — Tập dữ liệu v33

Đã khóa ID metadata của các tập độc lập theo nguồn; kiểm chứng đọc lại đã qua. C1 ACK còn mở trước khi phát hành dữ liệu. Không có audio hoặc score nào được dùng để chọn.

| Tập | Nguồn | Biến thể | Nguồn vocal | SHA256 manifest |
|---|---:|---:|---:|---|
| DEV_FIT | 150 | 1050 | 84 | `0ecb7c724e050f32d61b739dbef2d1fcf7f843b743cb2d2691a9751f536411fd` |
| DEV_GATE | 300 | 2100 | 155 | `f1ef6bbaf7bf329262e7e648689ffb9948376e18ae6546b6d7c33fcd116b861e` |
| CONFIRM | 600 | 4200 | 306 | `dbe598fd91b8a8a537a67eb9f31571bdb659c4811dad0f931f3184b7502426cd` |
| POWER_RESERVE | 600 | 4200 | 306 | `691fc7afb72298457c3909119766683756bd8d0fe24c4b44122782822f2e3a40` |

POOL_TRAIN có 18261 nguồn. Hai manifest latent gồm 5.000 và 20.000 mục; 5.000 mục đầu là prefix chính xác của bản 20.000. Đây là metadata, chưa phải latent đã sinh.

Cả năm nhóm có số nguồn neo bằng nhau; mỗi loại trong một nhóm có số gần bằng nhau. DEV_GATE có 60 neo/nhóm, CONFIRM có 120 neo/nhóm. Bảy biến thể của mỗi nguồn ở cùng tập: bốn đơn, hai đôi và một ba. Neo không hidden clipping; biến thể phụ giữ nhãn clipping nguyên trạng. Panel vocal là nhãn upstream, không phải nhãn nghe hoặc stem thật.

Không nhập dev144/confirm240 của C2 vì cohort cũ chỉ tập trung mic/real/clip. Giữ nguyên và loại cả 384 nguồn, kể cả CONFIRM cũ, khỏi mọi tập mới. Union loại trừ có 4758 ID; protected pin được C1 xác nhận trong C3-022. POWER_RESERVE 600 nguồn chỉ để xét cỡ mẫu từ E0 trước cổng; chưa huấn luyện hoặc chấm.

SonicMaster đã huấn luyện trên các nguồn TRAIN này. Đây là độc lập theo nguồn cho adapter và lựa chọn SC203; không phải nhạc checkpoint chưa thấy. Chưa chứng minh độc lập nghệ sĩ/album. Cỡ mẫu và CI khoa học chưa có: bước này chỉ khóa membership.

Lock: `outputs/lanes/c3/splits_v33/lock.json`, SHA256 `6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. Revision dataset `04cc0dd51ff748b41373308d9ee152796c840233`. Code/rule selection commit `39d347d02dbf15b4a7b2856444a9181e978fad44`; C1 identity commit `1c10e2ef83797456253a14da87e52216421dc14b`.

Readback: `outputs/lanes/c3/provenance/splits_v33_verified.json`; locator cho staging: `outputs/lanes/c3/provenance/splits_v33_transport_index.jsonl`. Quy tắc và sửa metadata trước lock: `SPLIT_RULE_v33.md`.
