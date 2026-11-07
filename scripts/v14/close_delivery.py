"""Close the local report delivery without upgrading blocked scientific gates."""
from common import *
from collections import Counter
import sys
sys.path.insert(0, 'tools')
from registry_check import check as registry_check

ctx = launch('close-delivery', 'scripts/v14/close_delivery.py')
stop()
qa = read(DOCS / 'monday/QA_CHECK.json')
assert qa['status'] == 'PASS' and qa['fail_count'] == 0
pr = read(OUT / 'pr-monday-final.json')['verification']
assert pr['draft'] and not pr['merged'] and pr['state'] == 'open'
assert read(OUT / 'push-monday-qa-result.json')['returncode'] == 0
reminder_pid = 12441
assert not (DOCS / 'handoff/.reminder.lock').exists(), 'Wait for graceful reminder shutdown'
assert subprocess.run(['ps', '-p', str(reminder_pid)], stdout=subprocess.DEVNULL).returncode != 0
put(OUT / 'reminder-cleanup-final.json', dict(utc=now(), old_pid=reminder_pid,
    pid_alive=False, lock_exists=False, completion_marker=artifact(DOCS / 'handoff/DONE'),
    no_signals_sent=True, final_log_lines=(DOCS / 'handoff/reminder.log').read_text().splitlines()[-4:]))

launches = []
for p in sorted(OUT.glob('*launch.json')):
    r = read(p)
    launches.append(dict(receipt=artifact(p), phase=r.get('phase'), device=r.get('device'),
        parameters=r.get('parameters'), script=r.get('script'), pid=r.get('pid')))
put(OUT / 'command-audit-final.json', dict(utc=now(), launch_receipts=launches,
    additional_observed_actions=[
        'GitHub get_pr_info for PR4 before and after report push',
        'GitHub update_pull_request title/body; receipt pr-monday-final.json',
        'Installed pypdf 7.0.0 in local report QA environment',
        'Local source/PDF/PNG reads, report QA authoring and checks; no inference',
        'Git stage/precommit/commit/push to research-v5-panel only'],
    scope='Available v14 repository receipts plus observed delivery actions, not an exhaustive historical host/tool transcript.',
    complete_historical_command_attestation=False, new_kaggle_calls_in_delivery=0,
    new_gpu_submissions_in_delivery=0))

segment = registry_check(REGISTRY)
assert segment['status'] == 'clean'
put(OUT / 'registry-check-before-close.json', segment)
gate = read(OUT / 'run-gate-20261107T161546Z.json')
end = dt.datetime.now(dt.timezone.utc)
start = dt.datetime.fromisoformat(gate['utc'])
gap = read(OUT / 'qa-handoff-update.json')['gap_minutes']
put(OUT / 'schedule-audit-final.json', dict(utc=end.isoformat(),
    run_started=start.isoformat(), elapsed_wall_hours=(end-start).total_seconds()/3600,
    continuous_work_attested=False, required_endpoint_utc='2026-11-08T15:00:00Z',
    endpoint_reached=end >= dt.datetime(2026,11,8,15,tzinfo=dt.timezone.utc),
    report_push_utc=read(OUT / 'push-monday-qa-result.json')['utc'],
    report_pushed_sha=pr['head_sha'], canonical_handoff_gap_minutes=gap,
    note='Report delivery completed early; this is not evidence of running until the requested endpoint. Preserve a FAIL for that criterion. Intermediate resume/automatic snapshots do not replace the canonical handoff.'))

def evidence(*paths):
    return [artifact(p if Path(p).exists() else OUT / p) for p in paths]

items = []
def item(key, status, reason, *paths):
    items.append(dict(id=key, status=status, reason_vi=reason, evidence=evidence(*paths),
                      na_reason=reason if status == 'NA' else None))

