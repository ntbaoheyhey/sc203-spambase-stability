"""Package verified continuation; never change old scientific receipts or locks."""
from continuation_common import *
import collections

def main():
    stop();D=P('docs/v12');stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    previous=D/'ACCEPTANCE_v12.json';accept=read(previous);backup=CONT/'before-documents';backup.mkdir()
    mutable=['REPORT_v12.md','ACCEPTANCE_v12.json','HANDOFF_v12.md','SELF_GRADE.md','BLOCKERS.md','REPRODUCIBILITY.md','CLAIMS_LEDGER.md']
    for name in mutable:
        with (backup/name).open('xb') as f:f.write((D/name).read_bytes())
    paths={'predictor':CONT/'predictor-audit.json','waveform':CONT/'waveform-audit.json','pq':CONT/'learned-pq-repair1/learned-pq-audit.json','clap':CONT/'learned-clap-blocker.json','identity':CONT/'audio-identity-repair1/audio-identity-audit.json','integrity':CONT/'current-integrity.json','registry':CONT/'registry-continuation.json','failures':CONT/'failed-attempts-accounting.json','pdf':CONT/'paper-addendum/build-receipt.json','visual':CONT/'paper-addendum/visual-qa.json'}
    ev={k:artifact(p) for k,p in paths.items()};data={k:read(p) for k,p in paths.items()}
    rows=[json.loads(l) for l in REG.read_text().splitlines()]
    continuation=[r for r in rows if r['run_id'].startswith('v12_continuation_')]
    old=read(OUT/'compute-accounting.json');cpu=sum(r.get('cpu_s') or 0 for r in continuation)
    accounting={'utc':now(),'historical':artifact(OUT/'compute-accounting.json'),'by_account':old['by_account'],'total_t4_hours':old['total_t4_hours'],'new_t4_hours':0,'cap':60,'gate':58,'remaining_to_cap':old['remaining_to_cap'],'remaining_to_gate':old['remaining_to_gate'],'aajayagh_effective_cap_from_prior_quota':29,'aajayagh_remaining_to_effective_cap':old['aajayagh_remaining_to_effective_cap'],'quota_not_refreshed_after_H9':True,'prior_cpu_s_instrumented':old['cpu_seconds_instrumented'],'continuation_cpu_s_instrumented':cpu,'combined_cpu_hours_instrumented':(old['cpu_seconds_instrumented']+cpu)/3600,'unknown_cpu_failed_attempts':[r['run_id'] for r in continuation if r.get('cpu_s') is None],'exclusions':'Failed attempts CPU, shell/packaging/visual rendering/tests/research not measured; not whole-session CPU.','new_registry_run_ids':[r['run_id'] for r in continuation]}
    put(CONT/'compute-accounting-continuation.json',accounting)
    backlog=[
      {'item':1,'status':'complete_with_failed_check','evidence':[ev[k] for k in ['predictor','waveform','pq','clap','identity']],'reason':'CPU verification exhausted under fixed plan; CLAP stopped on numerical mismatch, no rerun or tolerance change.'},
      {'item':2,'status':'complete_previously','reason':'L2 ten new full texts; addendum d81e0a0 retained unchanged.'},
      {'item':3,'status':'blocked_H9_and_account_quota','reason':'Metadata403; whole474-source R2 needs7 margin hours >6.763328 available under conservative account cap. No new API/upload/submission.'},
      {'item':4,'status':'blocked_R2','reason':'P1-full329 and band oracle require complete R2; no half-cohort.'},
      {'item':5,'status':'complete_pilot_blocked_full_test','reason':'M4 primary analysis completed; R2/full/test prerequisites unavailable.'},
      {'item':6,'status':'complete_pilot_blocked_full_test','reason':'M3 runner-up150 trials and25 seed/ablation runs previously complete; no retuning.'},
      {'item':7,'status':'complete_pilot','reason':'M4 all183 systems, no-op and correlations previously complete; original numbers retained.'},
      {'item':8,'status':'complete_pilot_pending_delivery','reason':'Six-page paper preserves original five pages, adds receipt-based positive and negative audits; claims, venues and human-listening design retained.'},
      {'item':9,'status':'complete','reason':'Authorized CPU fallback extended with independent predictor, PCM metrics, PQ and identity; CLAP branch stopped.'}]
    summary={'utc':now(),'earlier_exit_claim_withdrawn':True,'earlier_exit_evidence':artifact(OUT/'backlog-closeout.json'),'resume':artifact(CONT/'resume.json'),'backlog':backlog,'remaining_valid_experimental_work':[],'stop_basis':'v12 section0 condition3 after completing independent CPU checks; H9/quota/R2 prerequisites and stopped CLAP audit remain blockers, not scientific success','remote_H9':artifact(OUT/'remote-H9.json'),'checks':ev,'accounting':artifact(CONT/'compute-accounting-continuation.json'),'task_fully_achieved':False,'R2_R3_R4_complete':False,'heldout83_scored':False,'new_gpu_hours':0}
    put(CONT/'continuation-summary.json',summary)
    evidence_section='\n'.join('- '+k+': `'+v['path']+'`, SHA256 `'+v['sha256']+'`.' for k,v in ev.items())
    audit_text=f"""# Kiểm chứng bổ sung v12

Đã xác minh bằng receipt; đây không phải chạy lại HPO hoặc chấm test.

| Phần | Kết quả | Bao phủ / giới hạn |
|---|---|---|
| ARM | {data['predictor']['predictions_checked']} dự đoán khớp trên {data['predictor']['runs']} lượt; sai số trung bình tối đa {data['predictor']['max_mean_error']:.3g} | 14/150 trial và25/25 seed/ablation; fit cùng sklearn, suy luận cây/MLP/nhãn/fold riêng |
| Waveform | {data['waveform']['metric_values']} giá trị đạt; max {max(data['waveform']['max_errors'].values()):.9g} ≤1e-7 | 4/64 nguồn,24/384 candidate và4target; FFT/SSIM/projection độc lập, mel primitive chung |
| PQ | 28/28 đạt; max {data['pq']['max_error']:.9g} ≤1e-4 | Checkpoint pin, CPU103859112 tham số; kiến trúc/toán tử mạng gốc, orchestration riêng |
| CLAP | FAIL tại nguồn1507582,alpha0.25: {data['clap']['result']['abs_error']:.12g} >1e-4 | Dừng mẫu thứ2, không retry/nới ngưỡng; nguyên nhân chưa xác minh |
| Identity | 948file/474nguồn khớp hashfile+PCM,0nhóm trùng khác nguồn/split | Không loại trừ near-duplicate, đổi gain hoặc crop khác |

P13 vẫn FAIL: CLAP không đạt và chưa đủ5% learned embedding. Kết quả này không xác định cache cũ sai hay nguyên nhân sai lệch; FAD/cấu hình/ngưỡng cũ giữ nguyên. Hai lỗi CPU khởi chạy (namespace resample và schema receipt) được sửa mỗi lỗi một lần, log và snapshot mã giữ lại; syntax lỗi trước launch ghi riêng. Ba lượt lỗi đều vào registry, CPU không đo ghi null.

## Bằng chứng

{evidence_section}

## Chưa làm / giả định

Không R2/R3/R4, P1-full329, bandoracle đầy đủ, fullmethod hoặc test83. Không suy PQ thành đánh giá người nghe; COHORT_DIAGNOSTIC chỉ mô tả. Không khẳng định độc lập toàn bộ solver sklearn hay toán tử mạng. Tổng GPU không tăng; mạng continuation chỉ downloader checkpoint public đã pin và GitHub delivery được phép.
"""
    (D/'AUDIT_CONTINUATION.md').write_text(audit_text)
    # Repair the report, not the immutable evidence or history.
    report=f"""# Báo cáo v12 - cập nhật sau kiểm chứng bổ sung

1. **Chưa hoàn tất mục tiêu toàn bộ:** R2/R3/R4 chưa chạy; metadata403 và quota riêng chặn. Không có kết luận tái lập F.
2. L2 đã chọn M4 chính14/18, M3 thử12/18;150trial pilot64 cũ, không phải held-out.
3. Pilot không đạt cải thiện Pareto; PQ M3=7.833152,ΔsoSonicMaster=0.052395<0.10; không tuning lại.
4. ARM kiểm39lượt/2496dự đoán khớp;112metric waveform đạt;28PQ đạt. Receipt trong AUDIT_CONTINUATION.md.
5. CLAP sai lệch0.000107280921027>0.0001 ở mẫu thứ2; dừng nhánh,không retry; **P13 vẫnFAIL**.
6. 948FLAC/474nguồn được hashfile+PCM lại; không trùng chính xác khác nguồn/split; chưa loại near-duplicate.
7. GPU aajayagh22.236672;lquangnhtt1.456868 lịch sử;tổng23.693540/60,gate58;GPU mới0.
8. Còn36.306460 tới trần,34.306460 tới gate; accountaajayagh còn6.763328<7 cần choR2; không có account2 được đặt tên.
9. Acceptance **38PASS/4FAIL/5NA**:S1,P3,P13,V8FAIL. V8 sửa từPASS vì lần dừng trước còn việcCPU hợp lệ.
10. Registry271dòng sạch;PDF6trang thêm audit,giữ5trang số liệu cũ. CPU đo{accounting['combined_cpu_hours_instrumented']:.6f}giờ,không phải toànCPU/wall-clock.
11. Đã làm phầnCPU còn hợp lệ;full/test vẫn bị chặn. Không gọiKaggle mới;reminder được dọn sau delivery theo receipt handoff.
12. **Một câu hỏi để mở nhánh bị chặn:** quyền dataset ref cũ và quota hợp lệ cho toànR2 đã được xử lý xong chưa?

## Đã xác minh

{evidence_section}
- Lần nối này không đổi3khóa khoa học,PREREGv11/v12,split,ledger,intent,selection; `current-integrity.json` kiểm cả dependencyhash và registryprefix từ1192370.
- GPU theo account ở `{CONT}/compute-accounting-continuation.json`; quota là snapshot trước403, không tự đọc lại.
- 53testPASS là lần kiểm trước tại `{OUT}/tests-complete-repair1.log`, không nói đã chạy lại53test trong continuation. Kiểm mới là thực chạy predictor/waveform/PQ/CLAP/identity và registry.
- Phụ lụcPDF được sinh trực tiếp từ receipt; visualQA đã xem6trang. PDF gốc và mọi sốHPO/ablation/statistic giữ nguyên.
- Gói continuation, push/PR và cleanup được đối soát riêng trong `docs/v12/handoff/`; SHA package được ghi sau commit, không đoán trước.

## Giả định / chưa kiểm

- Nguyên nhân processv8 cũ biến mất chưa xác minh; remote2shard chưa verified. Không suy archive local thành remote đã xong.
- Nguyên nhân sai lệchCLAP chưa xác minh; không khẳng định do CPU/GPU, kiến trúc, resample hoặc cache nếu chưa có bằng chứng.
- KiểmARM chia sẻ thư việnfit; kiểmPQ chia sẻ mô hình/toán tử. PCMhash chỉ phát hiện trùng chính xác. R2/full/test83 chưachấm,khôngFROZEN_SELECTION.
- COHORT_DIAGNOSTIC mô tả, không nhân quả; predictorPQ không thay nghe thử. Không tuyển/nghe/gửi/publish/merge.

## Sửa kết luận dừng trước và blocker

Kết luận “không còn backlog hợp lệ” tại `backlog-closeout.json` lúc15:03Z là quá sớm; receipt cũ giữ nguyên, bản này rút lại. V8FAIL giữ dấu vết dù đã tiếp tục. S1FAIL lịch sử về rawlog có absolute path vẫn giữ,tổng tự chấm tối đa3/10.

NhánhR2 bịH9(403) vàcapaccount chặn;CLAP audit bịmismatch chặn;full/test phụ thuộcR2. Không còn phép chạy hợp lệ theo backlog/khóa hiện tại; dừng theo v12mục0điều3 sau đóng gói, không tuyên bố hoàn tất tái lập. Chi tiết: BLOCKERS.md và `{CONT}/continuation-summary.json`.
"""
    (D/'REPORT_v12.md').write_text(report)
    # Append claims; leave old table byte-for-byte as a prefix.
    with (D/'CLAIMS_LEDGER.md').open('a') as f:
        f.write('\n## Kiểm chứng continuation\n\n')
        f.write('| Claim | Giá trị | Receipt + SHA256 |\n|---|---|---|\n')
        for k,value in [('predictor','39 lượt;2496 prediction;195 means'),('waveform','28 waveform;112 metrics;max2.4586574887131007e-8'),('pq','28 mẫu;max2.86102294921875e-6'),('clap','FAIL:0.0001072809210270892>1e-4;mẫu2'),('identity','948FLAC;474nguồn;0nhómtrùngkhácnguồn/split')]:
            f.write('|'+k+'|'+value+'|`'+ev[k]['path']+'` '+ev[k]['sha256']+'|\n')
    with (D/'BLOCKERS.md').open('a') as f:
        f.write('\n- P13 CLAP audit continuation: nguồn1507582,alpha0.25,sai lệch0.0001072809210270892>1e-4;dừng mẫu2,khôngretry/nớingưỡng. Nguyên nhân chưa xác minh. Receipt `'+str(paths['clap'])+'`. Waveform/PQ/predictor đã chạy vàđạt;không vìCLAPFAIL mà giấu các kết quả đó.\n')
    with (D/'SELF_GRADE.md').open('a') as f:
        f.write('\n## Continuation\n\nP13 vẫnFAIL vìCLAP vượt tolerance,dù predictor/waveform/PQ đạt. V8 chuyểnFAIL: lần dừngtrước chưa hếtviệcCPU hợp lệ. Khôngxóa lịch sử bằng việc chạytiếp. 38PASS/4FAIL/5NA; hardrulecap vẫn3/10. Receipt trong AUDIT_CONTINUATION.md.\n')
    with (D/'REPRODUCIBILITY.md').open('a') as f:
        f.write("""

## Continuation P13

Các lệnh đã chạy tuần tự dưới cùng biến PYTHONPATH/thread như phần đầu:

 - `../../.venv/bin/python scripts/v12/independent_predictor.py`
 - `python3 scripts/v12/fetch_audit_models.py` (public checkpoint GET duy nhất; không Kaggle; file partial giữ nguyên tên sau verify)
 - `../../.venv/bin/python scripts/v12/independent_waveform.py`
 - `../../.venv/bin/python scripts/v12/independent_learned.py pq` (lỗiCPU namespace trước metric)
 - `../../.venv/bin/python scripts/v12/independent_learned.py pq --attempt 2` (sửaCPU1lần,28mẫuPASS)
 - `../../.venv/bin/python scripts/v12/independent_learned.py clap` (FAIL mẫu2,dừng khôngretry)
 - `../../.venv/bin/python scripts/v12/audit_audio_identity.py` (schema cũ thiếuformats; sửaCPU1lần vào output mới,948hashPASS)
 - `python scripts/v12/paper_audit_addendum.py` dùng Pythonbundled Codex,reportlab4.4.9,pypdf6.21.4; ghépPDF gốc với phụlục,không compile lạiLaTeX/sửa số cũ.

Các launch receipt ghi PID/SHA; phiên bản script lỗi và sau sửa được giữ trong source-snapshots, hash khớplaunch; snapshot tạo sau, không giảvờ ghi trước. Failedrun đều appendregistry,CPUunknown=null. Không replay các lệnh trên vàooutput cũ: exclusive-create bảo vệreceipt. Learned audit bật HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1; không tokenizer/network. Kế thừa tolerance1e-7/1e-4 từ CPU replay v8 và ghi plan trước scoring. Không sửa tolerance theo sai lệch.
""")
    handoff=f"""# HANDOFF v12 - continuation {now()}

Branch research-v5-panel, parentHEAD1192370. Package continuation đang đóng gói; receiptpush/PR riêng theo sau, khôngđoánSHA.
Promptv12,v11/v11b phần khôngmâu thuẫn. Quyền:aajayagh,cap60/gate58;account2trống,khôngdùnglquangnhtt mới. H9remote403 giữ nguyên.

Đãxong: ARM39/2496khớp,wave112đạt,PQ28đạt;CLAPFAILmẫu2>1e-4,khôngretry. Identity948/474hashkhớp,0trùngkhácnguồn/split. Registry271clean. PDF6trangvisualPASS. Bằngchứng/hash ở AUDIT_CONTINUATION.md; ledger/khóa/prefix ởcurrent-integrity.json.

GPU:aajayagh22.236671548;lquangnhtt1.456868023lịch sử;tổng23.693539570/60,gate58;GPUmới0. Accountaajayaghcap29,còn6.763328<7R2. CPUđo{accounting['combined_cpu_hours_instrumented']:.6f}giờ,cóphầníchưađo,khôngđồngnhấtwallclock.
Intent:s1original+recovery1giữ(1/2),s2originalgiữ(0/2);khôngGPUintent;khôngphátlại. Shardchưaupload/verified.
Khóa:PREREGv12fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359,d81e0a0;v115771de80...9232,split7ea91bab...b022giữ. Test83/test128khôngchấm;khôngFROZEN_SELECTION.

Khôngcònworkerthínghiệm;reminder81952/caffeinate81954cònchờDONEsauPhaseZ. Khônggửisignal. PID93281 thuộcworktreekhác,khôngđụng.
V8FAIL:rútlạikếtluậndừng15:03;S1/P3/P13vẫnFAIL. Backlogđãđốisoátởcontinuation-summary.json.

Tiếpchínhxác:hoànthiệncommit/pushnhánh,updatebodyPR4,ghiDONEvàcleanupreceipt;khôngKaggle/GPU/upload. Sauđókếtthúctheođiều3v12vìR2H9/quota,full/testprerequisite,CLAPstop. ĐâykhôngphảituyênbốxongR2. MộtphiênmớiphảikiểmSTOP/intent/hashvàblocker;khôngtựresetH9.
"""
    (D/'HANDOFF_v12.md').write_text(handoff)
    (D/'handoff'/('HANDOFF_'+stamp+'.md')).write_text(handoff)
    changes={
      'P2':('PASS','ID split giữ; thêm hashfile+PCM948FLAC: không trùng chính xác khác nguồn/split; chưa loại near-duplicate.',[ev['identity'],ev['integrity']]),
      'P13':('FAIL','Đã kiểm độc lập predictor39lượt,112metricPCM,28PQđạt. CLAP sai lệch0.000107280921027>1e-4 ởmẫu2; dừng,khôngretry/nới ngưỡng. Fit/toán tử vẫn chung thư viện.',[ev[k] for k in ['predictor','waveform','pq','clap']]),
      'S8':('PASS','Registry271dòng sạch,3failedattemptappend,CPUunknownnull;snapshotmãhashkhớplaunch;prefixcũgiữ. Executorv11thiếuhash vẫn là lịch sử.',[ev['registry'],ev['failures'],ev['integrity']]),
      'P10':('PASS','PDF6trang thêm audit từreceipt,5tranggốcgiữnguyêntext,sốpilotkhôngđổi;visualQAđạt.',[ev['pdf'],ev['visual']]),
      'V8':('FAIL','Lầnđónggói15:03khẳngđịnhhếtbacklogquásớm;continuationchứngminhcònviệcCPUđãlàm. Khôngxóalịch sửdừngsớm dùđãtiếptục.',[artifact(CONT/'continuation-summary.json'),artifact(CONT/'resume.json')]),
      'V9':('PASS','S8attestedprospective;P3chưaR2;P13naycókiểmlearnednhưngCLAPFAIL,nêurõbằngchứngkhôngsửasố.',[ev['clap'],ev['pq'],ev['registry']]),
    }
    for r in accept['criteria']:
        if r['id'] in changes:
            status,reason,evidence=changes[r['id']];r.update(status=status,reason=reason,evidence=evidence)
        else:
            for e in r['evidence']:
                if e['path'].startswith('docs/v12/'):e['sha256']=sha(e['path'])
    accept['utc']=now();accept['scope']='pilot64 CPU continuation; failed CLAP audit disclosed; R2/full/test unavailable';accept['counts']=dict(collections.Counter(r['status'] for r in accept['criteria']))
    accept['previous_snapshot']=artifact(backup/'ACCEPTANCE_v12.json');accept['continuation_summary']=artifact(CONT/'continuation-summary.json')
    (D/'ACCEPTANCE_v12.json').write_text(json.dumps(accept,ensure_ascii=False,indent=2)+'\n')
    status=read(OUT/'status.json');status.update(utc=now(),phase='Z_continuation_delivery',state='running',next='commit/push, PR4 body, DONE and cleanup; no new experiment',acceptance_counts=accept['counts'],cpu_hours_instrumented=accounting['combined_cpu_hours_instrumented'],task_fully_achieved=False)
    (OUT/'status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
    print('packaged continuation',accept['counts'],'CPU hours',accounting['combined_cpu_hours_instrumented'],flush=True)

if __name__=='__main__':main()
