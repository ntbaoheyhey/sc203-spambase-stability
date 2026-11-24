"""Snapshot completed scoring and both guarded review queues without finalizing."""
import datetime as dt
import json
import shutil
import subprocess

import common as c


def state(relative, fallback=None):
    path = c.OUT / relative
    if path.exists():
        obj = c.read(path)
        return {'status': obj.get('status', 'receipt_present'), 'receipt': c.artifact(path),
                'completed': obj.get('completed', obj.get('sources')), 'reason': obj.get('reason')}
    count = None
    if fallback:
        count = sum(not p.stem.endswith('-intent') for p in (c.OUT / fallback).glob('*.json'))
    return {'status': 'pending_or_running', 'completed': count, 'receipt': None}


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = c.launch('semantic-r2-v5-' + stamp, 'scripts/v15/semantic_checkpoint_r2_v5.py',
                   device='local-report')
    lock = c.mutex('semantic-handoff')
    dest = c.OUT / ('checkpoint-r2-v5-' + stamp)
    dest.mkdir()
    for name in ['HANDOFF_v15.md', 'BACKLOG_STATUS.md']:
        shutil.copyfile(c.DOCS / name, dest / ('previous-' + name))
    states = {
        's1': state('mps-shard-s1/completion.json'),
        's2': state('mps-shard-s2/completion.json'),
        'baseline474': state('r2-alt-cpu-metrics/result.json', 'r2-alt-cpu-metrics/metrics/target'),
        'R2_tables': state('r2-alt-analysis-adapter/r2-analysis/summary.json'),
        'R2_review': state('r2-review-followup-result.json'),
        'P1_metrics329': state('p1-full-cpu-metrics/result.json', 'p1-full-cpu-metrics/K16'),
        'P1_statistics': state('p1-full-statistics/result.json'),
        'P1_review': state('p1-review-followup-result.json'),
        'continuation': state('r2-continuation-result.json'),
    }
    budget = c.read(c.OUT / 'reports-checkpoint2/budget.json')
    for pin in budget['ledger_files']:
        assert c.sha(pin['path']) == pin['sha256'], 'Ledger changed; reconcile before handoff'
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    lines = ['# Bàn giao v15 — tiếp tục, chưa Final Z', '',
             f'Cập nhật UTC: {c.now()}. HEAD `{head}`. Nhánh `research-v5-panel`. '
             'Hạn 2026-11-09 00:00Z; STOP không tồn tại khi tạo snapshot.', '',
             '## Verified', '',
             '| Bước | Trạng thái receipt | Nguồn hoàn tất |', '|---|---|---:|']
    for name, obj in states.items():
        lines.append(f"| {name} | {obj['status']} | {obj['completed'] if obj['completed'] is not None else '—'} |")
    lines += ['', 'pending_or_running chỉ là chưa có receipt hoàn tất; kiểm tiến trình trước mọi launch. '
              'Controller hiện hữu không được khởi chạy lại. Mỗi intent đã gửi đều phải đối soát, không replay.', '',
              'S1 và s2 suy luận MPS; metric CPU, **DEVICE DEVIATION**. Kaggle R2 vẫn unavailable: '
              's1 create thành công nhưng remote hash chưa kiểm do xử lý HTTP302; s2 verify403 và dừng. '
              'Không có submission R2 Kaggle mới. Phạm vi: partial reproduction on the locked 474-source cohort.', '',
              'Quyền s1-create/MPS và ngoại lệ baseline474 được lưu trước hành động tương ứng; '
              'audit thứ tự xác minh bảy launch. Ba khóa khoa học và 19 tệp Monday v14 giữ nguyên. '
              'Baseline Copy/SonicMaster trên test83 được phép chỉ cho tái lập; không chọn/tune. '
              'P1 chỉ 247 train + 82 validation, phương pháp mới trên test83 vẫn khóa đến FROZEN_SELECTION hợp lệ.', '',
              'Biểu đồ baseline474 đã kiểm 4.740 giá trị và xem trực quan; xem '
              '`paper/v15/figures-baseline474/visual-review.json`. Không suy số lần thắng thành ưu thế nghe.', '',
              'P13v2 core + 48 F1 PASS; Apollo/DSP đủ64 validation, không đạt gate cải thiện. '
              'Bộ nghe24main+2training/156WAV đã QA, chưa có người nghe; không tự khóa N. '
              'Oracle64 K4/8/16 đã có CI; WS7 có21 nguồn toàn văn mới. Phụ lục Monday riêng '
              'đã push trước hạn; gói v14 không đổi. Bản thảo mới chỉ hiện hành khi có review.json đạt.', '',
              'GitHub Actions bị chặn trước thực thi do thanh toán/hạn mức; 4.770 lỗi lint kế thừa '
              'vẫn được công bố. 336 tests trước đó và các lượt bổ sung có receipt riêng; không gọi CI xanh. '
              'Khoảng trống handoff lịch sử231phút vẫn giữ trong OPERATIONAL_DEVIATIONS.md.', '',
              '## Ledger', '',
              f"aajayagh {budget['by_account']['aajayagh']:.12f}; lquangnhtt {budget['by_account']['lquangnhtt']:.12f}; "
              f"tổng {budget['total_t4_hours']:.12f}/60 T4-h, gate58. Không còn GPU reservation; Mac không tính T4-h.", '',
              '## Bước tiếp theo chính xác', '',
              '1. Theo dõi `r2-review-followup-result.json`: sau analysis, controller đang chờ sẽ chạy '
              'audit aggregate ở slot2, audit paired CI/verdict, rồi hai report. Không chạy các bước này thủ công trùng.',
              '2. Theo dõi `p1-review-followup-result.json`: controller mới đang chờ statistics hiện hữu, '
              'sau đó kiểm độc lập ở slot1 rồi tạo P1_FULL_REPORT. Tám test mới kiểm receipt thiếu/khác phạm vi '
              'và gate không nhất quán; chung với ba test điều phối R2 đạt11/11.',
              '3. Khi R2 review complete_pending_agent_review: đọc REPRODUCTION_REPORT_v3 và '
              'R2_COMPARISON_DETAILS; chạy prepare_full_cohort_manuscript.py --version 3 nếu chưa có intent/launch. '
              'Tạo PDF riêng, render/xem mọi trang rồi audit_full_cohort_manuscript; cập nhật chỉ mục bằng nguồn đã kiểm.',
              '4. Khi P1 review xong: đọc gate đã kiểm. Chỉ xem xét M3 full nếu đủ điều kiện khóa; '
              'không tạo FROZEN_SELECTION giả từ oracle. Gate FAIL thì giữ test83 phương pháp mới đóng.',
              '5. Commit/push chỉ research-v5-panel, cập nhật body PR4 giữ draft/open/unmerged. '
              'Bàn giao ngữ nghĩa tối đa75phút. Final Z chỉ sau hạn hoặc STOP thật, kiểm backlog từng dòng.', '',
              '## Assumed / chưa xác minh', '',
              'Không suy tương đương8/8 thành bitwise equivalence toàn cohort; không xem metric như ý kiến người nghe. '
              'Chưa khóa N main, chưa xác minh CFP2027. Snapshot không tự nghiệm thu, không xóa FAIL lịch sử.', '']
    handoff = '\n'.join(lines)
    backlog = (dest / 'previous-BACKLOG_STATUS.md').read_text().splitlines()
    for i, line in enumerate(backlog):
        if line.startswith('Cập nhật UTC:'):
            backlog[i] = f'Cập nhật UTC: {c.now()}. DONE cần receipt; chưa Final Z.'
        elif line.startswith('| 6 |'):
            backlog[i] = '| 6 | WS2 s1/R2-alt | SCORED | Hai shard237/237; baseline474 complete; MPS/CPU DEVICE DEVIATION; verdict theo bước11 |'
        elif line.startswith('| 11 |'):
            backlog[i] = ('| 11 | WS2 analysis/P1/freeze | IN_PROGRESS | R2 review: ' + states['R2_review']['status'] +
                          '; P1 review: ' + states['P1_review']['status'] + '; test phương pháp mới vẫn khóa |')
    for name, content in [('HANDOFF_v15.md', handoff), ('BACKLOG_STATUS.md', '\n'.join(backlog) + '\n')]:
        (c.DOCS / name).write_text(content)
        (dest / name).write_text(content)
    c.put(dest / 'state.json', {'utc': c.now(), 'head': head, 'states': states, 'final_z': False,
                              'budget': budget['by_account']})
    due = c.DOCS / 'handoff/REMINDER_DUE'
    if due.exists():
        due.rename(c.DOCS / 'handoff' / ('REMINDER_ACK_' + stamp))
    c.record(ctx, 'v15_semantic_r2_v5_' + stamp, list(dest.iterdir()))
    print(json.dumps({'snapshot': str(dest), 'final_z': False}))
    lock.close()


if __name__ == '__main__':
    main()
