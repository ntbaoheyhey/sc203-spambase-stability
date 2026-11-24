# K1+ scale — WIN trên TRAIN64 đã khóa

Đã kiểm 2026-11-18T06:25:16.410066+00:00: `aajayagh/sc203-v26-k1plus-owner-aggregate-r1` COMPLETE; 49 local output hashes và 47 result file pins PASS. Raw quyết định **WIN**, cả hai primary tail endpoints và toàn bộ năm whole-clip non-inferiority gates PASS; aligned sensitivity cũng WIN. Một phase2048 PNG giữ trên Kaggle, không tuyên bố kiểm hash ảnh cục bộ.

S_on=EXACT FP32 single pass trừ S_off=official loop, fixed arm trước dữ liệu. Đủ 64 nguồn TRAIN mới, 32 vocal/32 no-vocal, gồm pilot16 và48 nguồn bổ sung theo prereg; không lựa chọn arm trên pilot. Khác K5/K2, K1+ dùng toàn bộ64 cho gate đã khóa. Raw common support1320960; tail từ882000. Không đánh đồng whole/tail/windows với nguồn độc lập.

| Vùng / metric | Raw mean [CI95] | Aligned mean [CI95] |
|---|---:|---:|
| tail / pq | +0.307053715 [+0.229556951; +0.395786626] | +0.305731870 [+0.229159314; +0.392044548] |
| tail / visqol | +0.220619643 [+0.184963595; +0.257675235] | +0.220775763 [+0.185190182; +0.257846544] |
| whole / pq | +0.102103062 [+0.076298442; +0.131652446] | +0.098290868 [+0.073042863; +0.126784386] |
| whole / visqol | +0.069884835 [+0.058413654; +0.081723171] | +0.070459668 [+0.059067284; +0.082243483] |
| whole / mel_ssim | +0.042313367 [+0.037075327; +0.047778740] | +0.042378210 [+0.037125237; +0.047834930] |
| whole / kl | -0.000121718 [-0.000179457; -0.000071852] | -0.000122209 [-0.000179675; -0.000072455] |
| whole / cohort FAD | -0.005217893 [-0.013907926; +0.002059773] | -0.004371150 [-0.013010379; +0.002881143] |

Source-bootstrap10.000 draws, seed20261117; FAD giữ cùng indices raw/aligned trên đủ64 nguồn, chạy cùng owner aajayagh, không embedding transport. FAD giảm theo point nhưng CI cắt0; kết luận là non-inferiority trong margin+0,02, không superiority FAD. Margins cố định: ViSQOL−0,02, PQ−0,05, Mel-SSIM−0,005, KL+0,05, FAD+0,02, dùng CI bounds. Các primary/whole scalar đủ64, không missing source.

Runtime S_on−S_off: -5.233744431 [-5.668051835; -4.732741060] s/source; relative delta (tỷ lệ) -0.456447242 [-0.495010043; -0.412806635]. Mean S_on 6.123454397 s, S_off 11.357198827 s. Pipeline gồm policy/reference/export, setup tách riêng và first-call effects giữ nguyên. Đây là runtime inference, không thời gian scorer.

## Phạm vi diễn giải

WIN là outcome trên clip30s của implementation/model/config ghim. Không chứng minh giảm robotic vocal, generality model khác hoặc natural full-song. S_fix là restitch cùng chunks để xét cơ chế, không được chọn lại thay S_on. Long-proxy đã chấm INCONCLUSIVE_FULLSONG_GENERALITY; nó chỉ đo hình học trên đoạn lặp. K7 được xem xét tiếp sau hai prerequisite đã hoàn tất, không gọi proxy là bằng chứng nhạc dài thật.

Bộ score trộn position pilot và hai shard đầu scale với decision ở10 shard sau, chỉ gộp head/tail/whole raw/aligned chung. Numerical ruling đã được khóa trước outcome decision-scale; không chạy comparator thêm. Một-source fixture không bound sai số systematic toàn cohort hoặc FAD. Metadata `ci_scope=pointwise exploratory` trong scalar exporter là label chung; phép quyết định được áp dụng theo prereg đã khóa, OR hai endpoints, không nhận FWER/multiplicity control ngoài contract. `aligned_sensitivity.raw=true` là nhãn contract dùng chung; đã đọc worker tại submission commit: sensitivity lấy rows có aligned=true và aligned FAD, raw_decides=true vẫn là authority. Không sửa result nguyên gốc.

Clock geometry/2040-sample shortfall có prior art [upstream PR5](../v27/UPSTREAM_PRIOR_ART.md). Contribution ở đây là bỏ chunk dư cùng bằng chứng paired quality/runtime, không nhận clock fix là mới. V0/K6 KILL, v29 thiếu TRAIN selection và các giới hạn nhãn giữ nguyên.

Result SHA256 `9e16e6b83d0e63517d3a22c070a9970db1d564eb10b3dd6dcad14cdef63bb806`, cohort SHA256 `9d3f103ecf3c5483a815f728be2b53c802c346d56dacec86cf2c4321991765fb`, submission commit `696bbf1edbb05dfa0f836e4b3f00d27ef27dba69`. [Receipt độc lập](../../outputs/v28/provenance/k1plus_scale_verdict_verified.json), [result gốc](../../outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/collected/owner-aggregate/result.json), [prereg](../v26/prereg/K1plus.md). Không metric/bootstrap trên Mac.
