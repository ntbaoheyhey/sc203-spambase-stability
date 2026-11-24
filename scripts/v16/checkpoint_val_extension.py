"""Publish a portable semantic checkpoint while the unchanged fixed run continues."""
from common import *


def main():
    ctx=launch('validation-coverage-checkpoint',__file__,parameters=dict(new_gpu_hours=0,selection_trials=0))
    dest=OUT/'validation-coverage-checkpoint';dest.mkdir()
    handoff=DOCS/'HANDOFF_v16.md';(dest/'HANDOFF.previous.md').write_bytes(handoff.read_bytes())
    log=(OUT/'official-fixed-full-dispatch.log').read_text()
    progress=[json.loads(line) for line in log.splitlines() if line.startswith('{') and 'new_completed_this_attempt' in line]
    count=1+progress[-1]['new_completed_this_attempt']
    plan=read(OUT/'val-coverage-extension-plan-v4/plan.json')
    assert plan['new_samples']==72 and plan['sources']==64 and not plan['remaining_missing_normalizer_cells']
    text=f'''# v16 handoff — fixed B1 running; validation coverage repaired

Semantic checkpoint: {now()}. Continue until 2026-11-09 13:00Z or a real root STOP.
Use the existing shared-project `.worktrees/research-v5-panel`, branch research-v5-panel.
Do not modify the other home clone. PR4 must remain private/open/draft/unmerged.

## Verified

The user explicitly approved the KL/PQ/lag amendments, including the latest reply:
“Đồng ý chạy theo protocol sửa đổi, công khai các sai lệch”. The original authorization
was committed at356e9f90, and the canonical audit/source adapter at868748d8.
Do not ask again. The original387lag flags,139KLfailures and4PQfailures remain
failed external checks. The canonical audit passed15/15internal controls on50
original baseline samples/150pairs; it does not establish exact external parity.

The first fixed-test sample completed with a durable receipt. PID31306 is running
the unchanged controller with `--maximum-samples 1400`; at this snapshot at least
{count}/1400samples have completed. Outputs live in b1-official-fixed and
local-only/b1-official-fixed under the v16 output root. This is real fixed-formula
B1 evaluation, with every comparator in the pinned canonical runtime. There is
no complete-cohort B1 verdict yet. Do not inspect partial results to choose a method.
Do not kill, duplicate or edit bound source/metadata files while it runs.

The val64 coverage audit proves all5inner studies lack fitting-only denominators.
No trial has run. Additional single variants alone still leave one missing airy
cell. A metadata-only greedy plan adds8variants (3single,5double) from the SAME64
official-val sources; all old samples and every inner/outer source fold remain.
There are72samples and zero missing fitting-label cells. Numeric denominator
adequacy remains unverified. See WS5_VALIDATION_COVERAGE_EXTENSION.md and
val-coverage-extension-plan-v4. Restricted-search FAILs remain preserved.

HF viewer download returned502 before any audio. A distinct pinned-parquet range
reader is downloading the8pairs (val-extension-parquet), with no automatic HTTP
retry. Each clean PCM16 hash must equal its already-verified source's clean WAV.
After verification, generate8V/S pairs using generate_val_extension_mps.py.
It is float32 MPS, with the previously authorized positional patch and8/8control,
same checkpoint/seed0/Euler10/guidance1/mode. Record the mixed T4/MPS validation
limitation. No extra T4 reservation is taken; the original1h remains fully charged.

D1 MD/PDF remain delivered and unchanged at7e97845e. Research reading requirements
pass15sources (11recent); novelty rubric14/21FAIL, no training recommendation.
Existing5600testWAV,256valWAV,98overlap/device and baseline/FAD reports remain.

## Exact next steps

1. Check fixed-test PID31306 and download process; preserve receipts and inherited
   processes. Complete parquet download, then launch committed MPS generation once.
2. Verify the32additional WAVs and commit a separate extension manifest. Extend
   only the currently unbound b1_val_protocol adapter; never modify the live fixed
   controller's b1_official_plan.py or old val/test/fold manifests.
3. Connect the72rows to the already-implemented validation provider/controller,
   keeping every old source fold. Verify real common-prefix identity control, then
   run at most150allocations total over5seeds. Preserve failures and source-CV.
   Commit FROZEN_SELECTION before one selected-config test score; no test tuning.
4. On completion of1400fixed scores, run b1_official_analysis.py with statistics
   checkpoint recovery. Add lag-flagged/unflagged descriptive reports per
   LAG_STRATA_REPORT_SPEC.md without changing the4600-slot Holm family.
5. Update genuine results/listening kit and paper. User recruits listeners only.
6. Check STOP before launches/every15min, semantic handoff+commit+push<=60min.
   Reminder PID56534 remains. FinalZ only at13:00Z or a real STOP, with A1–A20.

Ledger35.495520382encumberedT4h. No new allocation/training. F4<=2h conditional.
GitHub connector transport failed; authenticated local git/gh is available.

## Assumed / unresolved

Full B1 runtime/storage, efficacy, selected configuration, fANOVA/PED-ANOVA and
human listening results are not established. Physical lag and exact external
parity are unresolved and disclosed. Validation expansion fixes metadata support,
not device equivalence, effect coverage beyond12labels, or statistical power.
Historical path/cadence deviations remain in OPERATIONAL_DEVIATIONS.md.
'''
    handoff.write_text(text)
    quick=DOCS/'TA_QUICK_STATUS_20261109.md'
    q=quick.read_text();q=q.replace('Trạng thái lúc 06:20 VN.', 'Cập nhật sau 07:00 VN; số hoàn tất chính xác xem handoff hiện hành.')
    q=q.replace('B1 là hướng cải tiến đang chuẩn bị kiểm nghiệm; hiện chưa có kết quả B1 để so thắng với SonicMaster.',
        'B1 đã bắt đầu chạy thật theo protocol sửa đổi được duyệt; chưa đủ 1.400 mẫu để kết luận có vượt SonicMaster hay không.')
    start=q.index('**Vì sao chưa chấm B1:**');end=q.index('Nguồn:',start)
    q=q[:start]+f'''**B1 đang chạy:** ít nhất {count}/1.400 mẫu đã lưu kết quả tại checkpoint này. Cả B1-0/B1-C và các đối chứng dùng cùng môi trường chấm cố định. Người dùng đã duyệt protocol sửa đổi; 387 cờ lag, 139 sai khác KL và 4 sai khác PQ vẫn được công khai là kiểm tra gốc chưa đạt. Không dịch audio, loại mẫu hay đổi bảy tiêu chí thắng.

**Validation:** 64 mẫu ban đầu thiếu nhãn ở một số phần fitting của cross-validation, nên chưa khởi chạy trial. Đã chọn thêm 8 biến thể từ chính 64 nguồn bằng metadata, giữ nguyên mọi fold; tập dự kiến có 72 mẫu. Đang tải/kiểm hash và tạo V/S trên Mac, không thêm T4. Nhãn đã đủ về mặt metadata; giá trị chuẩn hóa và ảnh hưởng trộn T4/MPS còn phải báo cáo.

**Việc tiếp theo:** hoàn tất lượt B1 cố định; chọn tham số chỉ trên official-val; commit cấu hình đóng băng trước một lần chấm test. P1-full329 chỉ là phân tích thăm dò trên official-test. Chưa có kết quả người nghe B1; người dùng tự tuyển người nghe.

'''+q[end:]
    q=q.replace('[bản sửa đang chờ]', '[bản sửa đã được duyệt]');quick.write_text(q)
    for p in [handoff,quick]: (dest/p.name).write_bytes(p.read_bytes())
    result=dict(utc=now(),status='CHECKPOINT',fixed_completed_at_least=count,expected_fixed=1400,
        val_original_samples=64,val_planned_samples=72,val_sources=64,real_selection_trials=0,
        missing_metadata_normalizer_cells=0,amendment_authorized=True,new_gpu_hours=0,
        d1_unchanged=True,original_coverage_plan_attempt_status='No terminal receipt; process absent at resume; retained without rerun')
    for p in ['TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf']:
        assert (DOCS/p).read_bytes()==subprocess.check_output(['git','show','7e97845e:'+str(DOCS/p)])
    put(dest/'result.json',result)
    record(ctx,'v16_validation_coverage_checkpoint',[dest/'result.json',dest/'HANDOFF_v16.md',dest/'TA_QUICK_STATUS_20261109.md'],status='CHECKPOINT')
    selected=[str(p) for p in [handoff,quick,DOCS/'WS5_VALIDATION_COVERAGE_EXTENSION.md',DOCS/'LAG_STRATA_REPORT_SPEC.md',REGISTRY]]
    selected += ['scripts/v16/'+n+'.py' for n in ['audit_val_normalizer_coverage','prepare_val_coverage_extension',
        'download_val_extension','download_val_extension_parquet','generate_val_extension_mps','checkpoint_val_extension']]
    for root in [dest,OUT/'val-normalizer-coverage',OUT/'val-coverage-extension-plan-v2',
                 OUT/'val-coverage-extension-plan-v3',OUT/'val-coverage-extension-plan-v4',OUT/'val-extension-download']:
        selected += [str(p) for p in root.rglob('*') if p.is_file()]
    selected += [str(p) for p in OUT.glob('val-coverage-extension-plan*-launch.json')]
    selected += [str(OUT/'val-normalizer-coverage-launch.json')]
    for name in selected:
        p=Path(name);data=p.read_bytes()
        assert not p.is_symlink() and p.stat().st_size<5*2**20
        assert ('/'+'Users'+'/').encode() not in data
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',data)
    assert not subprocess.check_output(['git','diff','--cached','--name-only']).strip()
    subprocess.run(['git','add','--',*selected],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    subprocess.run(['git','commit','-m','research(v16): repair validation coverage with eight preselected variants'],check=True)
    put(dest/'push-intent.json',dict(utc=now(),branch='research-v5-panel',sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
    push=subprocess.run(['git','push','origin','HEAD:research-v5-panel'],capture_output=True,text=True)
    put(dest/'push-result.json',dict(utc=now(),exit_code=push.returncode,output=redact(push.stdout+push.stderr)))
    assert push.returncode==0
    print(json.dumps(result))


if __name__=='__main__':main()