item('Y1', 'FAIL', 'Có inventory receipt và kiểm an toàn index; chưa đủ transcript để xác nhận toàn bộ mọi lệnh network/GPU/Kaggle lịch sử theo yêu cầu nghiêm ngặt. Không tự chấm toàn bộ D.1-D.12 đạt.', 'command-audit-final.json', 'registry-check-before-close.json')
item('Y2', 'PASS', 'Khối quyền đã trích; các receipt tài khoản chỉ thuộc hai profile SC203, tài khoản khác không được sử dụng.', 'run-gate-20261107T161546Z.json', 'token-map.json')
item('Y3', 'PASS', 'Ledger theo account không đổi, không submission GPU mới, tổng dưới gate 58.', 'ledger-plan.json', 'routes-final-cpu.json')
item('Y4', 'PASS', 'Supersede/redaction/checker và chẩn đoán đã có; 299 test PASS. PASS cho đầu việc chẩn đoán, không xóa P13 FAIL hay giới hạn registry v13 local.', 'registry-segment-link.json', 'redaction-manifest.json', 'integrity-tests-v2-result.json', 'clap-diagnosis-v2/result.json', 'near-duplicates/report.json', 'full-tests-fixture-fix.redacted.log')
item('Y5', 'PASS', 'Đủ trạng thái và blocker riêng cho mọi route, như tiêu chí cho phép. R2 khoa học vẫn BLOCKED.', 'docs/v14/REPRODUCTION_REPORT.md', 'new-private-s1/upload-result.json', 'routes-final-cpu.json')
item('Y6', 'NA', 'Không có output R2/R2-alt đầy đủ nên không thể đối chiếu từng bảng paper; không gọi đây là no-match thực nghiệm.', 'docs/v14/REPRODUCTION_REPORT.md')
item('Y7', 'PASS', 'PREREG commit trước output; các khóa còn đúng SHA; không FROZEN_SELECTION giả, không chấm test 83.', 'prereg-commit.json', 'docs/v14/monday/QA_CHECK.json', 'm4/summary.json', 'routes-final-cpu.json')
item('Y8', 'PASS', '32 nguồn mới, 22 nguồn 2024-2026, mười chủ đề có ít nhất hai nguồn; sáu hướng/rubric 21 điểm. Đọc chọn lọc toàn văn, không claim toàn bộ citation graph.', 'literature/reviewed.json', 'docs/v14/LIT_REVIEW_v14.md', 'docs/v14/DIRECTIONS_v14.md')
item('Y9', 'PASS', 'Sáu đầu việc M4 có sản phẩm và giới hạn phạm vi; độc lập phần thống kê, listening chỉ thiết kế.', 'm4/summary.json', 'fad-stability/result.json', 'independent-m4/result.json', 'docs/v14/LISTENING_DESIGN.md')
item('Y10', 'PASS', 'Đủ gói báo cáo, 266/266 kiểm QA PASS và sáu trang đã kiểm trực quan; draft/final đều có trong nhánh đã push trước hạn giao báo cáo.', 'docs/v14/monday/QA_CHECK.json', 'monday-visual-qa.json', 'push-monday-qa-result.json', 'pr-monday-final.json')
item('Y11', 'PASS', 'Roadmap đủ hai story, kế hoạch, reviewer objections, quyết định và skeleton; venue có nguồn, rank/deadline chưa biết được ghi rõ unverified.', 'docs/v14/PAPER_ROADMAP.md', 'paper/v14/main.tex', 'plans-receipt.json')
item('Y12', 'FAIL', 'Bàn giao trước mốc 08/11/2026 22:00 VN; không có bằng chứng chạy liên tục tới hạn. Không coi hoàn tất gói báo cáo là đáp ứng điều kiện thời lượng.', 'schedule-audit-final.json', 'docs/v14/BACKLOG_STATUS.md')
item('Y13', 'FAIL' if gap > 75 else 'PASS', 'Canonical handoff có khoảng trống %.2f phút; có resume/snapshot trung gian. Reminder đã thoát tự nguyện, DONE giữ lại, lock đã được chính process gỡ.' % gap, 'qa-handoff-update.json', 'reminder-cleanup-final.json')
item('Y14', 'PASS', 'Đã push gói báo cáo và cập nhật PR4; draft/open/unmerged. Receipt cuối sau commit nghiệm thu được lưu riêng, không tạo vòng hash tự tham chiếu.', 'push-monday-qa-result.json', 'pr-monday-final.json')
counts = dict(Counter(x['status'] for x in items))
acceptance = dict(utc=now(), scope='Technical report delivery, not successful full scientific reproduction',
    overall='NOT_ALL_ACCEPTED', counts=counts, criteria=items,
    scientific_gates={'P13_CLAP': 'FAIL', 'R2_full': 'BLOCKED', 'P1_full': 'BLOCKED',
                     'FROZEN_SELECTION': 'NOT_CREATED', 'test83': 'NOT_SCORED', 'human_listening': 'NOT_RUN'},
    report_qa=artifact(DOCS / 'monday/QA_CHECK.json'), elapsed_scope='See schedule-audit-final.json')
