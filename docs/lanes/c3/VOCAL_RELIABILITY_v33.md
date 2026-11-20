# Độ tin cậy metric vocal v33 — báo cáo tạm thời

Metric vocal phản ứng đúng với nhiễu tổng hợp đã kiểm, nhưng chưa có bằng chứng rằng nó phân biệt được giọng robot theo nhãn người. Chưa tìm được một bộ nhãn người có locator và phạm vi sử dụng được C1 xác nhận; AUC vì vậy chưa được ước lượng. Không mở test60 hoặc OFFICIAL để tìm nhãn.

Kết quả private `cementtttt/sc203-c3-v33-reference28-vocal-r2` có 84 hàng trên 28 cặp thuộc bốn nguồn DEV_FIT. SHA256 `53f7e8833c965bed5c1b1f1c5cf25eecc9835701baed409267cbf1d7252bc072`; dữ liệu và controls ở `outputs/lanes/c3/jobs/c3-v33-reference28-vocal-r2/collected/c3-v33-vocal/result.json`, receipt ở `outputs/lanes/c3/provenance/c3-v33-reference28-vocal-r2_verified.json`. C3 chỉ đọc metadata trên Mac; mọi tách stem và tính metric chạy trên Kaggle.

HTDemucs 4.0.1, shifts0/seed20261118/segment7.8/overlap0.25, FP32/TF32FalseFalse, không clamp. Reference là stem tách từ C bằng cùng model; đây là pseudo-reference có thiên lệch chung của separator. Không đổi recipe sinh SM5 TrueTrue. Vocal dùng process riêng, PQ/CLAP model calls bằng0.

| Kiểm tra | Phạm vi và n | Kết quả đã ghi | CI |
|---|---|---|---|
| Lặp lại separator | Một nguồn vocal1492585, variantdeg1 | Max absolute difference0; tolerance1e-6; PASS | Không ước lượng từ một control |
| Tham chiếu im lặng | Một fixture tổng hợp | UNDEFINED_SILENT_REFERENCE, value null; PASS | Không áp dụng |
| Nhiễu Gaussian tăng mức | Một stem pseudo-reference; hai mức RMS0.01 và0.1; seed20261120 | MMSNR identity168.1612, mức nhỏ67.7136, mức lớn34.5728dB; PASS | Không ước lượng từ một nguồn |
| Ring modulation50Hz trước separator | Một mixture1492585_deg1 | Vocal MMSNR0.000245645dB; DIAGNOSTIC_ONLY | Không ước lượng từ một nguồn |

Các control cho thấy repeatability, bảo toàn missingness và độ nhạy với hai méo biết trước. Chúng không phải nhãn cảm nhận robot/chìm/rè và không xác nhận độ đơn điệu cho mọi méo. MMSNR có normalization theo MSR nên không là metric chính cho lỗi âm lượng. Kết quả trên bốn nguồn cũng chưa là verdict của panel vocal hoặc kết luận Pareto.

Bước tiếp theo là chấm D3 bằng extractor đã pin và giữ rõ khác biệt giữa recipe generator D3 và metric extractor. Khi C1 xác minh được nhãn người cùng phạm vi cho phép, mới viết kế hoạch đối chiếu AUC theo nguồn; không dùng nhãn hoặc EXT để chọn phương pháp ngoài DEV_FIT.
