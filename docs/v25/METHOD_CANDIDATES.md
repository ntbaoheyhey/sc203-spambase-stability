# Mười hai ứng viên và quyết định pilot — v25i

**Kết quả hiện tại:** top3 M02/M03/M05 đều COMPLETE và KILL theo full frontier/FAD; chưa có WIN. Xếp hạng dưới đây là quyết định trước pilot, không phải ranking hiệu quả sau thử. Xem PILOTS.md; không scale các phiên bản bị KILL.

Khóa trước kết quả phương pháp, 16/11/2026 VN. Learn note: `learn/METHOD_PILOTS.md`; log truy vấn: `outputs/v25/provenance/method_search_record.json` (12×3 truy vấn arXiv, sáu lỗi transport lần đầu đã retry thành công; kết quả không liên quan được loại). Đây là tìm kiếm có giới hạn, không chứng minh không tồn tại prior art. Không dùng official test/W3 để chọn. A mới RUNNING, chưa có kết luận hyperparameter; ứng viên phụ thuộc A còn có điều kiện.

**Đã kiểm/kế thừa:** Phase R cho97,9% mất Mel-SSIM do codec, chỉ ở metric đó. B1/M1 cho thấy fidelity và quality có thể đi ngược chiều. K0 xác nhận baseline đã skip chunk dư; K1 không tạo gain mới so S. **Giả định:** phần mất do codec có thể phục hồi mà không tái đưa degradation; ba pilot chính kiểm chính giả định này.

## Rubric và xếp hạng

Điểm là nhận định thiết kế trước pilot, không là xác suất thành công. E=evidence/6, N=novelty/5, G=gain/4, C=cost/3, A=paper fit/2. N thấp khi cơ chế chung đã có prior art. “Ý tưởng riêng” nghĩa tổ hợp được đề xuất từ SC203, chưa phải novelty đã xác nhận.

| ID | Ứng viên / họ | E | N | G | C | A | /20 | Quyết định |
|---|---|---:|---:|---:|---:|---:|---:|---|
| M02 | Residual codec với coherence gate và edit veto / output |5|3|3|3|1|15|Pilot1; ý tưởng riêng |
| M03 | Residual codec trực giao với edit restoration / output |5|3|3|3|1|15|Pilot2; ý tưởng riêng |
| M05 | Hiệu chỉnh đáp ứng codec C/Cv rồi transfer sang S / codec calibration |5|2|3|3|1|14|Pilot3; ý tưởng riêng |
| M04 | Decoder adapter trên latents gần generation / codec |5|1|3|1|2|12|Chờ; rất gần AudioGAR |
| M06 | Oobleck→DAC latent bridge / codec swap |5|1|3|1|2|12|Chờ; DisCoder gần |
| M07 | Gate theo độ bất ổn qua roundtrip / inference-output |3|3|2|2|1|11|Ý tưởng riêng; cần thêm codec pass |
| M01 | Phân bổ steps/guidance theo độ khó / inference |3|1|3|2|1|10|Chờ số A, không suy throughput thành quality |
| M08 | Feature wrapping giữ thông tin input có veto / codec-output |4|1|3|1|1|10|Chờ adaptation; cần baseline mạnh |
| M09 | Phase correction có confidence trên harmonic / output |3|2|2|2|1|10|Chờ xác minh phase là cơ chế |
| M10 | Refiner theo stem có abstention / output |3|1|3|1|2|10|Separator thêm confound |
| M11 | Ensemble theo uncertainty, chỉ vùng bất ổn / inference |3|1|2|2|1|9|Seed floor/chọn uncertainty chưa kiểm |
| M12 | Gain/precision theo độ nhạy codec / inference |3|2|1|2|1|9|Ý tưởng riêng; EXACT phải giữ baseline |

