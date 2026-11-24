"""Current-stage handoff with immutable snapshots; no automatic finalization."""
import datetime as dt
import json
import shutil
import subprocess

import common as c


def stage(path, folder=None, pattern=None, expected=None):
    path = c.OUT / path
    value = c.read(path) if path.exists() else {}
    count = value.get('completed')
    if count is None and folder and pattern:
        count = len(list((c.OUT / folder).glob(pattern)))
    return {'status': value.get('status', 'pending_or_running'), 'completed': count,
            'expected': expected, 'reason': value.get('reason'),
            'receipt': c.artifact(path) if path.exists() else None}


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = c.launch('semantic-r2-v4-' + stamp, 'scripts/v15/semantic_checkpoint_r2_v4.py', device='local-report')
    guard = c.mutex('semantic-handoff')
    dest = c.OUT / ('checkpoint-r2-v4-' + stamp)
    dest.mkdir()
    for name in ['HANDOFF_v15.md', 'BACKLOG_STATUS.md']:
        shutil.copyfile(c.DOCS / name, dest / ('previous-' + name))
    states = {}
    for shard in [1, 2]:
        folder = f'mps-shard-s{shard}'
        states['s' + str(shard)] = stage(folder + '/completion.json', folder, 'baseline/*/receipt.json', 237)
    states['original_clap'] = stage('original-clap-preflight/result.json')
    states['baseline474'] = stage('r2-alt-cpu-metrics/result.json', 'r2-alt-cpu-metrics', 'metrics/target/*.json', 474)
    # Exclude intent files when counting completed metric sources.
    if states['baseline474']['receipt'] is None:
        states['baseline474']['completed'] = len([p for p in (c.OUT / 'r2-alt-cpu-metrics/metrics/target').glob('*.json') if not p.stem.endswith('-intent')])
    states['P1_metrics'] = stage('p1-full-cpu-metrics/result.json', 'p1-full-cpu-metrics', 'K16/*.json', 329)
    if states['P1_metrics']['receipt'] is None:
        states['P1_metrics']['completed'] = len([p for p in (c.OUT / 'p1-full-cpu-metrics/K16').glob('*.json') if not p.stem.endswith('-intent')])
    states['P1_statistics'] = stage('p1-full-statistics/result.json')
    states['controller'] = stage('r2-continuation-result.json')
    summary = c.OUT / 'r2-alt-analysis-adapter/r2-analysis/summary.json'
    states['R2_tables'] = {'status': 'complete' if summary.exists() else 'pending_or_running',
                          'receipt': c.artifact(summary) if summary.exists() else None}
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    budget = c.read(c.OUT / 'reports-checkpoint2/budget.json')
    lines = ['# Bàn giao v15 — tiếp tục, chưa Final Z', '',
             f'Cập nhật UTC: {c.now()}. HEAD `{head}`, nhánh `research-v5-panel`. '
             'Hạn 2026-11-09 00:00Z (07:00 Việt Nam); STOP không tồn tại khi lập bản này.', '',
             '## Verified', '',
             'Hai quyền s1-create/MPS đã được AGREED; MPS tương đương 8/8 theo dung sai đã khóa. '
             'Quyền baseline474 đã commit trước scoring; không dùng 83 test hoặc 62 consumed để chọn/tune. '
             'P1 chỉ 247 train + 82 validation; phương pháp mới test83 vẫn khóa đến FROZEN_SELECTION hợp lệ.', '',
             '| Bước | Trạng thái receipt | Tiến độ hoàn tất |', '|---|---|---:|']
    for name, item in states.items():
        progress = str(item['completed']) + '/' + str(item['expected']) if item.get('expected') else '—'
        lines.append(f"| {name} | {item['status']} | {progress} |")
    lines += ['', 'Đọc receipt thật trước hành động tiếp theo. pending_or_running không chứng minh tiến trình đang sống; '
              'completion inference không chứng minh metric/analysis đã hoàn tất. Controller và worker hiện hữu '
              'phải được đối soát trước mọi launch mới.', '',
              'Kaggle: s1 create lần 2 thành công nhưng download qua SDK lỗi HTTP302, thiếu remote hash; '
              's2 verify HTTP403 và dừng. Không retry, không có Kaggle R2 submission mới. '
              'Cả hai shard local là DEVICE DEVIATION, suy luận MPS và metric CPU.', '',
              'P13v2 PASS (core + 48 F1); Apollo/DSP đủ 64 validation, chưa đạt gate cải thiện. '
              'Bộ nghe 24 main + 2 training/156 WAV đã QA; chưa có dữ liệu người. Oracle64 hoàn tất; '
              'WS7 có 21 nguồn toàn văn mới. Phụ lục riêng 2 trang/46 mục QA đã push a939864 trước hạn. '
              'Gói thứ Hai v14 giữ nguyên. Bản thảo hiện hành vẫn v2 cho đến khi có bản mới đã kiểm.', '',
              'GitHub CI: trigger đã sửa ở bf27412; run 42458696425 bị chặn trước thực thi do thanh toán/hạn mức. '
              'Lint cục bộ có 4.770 lỗi kế thừa, không gọi CI xanh. Xem CI_STATUS.md. '
              'Khoảng trống handoff lịch sử đã ghi ở OPERATIONAL_DEVIATIONS.md, không xóa FAIL.', '',
              '## Ledger / intents', '',
              f"Aajayagh {budget['by_account']['aajayagh']:.12f}; lquangnhtt {budget['by_account']['lquangnhtt']:.12f}; "
              f"tổng {budget['total_t4_hours']:.12f}/60 T4-h, gate 58. Không còn reservation GPU. "
              'Mọi intent remote đã tiêu thụ; không phát lại. Mac không phát sinh T4-h.', '',
              '## Bước tiếp theo chính xác', '',
              'Theo dõi controller hiện hữu: đủ 2 shard → CLAP gốc preflight → baseline474 → '
              'R2 tables song song P1 metrics329 → P1 statistics. Kiểm độc lập bằng '
              '`verify_full_aggregates.py --stage baseline` / `--stage p1` khi kết quả đã hoàn tất và '
              'heavy-cpu-slot-1 trống. Baseline còn cần `verify_baseline_deltas.py` khi slot2 trống: kiểm toàn bộ CI paired và cả ba verdict. Sau cả hai PASS mới chạy `report_full_results.py --stage baseline` và `report_r2_comparison_details.py`. P1 report chỉ sau verifier P1 PASS. '
              'Không chạy trùng, không replay intent dở, không thay script đã launch hoặc đổi tolerance.', '',
              'Chỉ xem xét M3 full khi gate P1 hợp lệ. Rà báo cáo/bản thảo/phụ lục theo số đã kiểm, '
              'push chỉ research-v5-panel và cập nhật body PR4 giữ draft/open/unmerged. '
              'Handoff tối đa 75 phút; Final Z chỉ sau hạn hoặc STOP thật.', '',
              '## Assumed / chưa xác minh', '',
              'Không suy 8/8 equivalence thành toàn cohort bitwise-equivalent hoặc Kaggle R2. '
              'Chưa có kết quả nghe, chưa khóa N main hoặc xác minh CFP2027. '
              'Handoff không xác nhận acceptance và không sửa các FAIL lịch sử.', '', '## Công việc chuẩn bị báo cáo mới', '', 'Bốn regression tests của kiểm CI/verdict mới và tám kiểm aggregate liên quan đạt12/12. Lượt đầu chỉ lỗi tên đường dẫn test, đã giữ log và chạy đúng tên; chưa chạy verifier mới trên dữ liệu thật khi baseline chưa hoàn tất. Script tạo bản thảo cohort, biểu đồ, renderer và QA đã chuẩn bị; phải đọc receipt trước launch, không giả rằng đã có PDF mới. Bài SonicMaster đã báo mel-SSIM input0.777 cao hơn model0.609 (snippet All); bản thảo mới phải ghi nhận đây không phải quan sát mới. Mọi việc chuẩn bị không đổi metric, threshold hoặc chọn bằng test.', '']
    handoff = '\n'.join(lines)
    backlog = (dest / 'previous-BACKLOG_STATUS.md').read_text().splitlines()
    for i, line in enumerate(backlog):
        if line.startswith('Cập nhật UTC:'):
            backlog[i] = f'Cập nhật UTC: {c.now()}. DONE có receipt; BLOCKED không tự đồng nghĩa acceptance PASS.'
        elif line.startswith('| 6 |'):
            finished = all(states['s' + str(s)]['status'] == 'inference_complete_pending_metrics' for s in [1, 2])
            backlog[i] = '| 6 | WS2 s1/R2-alt | ' + ('INFERENCE_COMPLETE' if finished else 'IN_PROGRESS') + ' | s1 ' + str(states['s1']['completed']) + '/237; s2 ' + str(states['s2']['completed']) + '/237; MPS DEVICE DEVIATION; metric riêng |'
        elif line.startswith('| 11 |'):
            backlog[i] = '| 11 | WS2 analysis/P1/freeze | ' + states['controller']['status'].upper() + ' | receipt từng bước trong HANDOFF; baseline474 được phép, P1 chỉ329; test83 phương pháp mới vẫn khóa |'
    for name, value in [('HANDOFF_v15.md', handoff), ('BACKLOG_STATUS.md', '\n'.join(backlog) + '\n')]:
        (c.DOCS / name).write_text(value)
        (dest / name).write_text(value)
    c.put(dest / 'state.json', {'utc': c.now(), 'head': head, 'stages': states, 'final_z': False,
                              'budget': budget['by_account']})
    due = c.DOCS / 'handoff/REMINDER_DUE'
    if due.exists():
        due.rename(c.DOCS / 'handoff' / ('REMINDER_ACK_' + stamp))
    c.record(ctx, 'v15_semantic_r2_v4_' + stamp, list(dest.iterdir()))
    print(json.dumps({'snapshot': str(dest), 'controller': states['controller']['status']}))
    guard.close()


if __name__ == '__main__':
    main()
