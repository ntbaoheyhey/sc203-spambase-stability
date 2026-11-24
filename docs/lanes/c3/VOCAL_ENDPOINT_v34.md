# Endpoint vocal trên DEV_FIT32

Đại lượng chính là phần lỗi vocal của S vượt sàn separator mà một arm lấy lại so với C, tính riêng theo separator và từng mức w hoặc α. C3 viết định nghĩa này trước khi xem số vocal của IAD trong phiên v34. Job E2 thừa kế đã tạo output trước đó. Vocal Multi-Mel-SNR của HTDemucs trong job E2 là metric phụ riêng.

**Panel.** Dùng cả 17 nguồn có nhãn vocal upstream trong DEV_FIT32 (2 ở E2, 15 ở cohort mới), bảy biến thể mỗi nguồn. Tách C, X, Cv, S, từng IAD và từng blend cùng đoạn. Ghi riêng Cv sạch D(E(C)) của phép khoanh vùng v29, tức C_ORACLE_ROUNDTRIP, và Cv_FLOAT = D(E(X)) của baseline v33. Giữ trống phiên bản còn thiếu. E2 oracle và E3 dùng latent dự đoán có nhãn arm riêng. DEV_FIT lấy từ các nguồn SonicMaster đã thấy khi huấn luyện.

**Phép đo.** Dùng HTDemucs, SCNet-small và Mel-Band RoFormer (melband_kj) với cấu hình v29. So vocal của mỗi phiên bản với vocal của C do cùng model tách. Điểm chính dùng stereo 44,1 kHz, 1.320.960 khung đầu, raw whole và gain gốc. Gọi u và v là hai stem. Khoảng cách d = sqrt(mean((u−v)²) / (0,5 × [mean(u²) + mean(v²)] + 10⁻¹²)). Khi cả hai công suất dưới 10⁻¹⁰, ghi thiếu và lý do. Sensitivity dùng lag ±4.410 mẫu cùng support chung như v29. [Khoảng cách và support](../../../scripts/v29/localisation_metric_helpers.py)

**Sàn.** Với mỗi model và nguồn, F là giá trị lớn nhất giữa calibration TRAIN đã khóa và hai khoảng cách chéo giữa vocal của C do model đó và mỗi model còn lại tách. Thiếu đối chiếu thì F thiếu. Báo d(X), d(Cv), d(S), d(IAD), d(blend), F và số nguồn theo từng model. [Calibration TRAIN](../../../outputs/v29/provenance/train_selection_residual_v29b.json)

**Tổng hợp.** Ghép đúng nguồn, biến thể, model và support giữa S, arm và sàn. Tính trung bình bảy biến thể trong từng nguồn và cân đều các nguồn đủ bảy cặp. R = meanᵢ[dᵢ(S) − dᵢ(arm)] / meanᵢ[dᵢ(S) − Fᵢ]. R = 0 tương ứng với S, R = 1 tương ứng với khép hết khoảng cách trên sàn. Giữ giá trị âm và trên 1. Báo tử số, mẫu số, số nguồn, cặp thiếu và lý do. Nếu mẫu số ≤ 0, tỷ lệ không xác định. Bootstrap ghép theo nguồn, 10.000 draw, seed 20261120, dùng chung draw giữa arms và tính lại cả tử lẫn mẫu. CI95 percentile pointwise cho R khi có ít nhất hai nguồn và mẫu số dương ở mọi draw. Nếu khoảng mẫu số chạm 0 hoặc một draw không xác định, ghi số draw đó và CI của hiệu tuyệt đối.

**Diễn giải.** R là proxy theo separator cho sai khác của toàn đường xử lý. So Cv sạch với C mô tả nhánh codec. R đơn độc không quy phần phục hồi cho riêng tầng VAE hay đo độ tự nhiên qua tai người. Báo từng separator và dấu của hiệu. Bảng IAD theo loại lỗi chỉ giao sau khi C1 khóa FOCUS. [Giao thức khoanh vùng](../../v29/PREREG_LOCALISATION.md)

**Contrast phụ theo C1-090, 17:31 UTC ngày 20/11.** Với bốn nguồn E2, chỉ hai nguồn có nhãn vocal. Giữ cùng latent E(C) và cùng support. Trong mỗi separator, thay d(S) ở cả tử và mẫu bằng d(C_ORACLE_ROUNDTRIP). Tử là mean[d(Cv sạch) − d(IAD oracle)] và mẫu là mean[d(Cv sạch) − F]. Báo cả hai thành phần, n thực, CI95 của hiệu và tỷ lệ theo đúng điều kiện mẫu số ở trên. Phép bổ sung dùng lại các khoảng cách đã sinh, không thay endpoint chính. Khi ghi bổ sung, job panel ba separator còn chạy và C3 chưa mở các khoảng cách của nó.

## Đối chứng DFT0, POST và EQ từ C4

DFT0 và POST có cùng 119 biến thể vocal của panel chính. DeepAFx-ST EQ có chín biến thể vocal trên chín nguồn trong số 17 biến thể dark/xband đơn mà C4 đã render. Với EQ, C3 ghép từng khoảng cách tới stem C theo đúng chín row_id ở cả EQ và arm tham chiếu. Mỗi separator có số nguồn, số cặp, hiệu khoảng cách EQ trừ tham chiếu và CI95 theo nguồn. Khoảng âm tương ứng với EQ gần stem C hơn. Tỷ lệ phục hồi dùng S và sàn trên cùng các biến thể đủ điểm. Khoảng cách của riêng arm có thể có độ phủ lớn hơn hiệu ghép.

C3 chấm bổ sung các waveform mới của C4, rồi ghép với các khoảng cách đã lưu từ lượt vocal thực dụng. Mỗi hàng giữ digest của clean, arm và recipe separator. Phép ghép chỉ dùng DEV_FIT. [Kết quả chấm bản phối EQ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-full-r1/result.json)
