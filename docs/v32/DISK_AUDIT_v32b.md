# Audit đĩa v32b — evidence giữ nguyên

Đo 2026-11-20T02:12:44.056097+00:00; đĩa còn 54.665 GB, mục tiêu65GB chưa đạt. Kiểm chỉ trong SC203; không đọc waveform/model/metric. Các dung lượng là allocated bytes từ du; bảng độ sâu≤2 có thể lồng nhau, không cộng các hàng.

| Hạng | Path trong worktree C1 | GB allocated | Phân loại |
|---|---|---|---|
| 1 | `outputs/v16_20261108T162135Z` | 43.215 | Evidence/output đãcollect: giữ |
| 2 | `outputs/v25` | 2.786 | Evidence/output đãcollect: giữ |
| 3 | `outputs/v12_20261107T142957Z` | 2.786 | Evidence/output đãcollect: giữ |
| 4 | `outputs/v8_20261107T051659Z` | 1.726 | Evidence/output đãcollect: giữ |
| 5 | `.qa/v14-device` | 1.129 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 6 | `.qa/v21` | 0.732 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 7 | `outputs/v5_panel_20261106T025157Z` | 0.637 | Evidence/output đãcollect: giữ |
| 8 | `.qa/v16-metrics311` | 0.418 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 9 | `outputs/v15_20261107T234821Z` | 0.263 | Evidence/output đãcollect: giữ |
| 10 | `.qa/v15-remote` | 0.117 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 11 | `.qa/v20c-stable-audio-3` | 0.116 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 12 | `.qa/v29` | 0.110 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 13 | `.qa/v30` | 0.100 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 14 | `.qa/v20c-visqol` | 0.090 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 15 | `demo` | 0.032 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 16 | `docs` | 0.030 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 17 | `.qa/v25j` | 0.030 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 18 | `demo/stems` | 0.028 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |
| 19 | `outputs/v24` | 0.028 | Evidence/output đãcollect: giữ |
| 20 | `.qa/v25-wheel-mirrors` | 0.026 | Runtime/source/metadata: giữ; chưa đủ chứng minh là cache bỏ được |

## Cleanup đã thực hiện

Đã xóa167 file bytecode Python bịgitignore, không tracked, có source.py tương ứng và không bị receipt/manifest trỏ tới trong scan: tổng1,931,927bytes. Receipt từng path giữ SHA/bytes/source hash/intent và trạng thái sau unlink. Chỉ scripts/tests/tools/src của C1; không xóa output, evidence, venv, source hoặc gitobjects. Cache có thể tự tái tạo khi import nên free space thực tế không được suy bằng phép cộng. [Receipt](../../outputs/v32/provenance/cache_cleanup_v32b.json).

Root SC203 còn checkpoints≈4,336GB, cleanup archives≈3,900GB và gitobjects≈4,210GB tại snapshot ban đầu. Chúng không được coi là cache an toàn chỉ vì tải lại có thể được: checkpoints là input, archives giữ evidence, gitobjects được bảo vệ. Không xóa thư mục của lane. C4 sparse≈95MB; receipt xác nhận C1 path count/hash không đổi, chỉ HEAD C1 tiến đồng thời. Không gán toàn bộ giảm free space cho C4.

## DECISION_REQUEST — cần nơi archive trước cleanup evidence

Còn thiếu khoảng10.335GB để đạt65GB. Không có cache đã chứng minh đủ điều kiện có quy mô này. Candidate để nhóm xét archive ngoài ổ hiện tại: `outputs/v16_20261108T162135Z/local-only/run1400-wavs-sdkfix`≈29,661GB; `outputs/v16_20261108T162135Z/v20b`≈8,478GB. Đây là evidence được bảo vệ, **chưa xóa và chưa duyệt xóa**. Cần đích lưu trữ khác, bản sao đầy đủ và hash verification trước mọi đề xuất gỡ bản local. Không chỉ định backup giả hoặc biến quyền cleanup cache thành quyền xóa evidence.

[Audit receipt](../../outputs/v32/provenance/disk_audit_v32b.json). Ngưỡng<60GB: không file lớn mới; <50GB: hard stop. Công việc metadata/report nhỏ tiếp tục, các job đã chạy không bị hủy.
