"""Write a semantic handoff from immutable receipts, without Final Z."""
from common import *
import shutil


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = launch('semantic-checkpoint-' + stamp, 'scripts/v15/semantic_checkpoint.py', device='local-report')
    guard = mutex('semantic-handoff')
    dest = OUT/('checkpoint-'+stamp)
    dest.mkdir()
    for name in ['HANDOFF_v15.md', 'BACKLOG_STATUS.md']:
        shutil.copyfile(DOCS/name, dest/('previous-'+name))
    head = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    rows = [json.loads(line) for p in [V8/'budget-ledger-accounts.jsonl', Path('registry/v15-gpu-ledger.jsonl')] for line in p.read_text().splitlines() if line]
    used = {account:sum(row['t4_hours'] for row in rows if row['account']==account) for account in ['aajayagh','lquangnhtt']}
    apollo_root = OUT/'second-model/gpu-attempt-a2'
    reconciled = sorted(apollo_root.glob('reconcile-*/result.json'))[-1]
    apollo = read(reconciled)
    scored = OUT/'second-model/apollo-t4-results/Apollo_T4-complete.json'
    status = apollo['status']
    if scored.exists():
        neural = 'Apollo T4 đủ64 output; CPU scoring đủ64; kiểm bảng statistics-second-t4-complete trước kết luận.'
    elif apollo.get('sources') == 64:
        neural = 'Apollo T4 đủ64 output đã kiểm hash; cần CPU scoring và statistics, không trộn mẫu CPU cũ.'
    elif (apollo_root/'collection-complete.json').exists():
        neural = f"Apollo T4 kết thúc với {apollo.get('sources',0)} nguồn; full64 BLOCKED. Không lượt thứ ba."
    else:
        neural = f"Apollo allocator recovery version2 {status}; đã gửi, không submit lại. Chưa có kết quả64 để báo."
    reserved = 0 if (apollo_root/'collection-complete.json').exists() else 1.875
    addendum = (DOCS/'monday_addendum/QA_CHECK.json').exists()
    handoff = f'''# Bàn giao v15 - tiếp tục, chưa Final Z

Cập nhật UTC: {now()}. HEAD {head}; chỉ nhánh research-v5-panel. Deadline 2026-11-09T00:00Z, tức07:00 Việt Nam. STOP không tồn tại khi lập bản này.

## Verified

- PREREG_v15 tại3267680 trước metric/inference mới. Resume audit kiểm ba khóa gốc,19file gói thứ Hai và375pin, không sai hash. Không sửa gói v14.
- R2 vẫn unavailable. S1 owner listing không có dataset mới, lỗi TypeError tái hiện offline, thiếu traceback gốc; quyền create lần hai trống. S2 createHTTP200 rồi verify403, dừng nhánh. Không retry403 và không dùng tài khoản khác.
- FAD-CLAPv2 core và48F1 hoàn tất; P13v2 PASS bằng Transformers độc lập, ranking giữ nguyên; P13 cũ FAIL. Oracle-band K4/8/16 đủ metric/PQ/CI, chỉ exploratory validation64, không mở P1-full.
- Listening26nguồn (24main+2training),156WAV/sáu điều kiện, deliveryQA PASS. Gói v3 có sửa parser và phản hồi lưu, đủ6config VI/EN đã kiểm browser. Archive nội bộ đã kiểm430file. Preview loopback không thu điểm. FixedBlendalpha0 trùngCopy; DSP gần trùng sau loudness, ghi rõ control. M3/Apollo không nằm trong bộ nghe.
- DSP64 đủ metric/FADv2/Pareto/no-op; không đạt improvement gate. {neural}
- Apollo CPU dừng vì runtime, giữ mẫu đầu2634,08s làm chẩn đoán riêng. GPU lượt đầuOOM trước output; allocator-only lượt hai đã khóa tại ca2f3cd trước gửi. Không đổi mô hình/chunk/dtype hoặc tune.
- WS7 có21nguồn mới toàn văn, đều2024-2026; citation/venue và claim-status đã có. CFP2027 chưa xác minh. Chưa có người nghe thật hoặc N chính thức.

## Ledger và intent

Aajayagh {used['aajayagh']:.12f}; lquangnhtt {used['lquangnhtt']:.12f}; tổng {sum(used.values()):.12f}/60 T4-h, gate58. Dự phòng lượt đang chạy {reserved:.3f} T4-h (ước tính có margin, không ghi như chi phí thực). Ledger v15: registry/v15-gpu-ledger.jsonl; freshquota/gate trong gpu-attempt-a1 vàa2. Intent đã gửi không phát lại. Hai trường s1-create/MPS-cast vẫnfalse.

## Assumed / chưa xác minh

Trạng thái Apollo dựa trên {reconciled}; không suy thành công từ RUNNING hoặc COMPLETE của wrapper. Chưa biết cảm nhận/người tổ chức pilot. R2 và gateP1/freeze/test83 chưa chạy. Reminder successor PID57914 đã có plan, chỉ khởi động endpointfix sau khi owner cũ tự thoát; không coi autosnapshot là handoff ngữ nghĩa.

## Bước tiếp theo chính xác

Nếu collection-complete chưa có: chạy reconcile_apollo_allocator.py bằng môi trường v15-remote, KAGGLE_CONFIG_DIR tường minh theo TOKEN_MAP; chỉ đọc/download, không submit. Chỉ khi đủ64waveform thì chạy score_apollo_t4.py bằng v14-device rồi validation_statistics_t4.py; tất cả metric CPU và không trộn mẫu ApolloCPU. Nếu terminal thiếu64 thì ghi BLOCKED và dùng DSP riêng. Hoàn thiện SECOND_MODEL, cập nhật roadmap/R2 bằng supersedes, tạo addendumQA/PDF riêng và push trước14:00Z. Trạng thái QAaddendum hiện: {addendum}. Kiểm toàn suite trong đúng môi trường, pin/path/secret audit trước commit. Commit/push, cập nhật body PR4, giữ draft/open/unmerged. Handoff ngữ nghĩa tiếp theo trong60phút, tối đa75phút. FinalZ chỉ sau deadline hoặc STOP thật.
'''
    backlog = f'''# Backlog v15 - chưa Final Z

Cập nhật UTC: {now()}. DONE có receipt; BLOCKED không đồng nghĩa acceptance PASS.

| Thứ tự | Mục | Trạng thái | Bằng chứng / bước tiếp theo |
|---|---|---|---|
| 1 | WS0 + PREREG | DONE | run-gate,3267680,resume-checkpoint2-audit; reminder successor đã có |
| 2 | WS1 s1 | DONE_WITH_LIMITATION | s1-reconcile/outcome.json; traceback tái hiện, thiếu bản gốc |
| 3 | WS2 s2 | BLOCKED | new-private-s2/verify-result.json:403; không retry |
| 4 | WS3 | DONE | CLAP_V2.md; P13v2 PASS,core+F1 đủ |
| 5 | WS5.1-5.2 | DONE | listening/delivery-qa.json;26nguồn/156audio |
| 6 | WS2 s1/R2-alt | BLOCKED | hai trường quyền trống; không create/cast |
| 7 | WS4 | IN_PROGRESS | {neural} DSP:statistics-second-dsp/result.json |
| 8 | WS6 | DONE | statistics-band/result.json; K4/8/16,CI,exploratory |
| 9 | WS5.3-5.4 | DONE | listening/operator-package/result.json; analysis synthetic,pilot/power; chờ người phụ trách |
| 10 | WS8 | {'QA_READY_PENDING_PUSH' if addendum else 'TODO'} | addendum riêng; deadline14:00Z08/11 |
| 11 | WS2 analysis/P1/freeze | BLOCKED | thiếuR2; khôngfreeze/test83 |
| 12 | WS7 | DONE | LIT_REVIEW,CITATION_AUDIT,PAPER_ROADMAP; giới hạnCFP2027 ghi rõ |
| 13 | Final Z | WAITING_DEADLINE | sau00:00Z09/11 hoặc STOP thật |
'''
    for name, content in [('HANDOFF_v15.md',handoff),('BACKLOG_STATUS.md',backlog)]:
        (DOCS/name).write_text(content)
        (dest/name).write_text(content)
    due = DOCS/'handoff/REMINDER_DUE'
    if due.exists():
        due.rename(DOCS/'handoff'/('REMINDER_ACK_'+stamp))
    put(dest/'state.json', {'utc':now(), 'head':head, 'by_account':used, 'total':sum(used.values()),
        'apollo_receipt':artifact(reconciled), 'pending_budget_margin':reserved,
        'deadline_utc':'2026-11-09T00:00:00Z', 'final_z':False,
        'verified_handoff_files':[artifact(dest/name) for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md']]})
    record(ctx, 'v15_semantic_checkpoint_'+stamp, list(dest.iterdir()))
    print(str(dest))


if __name__ == '__main__':
    main()
