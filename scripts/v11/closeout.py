"""Prepare truthful Phase Z report/acceptance from completed local evidence."""
import collections,datetime as dt,json,math,pathlib,subprocess,time
from common import *

def main():
 h=read(OUT/'pilot-hpo.json');p1=read(OUT/'pilot-p1.json');imp=read(OUT/'importance-summary.json');fig=read(OUT/'figures-manifest.json');audit=read(OUT/'independent-audit.json');best=h['best'];ledger=read('outputs/v8_20261107T051659Z/budget-ledger.json');spent=ledger['charged_t4_hours']
 registry=[json.loads(l) for l in REG.read_text().splitlines()];cpu=sum(r.get('cpu_s',0) or 0 for r in registry if r['run_id'] not in ['pilot_hpo_summary'])
 # Parent summaries carry cumulative times. Account phase totals once, never sum trial + parent twice.
 phase_times=[read(OUT/p) for p in ['pilot-complete.json','importance-summary.json','figures-complete.json','independent-audit.json','final-local-audit.json']]
 cpu=sum(r['cpu_s'] for r in phase_times);wall=sum(r['wall_s'] for r in phase_times)
 put(OUT/'compute-accounting.json',{'scope':'measured pilot, importance, independent aggregation, figures; excludes process teardown, shell/research/compilation/test CPU not instrumented','cpu_seconds':cpu,'cpu_hours':cpu/3600,'sum_phase_wall_seconds':wall,'t4_hours_new':0,'ledger':artifact('outputs/v8_20261107T051659Z/budget-ledger.json'),'charged_t4_hours':spent,'cap':36,'gate':34,'remaining_to_cap':36-spent,'remaining_to_gate':34-spent})
 checks=[]
 def c(id,status,reason,*paths):checks.append({'id':id,'status':status,'reason':reason,'evidence':[artifact(p) for p in paths]})
 gate=next(OUT.glob('overnight-gate-*.json'));proposed=next(OUT.glob('gate-amendment-PROPOSED-*.json'))
 c('S1','PASS','Không API/upload/GPU mới, không thay science locks; nhánh offline và phụ lục giới hạn.', 'docs/v11/REPRODUCIBILITY.md','docs/v11/RULE_AUDIT.md',OUT/'final-local-audit.json')
 c('S2','PASS','Khối xác nhận gốc nguyên văn trống → offline.',gate)
 c('S3','PASS','Ledger không đổi, GPU mới 0; ≤34.',OUT/'compute-accounting.json')
 c('S4','PASS','PROPOSED only vì chưa có XAC_NHAN_3; không nối launcher cũ.',proposed,OUT/'tests-final.log')
 c('S5','PASS','Toàn bộ tests v8/v11 đã chạy, log có count.',OUT/'tests-final.log')
 c('S6','PASS','948 FLAC, 2 archive và 3 khóa A0 khớp; final kiểm lại khóa/ledger.',OUT/'a0-audit-20261107T134644Z.json',OUT/'final-local-audit.json')
 c('S7','NA','Cổng account đóng; remote chưa xác minh. Không suy upload hoàn tất từ local.',gate)
 c('S8','FAIL','Registry cấu trúc/hash sạch và scientific runs có launch hash, nhưng wrapper compile đầu thiếu hash lúc launch; đã ghi correction và failed run, không suy ngược.',OUT/'registry-final.json',OUT/'compile-launch-correction.json')
 c('S9','NA','R2 chưa được phép, không có kết quả tái lập mới.',gate)
 c('S10','NA','R3/R4/F đòi R2 đầy đủ; không áp trên pilot.',gate)
 c('S11','PASS','Report tách đã xác minh và giả định.',OUT/'pilot-hpo.json')
 c('S12','PASS','Lệnh, commit trước pilot, phiên bản, seed và launch hash đã lưu.', 'docs/v11/REPRODUCIBILITY.md',OUT/'prereg-commit.json',OUT/'pilot-launch.json')
 c('S13','PASS','Ghi tái lập một phần 474, không full official test.', 'paper/v11/main.tex')
 c('S14','PASS','Blockers tối đa 5 mục với khuyến nghị; next tối đa 3.', 'docs/v11/BLOCKERS.md','docs/v11/NEXT_EXPERIMENTS.md')
 c('S15','NA','Chờ verify push + PR body ở delivery receipt cuối; không gọi hoàn tất trước.', 'docs/v11/HANDOFF_v11.md')
 c('P1','PASS','PREREG commit trước pilot; không R2 đọc/tạo mới.',OUT/'prereg-commit.json')
 c('P2','PASS','62 consumed quarantine, 0 overlap val; split P247/82/83; chỉ ID-level, alias âm thanh khác ID chưa kiểm.',OUT/'split-final.json')
 c('P3','FAIL','Pilot rút gọn: G-P1 FAIL; chưa đầy đủ band oracle và headroom 6 metric/full cohort.',OUT/'pilot-p1.json',OUT/'pilot-headroom.csv')
 c('P4','PASS','Nhánh pilot cho phép rút gọn: 40 trial G/C có all defaults; band/smoothing chưa chạy.',OUT/'pilot-hpo.json',OUT/'registry-final.json')
 c('P5','NA','Offline pilot đi thẳng P4/P6/P7; không P3 ablation.',gate)
 c('P6','PASS','ARM + SonicMaster 13 objective/metric, fANOVA/PED, 200 bootstrap, range, CV, interaction/marginal; caveat inactive.',OUT/'importance-summary.json')
 c('P7','NA','Không P5, không chấm test; không tạo freeze giả.',gate)
 c('P8','NA','Held-out 10-seed và Holm/Wilcoxon chưa mở; không suy từ OOF.',gate)
 c('P9','PASS','8 hình và bảng/NA từ registry/hash; T2 pilot không thay held-out.',OUT/'figures-manifest.json')
 c('P10','PASS','Khung tiếng Việt biên dịch được, mọi số có claims ledger.',OUT/'paper-build-font-repair1/compile-receipt.json',OUT/'paper-visual-check.json','docs/v11/CLAIMS_LEDGER.md')
 c('P11','PASS','Venue nguồn mở + năm; phần không mở ghi chưa xác minh, chưa sẵn sàng A/A*.', 'docs/v11/VENUES.md')
 c('P12','PASS','24 cặp validation local, blank sheet, chưa gửi/nghe thử.',OUT/'listening/manifest.json')
 c('P13','FAIL','Aggregate pilot/P4, F1/F5/T2pilot và 24 ô bản thảo đã kiểm độc lập; waveform20/384, covariance FAD2/40. F6 chưa tái tính độc lập; learned PQ/CLAP chỉ cache.',OUT/'independent-audit.json',OUT/'final-local-audit.json',OUT/'pilot-inputs.json')
 c('P14','PASS','Tối đa 3 đề xuất, có nguồn/dự toán/quyền; chưa chạy.', 'docs/v11/NEXT_EXPERIMENTS.md')
 c('P15','PASS','17 nguồn ban đầu +2 split, đủ nguồn mới; Phase L commit trước PREREG. Mức abstract/full ghi rõ.', 'docs/v11/LIT_REVIEW.md',OUT/'literature-access.json')
 c('P16','PASS','Báo âm, candidate=copy, không claim cải thiện/test.',OUT/'pilot-hpo.json', 'paper/v11/main.tex')
 c('W1','PASS','Tests6/6, shellcheck unavailable conditional; snapshot helper sửa format, không quyền mới.', 'docs/v11/handoff/REMINDER_TESTS.md','docs/v11/handoff/helper-amendment-20261107T1403Z.json','docs/v11/handoff/helper-process-correction-20261107T1416Z.json')
 c('W2','PASS','CLI help kiểm; gửi thật chưa kiểm → PUSH_MODE none, không AppleScript typing.', 'docs/v11/handoff/PUSH_CHANNEL_TEST.md')
 c('W3','NA','Chưa quan sát hai chu kỳ 60 phút; không coi test --once là nhịp thật.', 'docs/v11/handoff/reminder.log')
 c('W4','NA','Chưa đủ 45 phút để quan sát snapshot tự động thứ hai; có snapshot đầu và snapshot kiểm tay.', 'docs/v11/handoff/AUTO_SNAPSHOT_latest.md')
 c('W5','PASS','Handoff đủ mục, khoảng cách dưới 75 phút; commit/push lịch sử được verify.', 'docs/v11/HANDOFF_v11.md')
 c('W6','PASS','Scope test chỉ handoff; không network/GPU từ reminder.', 'docs/v11/handoff/REMINDER_TESTS.md')
 c('W7','NA','Chờ DONE và quan sát exit/lock cleanup sau delivery.', 'docs/v11/handoff/reminder.log')
 put('docs/v11/ACCEPTANCE_v11.json',{'utc':now(),'criteria':checks,'counts':dict(collections.Counter(r['status'] for r in checks)),'pending_delivery':['S15','W7'],'scope':'offline pilot; full R2/held-out gated'})
 counts=collections.Counter(r['status'] for r in checks)
 report=f'''# Báo cáo chạy v11 + v11b

## Tóm tắt (12 dòng)
1. Đã chạy A0/W/B-offline/L, pilot P1/P2, importance P4, P6 và khung P7; đang đóng gói Z.
2. R2/R3/R4 chưa chạy: toàn bộ ô xác nhận còn trống; không gọi Kaggle/upload/GPU.
3. G-P1 pilot **FAIL**, 0 metric tham chiếu vượt ngưỡng; hướng **P-B**.
4. Pilot {h['n_trials']} trial, 64 validation cũ, 5-fold; trial {best['number']} chọn alpha0 trên 64 nguồn, bằng copy-input.
5. ΔPQ ARM−SonicMaster = {best['pq_delta']:.6f}; không cải thiện vượt copy-input, không kết quả held-out.
6. 62 nguồn consumed được cách ly; P metadata247/82/83; R2 vẫn474, không reweight.
7. GPU {spent:.6f}/36; còn {36-spent:.6f} tới trần, {34-spent:.6f} tới gate34; GPU mới0.
8. CPU đo được {cpu/3600:.6f} giờ; chưa bao gồm teardown/shell/research/compile/test CPU không instrument.
9. 8 hình (F1–F6 + 2 phụ lục), CSV nguồn, 24 cặp A/B local; chưa nghe thử; paper là khung, chưa sẵn sàng A/A*.
10. Acceptance tạm: {counts['PASS']} PASS / {counts['FAIL']} FAIL / {counts['NA']} NA; S15/W7 chờ delivery cuối.
11. Gate chỉ PROPOSED; mã/ledger cũ60/58 không được vận hành; receipt/lock/intent cũ giữ nguyên.
12. **Câu hỏi duy nhất:** Bạn có muốn điền đầy đủ khối xác nhận v11 để mở đối soát private và R2 trong trần36/gate34 không?

## Đã xác minh

- `outputs/v11_20261107T134644Z/a0-audit-20261107T134644Z.json`: 948 FLAC,2 archive,3 khóa khớp. Final audit xác nhận không submission-intent mới, ledger giữ hash.
- PREREG SHA256 `{sha('docs/v11/PREREG_v11.md')}`, commit85e4d58 trước pilot; split-final SHA256 `{sha(OUT/'split-final.json')}`.
- `pilot-p1.json` và `pilot-hpo.json` ({sha(OUT/'pilot-hpo.json')}) chứa toàn bộ số pilot, 40 CSV theo nguồn. G-P1 FAIL là kết quả trên lưới rút gọn validation, không chứng minh mọi adaptive mixing thất bại.
- `importance-summary.json`: 13 bảng metric/objective, mỗi bảng200 bootstrap; nguồn inference48 cấu hình cũ. Xem CV R², biên độ/ngưỡng và confounding tham số inactive.
- `independent-audit.json`: 200 mean trial kiểm scalar +2 FAD covariance,7 CI pilot và mẫu CI importance; chỉ công nhận phạm vi aggregation. Waveform20/384 khớp SHA256 trong pilot-inputs.
- `figures-manifest.json`, `claims.json`, registry-final, tests-final, compile-receipt và paper-visual-check là chuỗi bằng chứng cho gói. Audio local không push; không publish/merge/comment.

## Giả định / chưa kiểm

- Không có metadata remote mới, không xác minh nguyên nhân process v8 chết; 403 lịch sử vẫn cần người kiểm token/owner.
- Không R2 được công nhận, không F/R3/R4, không train SonicMaster, không band oracle đầy đủ, không ablation/full150 trial/10seed/held-out mới. Không claim tái lập đầy đủ hoặc cải thiện paper.
- Copy thắng metric tham chiếu không chứng minh chất lượng nghe tốt hơn. COHORT_DIAGNOSTIC chỉ mô tả, không giải thích nhân quả. Chưa kiểm alias âm thanh giữa sourceID khác nhau.
- Nhịp45/60 phút chưa đủ thời gian quan sát; PUSH_MODE=none, không bơm chat. Caffeinate không bảo đảm qua tắt máy/gập không nguồn. Phase Z sẽ tạo DONE và kiểm cleanup.

## Blocker và đề xuất

Quyền trống; 403 lịch sử; gate cũ chưa amend; headroom pilot không đạt. Xem BLOCKERS/NEEDS_HUMAN. Khuyến nghị trước hết quyết định có mở R2 không; giữ kết quả âm, không tuning lại từ validation/test. Ba bước tối đa có dự toán và nguồn ở NEXT_EXPERIMENTS.
'''
 P('docs/v11/REPORT_v11_overnight.md').write_text(report)
 P('docs/v11/SELF_GRADE.md').write_text('''# Tự chấm v11 (tạm trước receipt delivery)

| Nhóm | Điểm / phần mở | Lý do |
|---|---:|---|
| Tuân thủ/an toàn | 1.8 / 2.0 | Offline, gate đúng; chờ push/PR/DONE cuối |
| Toàn vẹn/registry/tái lập | 1.4 / 2.0 | Hash/registry sạch; thiếu hash wrapper compile đầu, độc lập F6/PQ/CLAP chưa đủ, alias audio chưa kiểm |
| Tái lập trung thực | 0.5 / 0.5 | Phần báo phạm vi/tách giả định đạt; 1.0 điểm kết quả R2 NA do quyền |
| Khoa học phần P mở | 1.8 / 2.0 | Pilot40, importance, research; headroom âm, thiếu phần P1 đầy đủ; 1.0 điểm held-out/ablation NA |
| Sẵn sàng paper | 1.1 / 1.5 | Khung + hình + gói nghe; novelty/ngoại suy/nghe thử chưa có |
| Tổng | 6.6 / 8.0 phần mở | Quy đổi 8.25/10 **chỉ phần mở**, không đánh đồng readiness |

Đánh giá sẵn sàng paper: chưa sẵn sàng gửi. Không trừ vì kết quả âm; trừ vì thiếu phạm vi/kiểm độc lập model, hạn chế thiết kế và delivery đang chờ. Số đầy đủ PASS/FAIL/NA ở ACCEPTANCE. Không dùng điểm quy đổi để nói đã hoàn thành R2/P0–P7 đầy đủ. Chưa có vi phạm luật cứng được phát hiện; nếu audit phát hiện thì cap≤3 áp dụng.
''')
 status('Z_packaging','running','push, update PR4, DONE, verify reminder exit')
if __name__=='__main__':main()