put(DOCS / 'ACCEPTANCE_v14.json', acceptance)
report = f'''# Báo cáo bàn giao v14
R2 s1 bị chặn (403 ref cũ, create TypeError ref mới); s2 thiếu input private; MPS float64 lỗi, CPU dự toán 26,937 h >14 h, mới 2/8 equivalence.
Trên 64 nguồn validation: copy tốt hơn bốn reference; SonicMaster PQ 7,7808 so copy 7,6885; M3 PQ 7,8332, gain 0,0524 <0,10.
F1: 0/48 cấu hình qua gate. CLAP P13 vẫn FAIL; kiểm số học M4/FAD đạt, không thay đổi kết luận đó.
Hướng chính M4 (18/21), dự phòng M3 (13/21); đây là rubric nghiên cứu, chưa là cải thiện thực nghiệm.
T4-h: aajayagh 22,236671547642224; lquangnhtt 1,456868022821111; tổng 23,693539570463336/60. Không GPU mới.
Gói báo cáo: sáu trang PDF, sáu hình/CSV, tóm tắt và outline chín slide; QA {qa['pass_count']}/{qa['check_count']} PASS; bộ test hiện có 299 PASS.
Nghiệm thu Y1-Y14: {counts.get('PASS',0)} PASS / {counts.get('FAIL',0)} FAIL / {counts.get('NA',0)} NA; chưa đáp ứng toàn bộ, chi tiết trong ACCEPTANCE_v14.json.
[Mở gói báo cáo thứ Hai](monday/README.md) và [backlog](BACKLOG_STATUS.md).
Quyết định cho vòng sau: bạn có chọn M4 làm hướng chính và chỉ mở lại M3 khi vượt gate headroom không?

## Verified - Đã xác minh

Các số được đối chiếu với CSV/JSON và SHA256 trong monday/QA_CHECK.json. Đã xem từng trang PDF cuối: chữ tiếng Việt, bảng, hình, footer và số trang không có lỗi cắt/chồng nhìn thấy. Sáu hình có CSV nguồn, manifest và bằng chứng registry. Dàn ý slide chưa phải PowerPoint. PDF trước chỉnh trình bày và các bản nguồn lịch sử được giữ lại.

M4 gồm frontier, no-op reward, tất cả subgroup, FAD theo cỡ mẫu với CLAP/MFCC, kiểm thống kê độc lập và thiết kế nghe. Các panel v5/F1/M3 dùng cùng 64 nguồn; không tăng cỡ mẫu bằng cộng chúng. Thống kê mới đạt không xác thực perception hay sửa CLAP. 32 nguồn mới có phạm vi đọc chọn lọc, 22 nguồn 2024-2026; roadmap và skeleton chỉ là kế hoạch.

Gói báo cáo đã push ở `{pr['head_sha']}`; PR #4 đã cập nhật và vẫn draft/open/unmerged. Commit nghiệm thu và trạng thái remote cuối được kiểm riêng sau khi ghi tài liệu này. Pre-commit kiểm index, supersede và dữ liệu registry; baseline audio, lock, intent, raw log và registry cũ không bị thay thế.

Ba dòng registry v13 chưa commit có giới hạn đường dẫn và raw log kế thừa được giữ local. Không gọi toàn bộ local tree sạch; chỉ segment v14 và base registry đã commit được kiểm sạch. Không gửi lại upload lỗi hoặc nới khóa để tạo kết quả dương.

## Assumed - Chưa xác minh

Chưa biết nguyên nhân primitive của lệch CLAP CPU-T4. Chưa biết create dataset lỗi có để lại dataset server-side hay không; blob HTTP200 không là remote hash verified. Chưa có R2 đầy đủ, P1-full, freeze hoặc test 83. Không có nghe thử để phân biệt over-processing với lệch metric; chưa chứng minh phương pháp cải thiện chất lượng nghe.

## Nghiệm thu còn thiếu và điều kiện tiếp tục

Y1 không PASS vì inventory repository không đủ để xác nhận tuyệt đối mọi lệnh lịch sử. Y12 không PASS vì chưa chạy tới mốc 22:00 ngày 08/11. Y13 phản ánh khoảng cập nhật canonical handoff thực tế, không sửa timestamp để đạt. Reminder đã dừng qua DONE và tự gỡ lock; các giới hạn quy trình không được che bằng QA số liệu PASS.

R2 chỉ tiếp tục sau khi input private/hashes và quota theo account hợp lệ, có quyền cho bước mới và không phát lại intent. Listening cần người phụ trách, nguồn mới có quyền sử dụng, variance pilot và prereg trước tuyển. Roadmap là dự toán cho vòng tiếp theo, không phải GPU hay người nghe đã thực hiện. Khi tiếp nhận lại, kiểm STOP, khóa, intent, ledger và remote HEAD trước thao tác.
'''
with (DOCS / 'REPORT_v14.md').open('x') as stream:
    stream.write(report)
record(ctx, 'v14_delivery_close', [DOCS / 'REPORT_v14.md', DOCS / 'ACCEPTANCE_v14.json',
    OUT / 'reminder-cleanup-final.json', OUT / 'command-audit-final.json',
    OUT / 'schedule-audit-final.json', OUT / 'registry-check-before-close.json',
    OUT / 'pr-monday-final.json'], status='complete_with_scientific_blockers')
print(json.dumps(dict(counts=counts, report='docs/v14/REPORT_v14.md', reminder_stopped=True)))
