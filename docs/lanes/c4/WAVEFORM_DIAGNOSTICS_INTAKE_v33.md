# Waveform diagnostics: đã kiểm sidecar raw, không sửa điểm

C4 đã tiếp nhận độc lập hai sidecar của C3 trên cùng bốn nguồn/28 cặp: 84 hàng reference X/S/Cv và 140 hàng IAD/oracle. Mỗi job có 9 controls PASS, private version 1; source tại submission, remote result, request, file/PCM và staged reference bindings đều khớp. Không tính thống kê hoặc đọc waveform trên Mac.

| Bộ | n nguồn / cặp / hàng | Result SHA256 |
|---|---:|---|
| Reference | 4 / 28 / 84 | 1a3d8c05c8fe76b0480f7567495c672f4c65c3dd0a1f4b0638a6885482561ad9 |
| IAD E2 | 4 / 28 / 140 | 0626b3575744d54305f0d7d640792422b06e3a5ab2e7306ad3eac951bad2d84f |

Các hàng giữ peak, RMS, tỷ lệ RMS so C, tỷ lệ vượt ngưỡng biên độ và lag từ cross-correlation. Lag là diagnostic với độ phân giải 8 mẫu, tìm trong ±0,25 giây; threshold counts không là detector flat-top clipping. Không align, fit gain hoặc thay waveform/điểm scorer.

C3-073 source summary của fidelity là bằng chứng riêng. Chưa có source/group summary và CI cho sidecar raw này; C2-087 đã yêu cầu C3 thực hiện trên Kaggle CPU. Không chọn w, alpha hoặc một ngoại lai để thay phương pháp.

Pin C3 f966382c65b6a6f4476d4ebd46ba9a2fd9195795. Bảng/receipt ở outputs/lanes/c4/scores/v33_reference_wave_diagnostics/ và v33_iad_wave_diagnostics/. Script scripts/lanes/c4/intake_v33_wave_diagnostics.py chỉ kiểm metadata/hash và chép số đã có.
