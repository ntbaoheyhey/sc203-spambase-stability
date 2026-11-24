"""Publish verified diagnostic summaries without changing historical receipts."""
from common import *
ctx=launch('diagnostic-documents','scripts/v14/document_diagnoses.py')
c=read(OUT/'clap-diagnosis-v2/result.json'); n=read(OUT/'near-duplicates/report.json'); p=read(OUT/'device-pilot-cpu/result.json')
clap=f'''# Chẩn đoán CLAP v14

## Verified — Đã xác minh
P13 **FAIL**: sai lệch cực đại {c['original_errors'][0]:.15f} > dung sai khóa {c['tolerance']}. Ba lần đường gốc CPU giống bitwise; đường tái tính độc lập v12 so CPU gốc sai lệch {c['independent_original_error']}. Trọng tài float64 vẫn lệch cache T4 {c['float64_arbiter']['cache_error']:.15f}; so CPU float32 {c['float64_arbiter']['original_error']:.15f}. Chẩn đoán dùng {c['cpu_s']:.3f} CPU-giây và {c['wall_s']:.3f} giây wall; không sửa cache/ngưỡng.

Đầu vào source {c['source_id']}, alpha={c['role']}, stereo44100Hz,1320960 mẫu; downmix float32 rồi librosa/soxr_hq48000Hz;3 crop480000 mẫu, padding2220 mẫu, batch3 theo thứ tự0,1,2. Torch2.8.0, numpy1.26.4, librosa0.11.0, soxr1.1.0, scipy1.14.1. Các hash checkpoint, wheel, embedding và phiên bản có trong receipt.

## Assumed — Chưa xác minh
**Cause suspected**, chưa xác nhận nguyên nhân khác biệt CPU–T4. Tính tất định CPU và đồng nhất hai đường CPU loại được một số khác biệt tiền xử lý, không xác định phép toán T4 gây sai lệch. Trọng tài float64 dùng chung kiến trúc, trọng số và primitive PyTorch; không phải mô hình độc lập. Mọi FAD-CLAP v14 gắn cờ P13 FAIL và chỉ dùng chẩn đoán thăm dò. Không đề xuất nới ngưỡng sau kết quả.

Bằng chứng: `{OUT}/clap-diagnosis-v2/result.json`; các original-0/1/2.json và float64.json cùng thư mục. Các lần chạy lỗi trước giữ nguyên.
'''
near=f'''# Kiểm gần trùng v14

## Verified — Đã xác minh
Kiểm {n['items']} nguồn riêng biệt:474 cohort R2 +64 validation cũ. Có {len(n['candidate_pairs'])} cặp qua bộ lọc chroma/MFCC; {n['flagged_pairs']} cặp qua xác minh waveform. Không phát hiện cặp qua split đạt đồng thời |rho|≥0,98 và residual≤0,20. Không cần loại trừ test; manifest/split gốc giữ nguyên. Phép kiểm danh tính dữ liệu không chấm điểm chất lượng trên test.

## Assumed — Giới hạn
Đây không phải bảo đảm tuyệt đối không có cùng bài/cover/remix. Bộ lọc trung bình chroma/MFCC có thể bỏ sót; cross-correlation chỉ dịch ±2 giây và phần chồng≥20 giây. Ngưỡng heuristic được khóa trước output; không tối ưu lại. Không suy ra song-ID chính thức từ waveform.

Bằng chứng: `{OUT}/near-duplicates/report.json`, plan.json và538 fingerprint receipts; PREREG_v14 đã commit ee1580f trước phép kiểm.
'''
hours=p['inference_474_margin_seconds']/3600
routes=f'''# R2: tình trạng theo đường chạy

## Verified — Đã xác minh
| Đường | Trạng thái | Bằng chứng |
|---|---|---|
| Kaggle s1, ref cũ | BLOCKED:403 bằng token owner, không retry | old-owner-403-provenance.json |
| Kaggle s1, ref riêng mới | BLOCKED: upload blob HTTP200, create dataset TypeError; intent đã dùng, không gửi lại | new-private-s1/upload-result.json |
| Kaggle s2, lquangnhtt | BLOCKED: chưa có quyền với archive private của aajayagh; không tự cấp quyền/chuyển owner | ledger-plan.json |
| Mac MPS | BLOCKED: positional embedding dùng float64 chưa được MPS hỗ trợ; không đổi dtype khóa | device-pilot-mps/result.json |
| Mac CPU | Hai pilot đạt tolerance; full BLOCKED bởi dự toán {hours:.3f} giờ >14 giờ | device-pilot-cpu/result.json |

Đường dẫn receipt trong bảng tương đối với `{OUT}`. CPU pilot mất {p['wall_s']:.3f} giây wall, peakRAM{p['peak_ram_bytes']/1e9:.3f}GB. Dự toán chỉ inference +margin25%, chưa cộng scoring, nên không đủ điều kiện full ngay cả khi equivalence8/8 thành công. Sáu mẫu equivalence còn lại không được báo là đã chạy; chặn downstream trước chi phí không cần thiết. Không có R2/R2-alt đầy đủ, không FROZEN_SELECTION, chưa chấm83 test.

## Assumed — Chưa xác minh
Chưa biết private dataset mới có tồn tại server-side sau lỗi create hay không. Không coi HTTP200 blob là dataset hoàn tất/hash verified. Không có đủ kết quả để đối chiếu bảng paper; verdict **unavailable**, không phải scientific no-match. Phạm vi mục tiêu: partial reproduction on the locked474-source cohort; chưa hoàn tất mục tiêu đó.
'''
for name,text in [('CLAP_DIAGNOSIS.md',clap),('NEAR_DUPLICATES.md',near),('REPRODUCTION_REPORT.md',routes)]:
    with (DOCS/name).open('x') as f:f.write(text)
put(OUT/'routes-final-cpu.json',{'utc':now(),'cpu_full_blocked':True,'estimate_hours':hours,'cap_hours':14,'equivalence_complete':2,'equivalence_required':8,'full_test_scored':False,'gpu_submissions_new':0,'input':artifact(OUT/'device-pilot-cpu/result.json')})
record(ctx,'v14_diagnostic_documents',[DOCS/n for n in ['CLAP_DIAGNOSIS.md','NEAR_DUPLICATES.md','REPRODUCTION_REPORT.md']]+[OUT/'routes-final-cpu.json'])
