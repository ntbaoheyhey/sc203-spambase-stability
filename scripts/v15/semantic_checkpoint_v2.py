"""Receipt-backed semantic handoff after Apollo completion; never emits Final Z."""
from common import *
import shutil


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = launch('semantic-checkpoint-complete-'+stamp,'scripts/v15/semantic_checkpoint_v2.py',device='local-report')
    guard = mutex('semantic-handoff')
    dest = OUT/('checkpoint-'+stamp)
    dest.mkdir()
    for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md']:
        shutil.copyfile(DOCS/name,dest/('previous-'+name))
    head = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    budget = read(OUT/'reports-checkpoint2/budget.json')
    a = read(read(OUT/'second-model/gpu-attempt-a2/collection-complete.json')['receipt'])
    second = read(OUT/'statistics-second-t4-complete/result.json')
    assert a['sources'] == second['sources'] == 64 and a['manifest_verified']
    assert second['status'] == 'complete' and read(DOCS/'monday_addendum/QA_CHECK.json')['status'] == 'PASS'
    pushes = sorted(OUT.glob('checkpoint3-push-verified*.json'))
    pushed = bool(pushes)
    push_note = ('Đã xác minh push trong '+str(pushes[-1])) if pushed else 'Phụ lục QA PASS; checkpoint đang chờ commit/push.'
    by = budget['by_account']
    handoff = f'''# Bàn giao v15 - tiếp tục, chưa Final Z

Cập nhật UTC: {now()}. HEAD `{head}`; chỉ nhánh `research-v5-panel`. Hạn kết thúc 2026-11-09 00:00Z, tức 07:00 Việt Nam. STOP không tồn tại khi lập bản này.

## Verified

- PREREG_v15 tại `3267680` trước metric/inference mới; ba khóa gốc giữ nguyên. QA phụ lục kiểm lại 19 tệp gói thứ Hai v14, không đổi hash.
- R2 vẫn unavailable: s1 owner listing không có dataset mới, đã tái hiện TypeError offline, thiếu traceback gốc và ô quyền create lần hai còn trống. S2 create HTTP 200 nhưng verify 403, dừng nhánh. Không retry 403; không cast MPS khi thiếu quyền.
- P13v2 PASS qua Transformers độc lập cùng checkpoint; core và 48 F1 hoàn tất, thứ hạng CPU/T4 giữ nguyên. P13 lịch sử FAIL không sửa.
- Apollo lượt GPU thứ hai hoàn tất 64/64 nguồn, hash đầu ra khớp; CPU metrics và statistics hoàn tất, kiểm độc lập 7 nguồn PASS. Copy thắng Apollo trên mel/MR ở 64 nguồn, LSD 63, SI 60; Apollo có PQ cao hơn Copy nhưng chưa đạt ngưỡng thực tiễn. Apollo và DSP đều không đạt gate Pareto. Đây là cùng validation 64 tái sử dụng, chưa có test độc lập.
- Hai lượt Apollo đã đối soát {budget['ws4_t4_hours']:.12f} T4-giờ; không còn reservation. Giữ mẫu CPU chẩn đoán riêng và lượt GPU OOM ban đầu. Không submit lượt thứ ba.
- Bộ nghe v3: 24 nguồn main + 2 training, 156 WAV/sáu điều kiện, archive 430 tệp kiểm hash. Browser/audio/synthetic QA PASS. FixedBlend alpha 0 trùng Copy; DSP gần trùng sau cân loudness; M3/Apollo không nằm trong bộ này. Preview không thu điểm. Hướng dẫn `PILOT_START_HERE.md` và mẫu nhật ký bổ sung riêng; archive cũ giữ nguyên.
- Người dùng muốn pilot sớm nhất có thể. Đã giải thích mục đích và chuẩn bị hướng dẫn; chưa có người phụ trách, lịch hoặc phản hồi thật. Không liên hệ/tuyển người hoặc khóa N main.
- Oracle K 4/8/16 đủ metric/PQ/CI, chỉ thăm dò dùng target; chưa mở P1-full. WS7 có 21 nguồn mới toàn văn, claim-status và citation/venue audit; CFP ISMIR 2027 chưa xác minh.
- Phụ lục thứ Hai riêng đúng 2 trang, 46 mục số liệu kiểm nguồn và kiểm hiển thị PASS. {push_note}

## Ledger và intent

Aajayagh {by['aajayagh']:.12f}; lquangnhtt {by['lquangnhtt']:.12f}; tổng {budget['total_t4_hours']:.12f}/60 T4-giờ, gate 58. `registry/v15-gpu-ledger.jsonl` giữ runtime/quota thực và fresh quota của mỗi lượt. Không còn job GPU cần polling. Intent đã gửi không phát lại; hai trường s1-create/MPS-cast vẫn false.

## Assumed / chưa xác minh

Không suy điểm metric thành sở thích người nghe hoặc khái quát ngoài validation. R2, P1-full, FROZEN_SELECTION và test83 vẫn chưa chạy vì thiếu điều kiện. Pilot cần nhóm xác nhận người phụ trách/thời gian. Reminder successor chỉ tiếp quản sau owner cũ tự thoát; snapshot tự động không thay handoff ngữ nghĩa.

## Bước tiếp theo chính xác

Hoàn tất pin/path/secret audit và checkpoint commit/push nếu chưa có receipt; cập nhật body PR #4, giữ draft/open/unmerged. Kiểm backlog từng dòng, kiểm STOP và chỉ tiếp tục các phần đã được cho phép. Có thể phát triển khung paper từ kết quả đã kiểm; không đổi protocol, chọn lại mô hình hoặc chạy thêm test. Giữ handoff ngữ nghĩa tối đa 75 phút, mục tiêu 60 phút, và checkpoint khoảng 3 giờ. Final Z chỉ sau 2026-11-09 00:00Z hoặc STOP thật; không tạo acceptance cuối sớm.
'''
    backlog = f'''# Backlog v15 - chưa Final Z

Cập nhật UTC: {now()}. DONE có receipt; BLOCKED không tự đồng nghĩa acceptance PASS.

| Thứ tự | Mục | Trạng thái | Bằng chứng / bước tiếp theo |
|---|---|---|---|
| 1 | WS0 + PREREG | DONE | run-gate, 3267680; ba khóa gốc giữ nguyên |
| 2 | WS1 s1 | DONE_WITH_LIMITATION | s1-reconcile/outcome.json; thiếu traceback gốc |
| 3 | WS2 s2 | BLOCKED | new-private-s2/verify-result.json: 403; không retry |
| 4 | WS3 | DONE | CLAP_V2.md; P13v2 PASS, core + 48 F1 |
| 5 | WS5.1-5.2 | DONE | listening/delivery-qa.json; 26 nguồn/156 audio |
| 6 | WS2 s1/R2-alt | BLOCKED | hai ô quyền trống; không create/cast |
| 7 | WS4 | DONE | SECOND_MODEL.md; Apollo + DSP đủ 64, CPU metrics, Pareto/no-op; không đạt improvement gate |
| 8 | WS6 | DONE | statistics-band/result.json; K 4/8/16, CI, exploratory |
| 9 | WS5.3-5.4 | DONE | operator-package/result.json; synthetic QA; pilot quickstart và nhật ký; chưa có dữ liệu người |
| 10 | WS8 | {'DONE' if pushed else 'QA_READY_PENDING_PUSH'} | monday_addendum/QA_CHECK.json; {push_note} |
| 11 | WS2 analysis/P1/freeze | BLOCKED | thiếu R2; không freeze/test83 |
| 12 | WS7 | DONE | LIT_REVIEW, CITATION_AUDIT, PAPER_ROADMAP; CFP 2027 chưa xác minh |
| 13 | Final Z | WAITING_DEADLINE | sau 00:00Z 09/11 hoặc STOP thật |
'''
    for name, content in [('HANDOFF_v15.md',handoff),('BACKLOG_STATUS.md',backlog)]:
        (DOCS/name).write_text(content)
        (dest/name).write_text(content)
    due = DOCS/'handoff/REMINDER_DUE'
    if due.exists():
        due.rename(DOCS/'handoff'/('REMINDER_ACK_'+stamp))
    put(dest/'state.json',{'utc':now(),'head':head,'by_account':by,'total':budget['total_t4_hours'],
        'deadline_utc':'2026-11-09T00:00:00Z','final_z':False,'pending_budget_margin':0,
        'apollo_sources':64,'metrics_complete':True,'addendum_qa':'PASS','addendum_push_verified':pushed,
        'pilot_user_preference':'earliest feasible internal pilot; operator and time unconfirmed',
        'verified_handoff_files':[artifact(dest/name) for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md']]})
    record(ctx,'v15_semantic_checkpoint_complete_'+stamp,list(dest.iterdir()))
    print(str(dest))


if __name__ == '__main__':
    main()
