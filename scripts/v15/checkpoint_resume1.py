"""Preserve interim handoffs and register a reviewable continuation checkpoint."""
from common import *
import shutil


def main():
    ctx = launch('checkpoint-resume1', 'scripts/v15/checkpoint_resume1.py', device='local-audit')
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    dest = OUT / ('checkpoint-' + stamp)
    dest.mkdir()
    for name in ['HANDOFF_v15.md', 'BACKLOG_STATUS.md']:
        shutil.copyfile(DOCS/name, dest/('previous-'+name))
    complete = len(list((OUT/'listening/inference').glob('*-result.json')))
    apollo = len(list((OUT/'second-model/results').glob('Apollo-*.json')))
    head = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    handoff = f'''# Bàn giao v15 — tiếp tục, chưa Final Z

Cập nhật UTC: {now()}. Nhánh research-v5-panel; HEAD {head}. Deadline 2026-11-09T00:00Z (07:00 Việt Nam). STOP không tồn tại khi lập bản này.

## Verified

- PREREG_v15 commit 3267680 trước các metric/inference mới; ba khóa gốc và gói thứ Hai v14 vẫn nguyên trạng.
- s1: owner listing không có dataset mới, TypeError đã tái hiện offline và mock test; không có traceback gốc. Quyền create lần hai trống. s2: create HTTP200, metadata verify403, dừng nhánh. Không retry Kaggle hoặc submit thêm GPU.
- CLAP CPU v2 core và đủ F1 hoàn tất; P13v2 PASS bằng Transformers độc lập, thứ hạng không đổi. P13 cũ vẫn FAIL.
- Band oracle K4/8/16 đủ metric/PQ và CI. Thăm dò trên cùng validation64; không mở P1-full.
- Listening: {complete}/26 nguồn SonicMaster CPU hoàn tất; PID46816 vẫn chạy slot1. Chọn 24 main +2 training ngoài các ID cũ; identity PASS. Đã có config/package script, backend local, consent/instructions VI/EN, analysis, pilot/power. Bảy kiểm thử integration PASS và synthetic QA PASS; chưa có package audio đầy đủ/browser QA, chưa sẵn bàn giao pilot.
- Apollo: {apollo} receipt nguồn; PID44978 đang chạy CPU slot2, chưa có dự toán full đáng tin. DSP đủ64, chưa tổng hợp chung. Không restart worker hoặc đổi cấu hình sau khi chạy.
- LIT_REVIEW_v15: 21 nguồn mới có toàn văn, 21 thuộc2024–2026. CITATION_AUDIT kiểm đủ bảy bài trong graph đã mở và các bài tìm thêm; không tuyên bố đầy đủ toàn Internet. PAPER_ROADMAP đã có bảng claim và rà venue; CFP2027 chưa xác minh.
- Registry v15 kiểm các pin hiện có không sai hash. Có checker staged v15 mới và một regression test PASS. Các thay đổi legacy ngoài v15 được giữ local, không đưa vào checkpoint này.

## Ledger, intent và quyền

Aajayagh22.236671547642224; lquangnhtt1.456868022821111; tổng23.693539570463336/60 T4-h, gate58. GPU v15 mới0. Hai trường s1-create/MPS-cast vẫn false. Không phát lại intent s1v14 hoặc s2v15. Freshquota chỉ có ý nghĩa trước một submission thực được phép; chưa có submission mới.

## Assumed và việc chưa chạy

Chưa biết thời gian full Apollo; số64 DSP không phải kết quả neural thứ hai. Chưa có người nghe thật hoặc N đã khóa. R2 toàn cohort unavailable; không FROZEN_SELECTION/test83. Reminder PID34437 còn dùng endpoint v14 15:00Z08/11; cần successor version mới trước/đúng mốc, không sửa script đang pin. Không coi auto-snapshot là handoff ngữ nghĩa hay Final Z.

## Bước kế tiếp

Theo dõi hai worker, tối đa hai heavyCPU. Khi SonicMaster đủ26, chạy listening_package.py, kiểm WAV/config/backend/giao diện, ghi delivery-qa.json. Khi Apollo đủ64, chạy validation_statistics.py second rồi báo cáo mô hình; nếu thời gian trở thành blocker thì ghi receipt thật và vẫn tổng hợp DSP riêng. Viết/push addendum QA trước14:00Z. Commit/push checkpoint và cập nhật body PR4, giữ draft/open/unmerged. Handoff kế tiếp không quá75phút. Final Z chỉ sau deadline hoặc STOP thật.
'''
    (DOCS/'HANDOFF_v15.md').write_text(handoff)
    backlog = '''# Backlog v15 — chưa Final Z

DONE có receipt; BLOCKED không đồng nghĩa acceptance PASS. Cập nhật: '''+now()+'''.

| Thứ tự | Mục | Trạng thái | Bằng chứng / bước tiếp theo |
|---|---|---|---|
| 1 | WS0 + PREREG | DONE | run-gate; commit3267680; resume-audit; reminder cần successor đúng deadline |
| 2 | WS1 s1 reconcile | DONE_WITH_LIMITATION | s1-reconcile/outcome.json; traceback là tái hiện, không phải bản gốc |
| 3 | WS2 s2 | BLOCKED | new-private-s2/verify-result.json:403; không retry/submission |
| 4 | WS3 FAD-CLAPv2 | DONE | CLAP_V2.md, core/F1 đủ, independentHF PASS |
| 5 | WS5.1–5.2 | IN_PROGRESS | identity PASS26; SonicMaster CPU active; cần package/loudness QA |
| 6 | WS2 s1/R2-alt | BLOCKED | s1 outcome; r2-alt decision; hai quyền trống |
| 7 | WS4 | IN_PROGRESS | DSP64 xong; Apollo đang chạy; còn statistics/report |
| 8 | WS6 | DONE | BAND_ORACLE_VALIDATION.md; statistics-band/result.json |
| 9 | WS5.3–5.4 | IN_PROGRESS | Backend/schema/VI-EN/consent/power/synthetic QA xong; còn browser/delivery QA |
| 10 | WS8 | TODO | Addendum riêng và QA/push trước21:00VN08/11 |
| 11 | WS2 analysis/P1/freeze | BLOCKED | REPRODUCTION_REPORT.md; thiếuR2, không freeze/test83 |
| 12 | WS7 | DONE | 21 nguồn mới; LIT_REVIEW, CITATION_AUDIT, PAPER_ROADMAP; CFP2027 chưa truy cập được |
| 13 | Final Z | WAITING_DEADLINE | Sau07:00VN09/11 hoặc STOP thật |
'''
    (DOCS/'BACKLOG_STATUS.md').write_text(backlog)
    for name in ['HANDOFF_v15.md','BACKLOG_STATUS.md']:
        shutil.copyfile(DOCS/name, dest/name)
    due = DOCS/'handoff/REMINDER_DUE'
    if due.exists():
        due.rename(DOCS/'handoff'/('REMINDER_ACK_'+stamp))
    old = subprocess.check_output(['git','show','3267680:scripts/v15/run_logged.py'])
    with (dest/'run_logged_at_prereg.py').open('xb') as stream:
        stream.write(old)
    put(dest/'source-provenance.json', {
        'utc':now(), 'old_runner_commit':'326768051ec713cb48997acfae97fad410b1d10a',
        'old_runner':artifact(dest/'run_logged_at_prereg.py'),
        'current_runner':artifact('scripts/v15/run_logged.py'),
        'inherited_change':'Allow pip install arguments naming the Kaggle package; account calls still use remote.py. Change inherited from previous continuation; no metric/threshold changes.',
        'historical_launch_sha_is_not_rewritten':True,
        'live_workers_not_modified':True})
    record(ctx,'v15_checkpoint_resume1',list(dest.iterdir())+[DOCS/'PAPER_ROADMAP.md',DOCS/'CITATION_AUDIT.md'])
    print(str(dest))


if __name__ == '__main__':
    main()
