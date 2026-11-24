# E3 IAD vòng 1: huấn luyện hoàn tất

E3-IAD đã hoàn tất đúng 2.000 bước trên 147 nguồn POOL_TRAIN trong một session. Metadata xác nhận hai Tesla T4, 8.000 cửa sổ native hợp lệ và checkpoint riêng của experiment. Chưa có điểm DEV_FIT E3 hoặc đối chiếu DFT0 hoàn tất.

| Mục | Kết quả |
|---|---|
| Số optimizer steps / microbatch | 2.000 / 8.000 |
| Nguồn TRAIN | 147 |
| Tham số học IAD | 229.856 |
| Fixed TRAIN probes | 8 nguồn, giữ cùng cửa sổ trước/sau |
| Loss probe trước / sau | 1.9960303753614426 / 1.4751182198524475 |
| CI | Không có; đây là diagnostic huấn luyện, không bootstrap quality |
| Allocation / reservation | 2 Tesla T4 / 8 GPU-giờ, không hoàn ngân sách từ worker time |

Result SHA256: 99e0b539cc55ddb199ff05715d377c26fbee7227214cf1e3400a26dca2a4ac5d. Checkpoint SHA256: 6794d3ffc3a7765340c016d1f430ad41f3dbba1ca36f8f125d6003c90b439563. Ref hngnguynqucc/sc203-c2-iad-e3-r1 private v1; exact source và result đã đối chiếu API. Checkpoint vẫn ở Kaggle; chưa nạp tensor trên đường render mới.

Code khoa học dae668e5c6314fb41081e9305cefb302917c974b và recipe a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc không đổi. FP32/no autocast, TF32 True/True, AdamW LR 1e-4, crop 96/halo 16, accumulation 4, seed 20333. Không warm-start hoặc resume.

Đã kiểm hash của 147 record C3 và từng tọa độ chunk/start/frames của 8.000 microbatch cùng 16 probe records trước/sau. Các cửa sổ nằm trong native support và không ăn padding. Việc này chưa chứng minh thứ tự ghép cặp với C4; checker hai arm sẽ chạy khi C4 có immutable complete chain.

Bằng chứng: outputs/lanes/c2/iad_e3_verified_v33.json, iad_e3_terminal_readback_v33.json, iad_e3_native_coordinates_v33.json và jobs/c2-iad-e3-r1/collected/iad-train/. Không tính lại loss, metric hoặc thống kê trên Mac.

Checkpoint E3 đã render đủ 28 cặp của bốn nguồn DEV_FIT ở năm mức w. Verifier xác nhận 140 waveform. C2 dùng lại đúng checkpoint này cho 28 nguồn bổ sung. [Output gốc](../../../outputs/lanes/c2/jobs/c2-iad-render-e3-p001-r1/collected/iad-render-runtime/result.json)