Top3 ưu tiên cheapest decisive intervention và hai cơ chế cạnh tranh: M02 dùng gate, M03 dùng projection; M05 không dùng X lúc apply nên kiểm transfer lỗi decoder độc lập. Nếu cả3 KILL không đổi constants trên cùng dev. Bước sau dùng hypothesis mới và nguồn khác.

## Cơ chế, prior art và pilot quyết định

Dự đoán dưới đây đều là giả định. Ký hiệu ↑ tốt hơn cho PQ/ViSQOL/Mel; ↓ tốt hơn cho E1/FAD/KL. “≈” là kỳ vọng không đổi, cần kiểm CI. E1 chưa validated: chỉ dự đoán, không endpoint thắng.

**M01 — adaptive inference.** T0 chứng minh precision ảnh hưởng ViSQOL; A sẽ tách steps/solver/guidance. Cơ chế dự kiến là mức can thiệp quá lớn ở input dễ và thiếu integration ở input khó. Gần [Controllable Music Production](https://arxiv.org/abs/2311.00613), [Fast Timing-Conditioned Latent Audio Diffusion](https://arxiv.org/abs/2402.04825); adaptive routing tự nó không mới. Khác biệt cần chứng minh: policy theo codec-loss/edit signal thay chọn config từ test. Dự đoán PQ↑, ViSQOL↑, E1↓, FAD≈/↓, KL≈, Mel≈/↑. Pilot rẻ: policy fit trên TRAIN timing/quality A rồi24 nguồn dev mới, so best fixed config matched compute; trần3GPU quota-h+2CPU-h. Kill nếu không thắng fixed policy hoặc chỉ đổi cost. Chưa launch vì A chưa có kết quả.

**M02 — coherence và edit veto (ý tưởng riêng).** B1 đưa X về S phục hồi chi tiết lẫn degradation. Đặt R=X−V; gate time-frequency từ coherence X/V và tỷ lệ |S−V|/|V|; chèn0,25R với RMS cap0,10S. Gần [observation adding/OA](https://arxiv.org/abs/2404.14860), [uncertainty enhancement](https://arxiv.org/abs/2305.08744), B1 nội bộ; không claim residual blending mới. Khác biệt thử nghiệm: residual qua codec bị chặn bằng edit S−V, không đơn thuần confidence learned. Dự đoán PQ≈/↑, ViSQOL↑, E1↓ nếu chi tiết liên quan, FAD≈, KL≈, Mel↑. Pilot24dev reuse X/V/S;3CPU-h method, chia comparator+aggregate cho mỗi method đưa trần5,34h. Kill theo `PILOTS.md`; nếu noise quay lại và KL vượt margin, không cứu bằng alpha khác.

**M03 — edit-orthogonal residual (ý tưởng riêng).** Cùng evidence với M02 nhưng cơ chế khác: thành phần R song song với E=S−V dễ undo restoration. Trừ real stereo projection perTF của R lên E, rồi scale0,25 và RMS cap0,10S. Gần [OPD/OA](https://arxiv.org/abs/2201.06685), [Rethinking Processing Distortions](https://arxiv.org/abs/2404.14860), [RESTORE](https://arxiv.org/abs/2609.28683). Projection đã biết; phần cần chứng minh là surrogate edit direction không cần clean inference. Dự đoán PQ≈/↑, ViSQOL↑, E1↓ có điều kiện, FAD≈, KL≈, Mel↑. Pilot/cost/gates giống M02. Kill nếu projection loại cả chi tiết đúng hoặc không vượt scalar gate; bài học cơ chế cần ablation trên nguồn mới.

**M04 — adapter decoder.** PhaseR và reconstruction-generation gap hỗ trợ codec-side; gần nhất [AudioGAR](https://arxiv.org/abs/2610.05691), [DisCoder](https://arxiv.org/abs/2502.12759), [codec latent enhancement](https://arxiv.org/abs/2510.26299). Chỉ khác nếu conditioning/trust region được gắn trực tiếp với lỗi localized của restoration; fine-tune thông thường không đủ novelty. Dự đoán PQ↑, ViSQOL↑, E1↓, FAD↓, KL≈, Mel↑; rủi ro gain Cv không transfer S. Pilot adapter hẹp trên16fit,24dev, trần6GPU+2CPU-h; kill ngay nếu Cv gain mà S không gain. FGD/DFT không tự được mở lại.

**M05 — codec response calibration (ý tưởng riêng).** Fit ridge complex frequency response C≈H·Cv trên16fit, shrink0,25, bound|H−1|≤0,10; freeze coefficients trước24dev, apply chỉ nhận S. Giả định lỗi decoder có phần hệ thống thay vì hoàn toàn phụ thuộc latent. Gần [LACE](https://arxiv.org/abs/2307.06610), [NoLACE](https://arxiv.org/abs/2309.14521), AudioGAR. Postfilter/linear system identification không mới; khác biệt kiểm là transfer calibration từ codec-clean sang restoration output và bảo toàn edits. Dự đoán PQ≈/↑, ViSQOL↑, E1≈/↓, FAD≈, KL≈, Mel↑. Pilot3CPU-h gồm fit; tổng phân bổ≤5,34h. Kill nếu correction không transfer hoặc vi phạm margin; không refit từ C dev.

**M06 — codec swap có bridge.** DAC/EnCodec reconstruct tốt hơn Oobleck ở PhaseR nhưng latent semantics chưa tương thích. Gần [DisCoder](https://arxiv.org/abs/2502.12759), [DAC](https://arxiv.org/abs/2306.06546), [EnCodec](https://arxiv.org/abs/2210.13438). Bridge từ Oobleck generated latent sang DAC là adaptation, chưa có novelty riêng. Dự đoán PQ↑, ViSQOL↑, E1↓, FAD↓, KL≈, Mel↑; shift có thể đảo mọi dấu. Pilot paired clean-latent bridge rồi frozen S-latent24dev, trần7GPU+2CPU-h. Kill nếu clean reconstruct tốt mà S transfer hỏng; cost cao nên chưa chọn.

**M07 — roundtrip-instability gate (ý tưởng riêng).** Giả định vùng S không ổn định qua decode-encode chỉ ra lỗi cần abstain; [Code Drift](https://arxiv.org/abs/2410.11025) cảnh báo roundtrip không idempotent, không phải projection clean. Gần Code Drift, [Restorative Speech Enhancement](https://arxiv.org/abs/2410.01150), M02. Khác biệt: dùng độ bất ổn để quyết định không chỉnh, không dùng roundtrip như truth. Dự đoán PQ↑, ViSQOL≈/↑, E1↓, FAD≈, KL≈, Mel≈. Pilot injected TRAIN artifacts để kiểm tín hiệu rồi24dev fixed gate,2GPU+3CPU-h. Kill nếu instability chỉ đo codec drift hoặc không phân biệt harmless controls.

**M08 — feature wrapping.** Codec mất chi tiết; truyền skip features từ input để giữ cấu trúc. Gần [StableSR](https://arxiv.org/abs/2305.07015), DisCoder và AudioGAR; chuyển image idea sang audio không tự mới. Khác biệt cần có veto theo restoration edit và ablation loại degradation leak. Dự đoán PQ↑, ViSQOL↑, E1↓, FAD≈, KL≈, Mel↑. Pilot tiny adapter16fit,24dev,6GPU+2CPU-h. Kill nếu giống blend frontier hoặc gain do capacity/clean leakage; chưa chọn vì cost/novelty.

**M09 — phase correction.** Vocos cho thấy representation phase quan trọng nhưng SC203 chưa định vị phase là lỗi chính. Gần [Vocos](https://arxiv.org/abs/2306.00814), [APCodec](https://arxiv.org/abs/2402.10533), [consistency loss](https://arxiv.org/abs/2409.16282). Ý tưởng dùng coherence/harmonic mask giữ phase input với magnitude S có nguy cơ giữ reverb. Dự đoán PQ≈/↑, ViSQOL↑, E1↓, FAD≈, KL≈, Mel≈. Pilot4source phase injection/control rồi24dev,3CPU-h; kill nếu mask đo lag/separator thay phase defect.

**M10 — stem refiner.** Paper A.10 nêu vocals/instruments, chưa đủ attribution từ detector. Gần [Music Source Restoration](https://arxiv.org/abs/2505.21827), [RESTORE](https://arxiv.org/abs/2609.28683), [Restore, Separate, Restore](https://arxiv.org/abs/2610.08284). Novelty yếu nếu chỉ cascade; cần uncertainty và cross-stem consistency có cơ chế. Dự đoán PQ↑, ViSQOL↑ vocal, E1↓, FAD≈, KL≈, Mel≈/↑. Pilot separate/recombine identity trước tiny refiner,5GPU+3CPU-h; kill nếu separator floor lớn hơn gain hoặc leakage tạo artifact.

**M11 — uncertainty ensemble.** Seed mode có thể deterministic; ensemble cần diversity thật. Gần [Fang et al.](https://arxiv.org/abs/2305.08744), [ArtiFree](https://arxiv.org/abs/2509.19495), M01. Chọn/average theo uncertainty là prior art; chỉ cân nhắc nếu uncertainty calibration music có transfer. Dự đoán PQ↑, ViSQOL≈, E1↓, FAD↓, KL≈, Mel≈. Pilot4source seed/config floor,24dev fixed selector,3GPU+2CPU-h. Kill nếu uncertainty không calibrated hoặc blending làm blur.

**M12 — codec gain/precision routing (ý tưởng riêng).** T0 cho FP16/AMP làm ViSQOL giảm; cân gain có thể giảm sai số ở stage nhạy nhưng chưa có evidence gain. Gần [The Equalizer](https://arxiv.org/abs/2602.15491), EnCodec và mixed precision. Tổ hợp đề xuất: sensitivity probe để giữ FP32 và chọn gain trước codec, inverse gain sau, bảo toàn restoration. Dự đoán PQ≈, ViSQOL≈/↑, E1≈/↓, FAD≈, KL≈, Mel≈/↑. Pilot paired4source dynamic-range probe rồi24dev,2GPU+2CPU-h. Kill nếu chỉ nhanh hơn nhưng mất quality; EXACT vẫn reference.

## Ba truy vấn mỗi ứng viên đã thực hiện

Mỗi dòng trong JSON ghi đủ ba chuỗi, trạng thái lần gọi và tên/URL kết quả. Cụ thể base queries lần lượt: M01 `adaptive inference audio diffusion`; M02 `coherence gated codec residual audio`; M03 `orthogonal projection audio restoration residual`; M04 `DisCoder AudioGAR decoder adaptation`; M05 `NoLACE codec postfilter`; M06 `DAC EnCodec codec alignment`; M07 `Code Drift roundtrip codec`; M08 `StableSR controllable feature wrapping audio`; M09 `Vocos phase restoration`; M10 `stem aware music restoration`; M11 `uncertainty aware ensemble speech enhancement`; M12 `audio codec gain precision`. Từng base query dùng `site:arxiv.org`, rồi hai query thêm `restoration` và `artifacts`. Query bổ sung M02/OA đã trả OPD và OA2024, khiến claim novelty phải hẹp hơn. Các query rộng trả nhiều bài không liên quan: chỉ bài nêu trong cơ chế được dùng, không coi số hit là mức mới lạ.

Scale-up chỉ hợp lý nếu pilot qua đầy đủ comparator/margins, replication trên nguồn mới và ít nhất một codec/model khác. Hiện chưa ứng viên nào đủ bằng chứng thành paper A/A*; ranking là thứ tự thử, không phải kết luận paper.
