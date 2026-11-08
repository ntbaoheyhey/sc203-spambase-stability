"""Version stale prose without changing pinned data, receipts or the prior draft."""
from common import *


def main():
    ctx = launch('paper-status-revision-v2', 'scripts/v15/revise_paper_status.py', device='local-report')
    guard = mutex('paper-draft')
    dest = Path('paper/v15/draft-v2')
    dest.mkdir(exist_ok=False)
    prior = read('paper/v15/draft-v1/evidence.json')
    assert sha(prior['manuscript']['path']) == prior['manuscript']['sha256']
    for pin in prior['inputs']:
        assert sha(pin['path']) == pin['sha256']
    pins = {}

    def evidence(path):
        path = Path(path)
        pins[str(path)] = artifact(path)
        return read(path)

    approval = evidence(OUT/'r2-authorization/user-approval.json')
    assert approval['permissions']['mps_float32_positional_embedding']
    baseline = evidence(OUT/'r2-authorization/baseline474-user-approval.json')
    assert baseline['fixed_baseline_R2_474_allowed'] and not baseline['use_test83_for_selection_or_tuning']
    eq = evidence(OUT/'mps-equivalence8/result.json')
    assert eq['equivalence_pass'] and len(eq['sources_completed']) == 8
    s1 = evidence(OUT/'s1-create-attempt2/result.json')
    s1verify = evidence(OUT/'s1-create-attempt2/verification/result.json')
    s2verify = evidence(OUT/'new-private-s2/verify-result.json')
    assert s1['status'] == 'created_pending_remote_hash'
    assert s1verify['status'] == s2verify['status'] == 'blocked'
    budget = evidence(OUT/'reports-checkpoint2/budget.json')
    states = {}
    for shard in [1, 2]:
        folder = OUT/f'mps-shard-s{shard}'
        receipts = sorted(folder.glob('baseline/*/receipt.json'))
        state = 'in_progress' if folder.exists() else 'not_launched'
        complete = folder/'completion.json'
        if complete.exists():
            result = evidence(complete)
            assert result['completed'] == 237
            state = result['status']
        else:
            failures = sorted(folder.glob('result-*.json'))
            if failures:
                state = evidence(failures[-1])['status']
        states[str(shard)] = {'status': state, 'completed_receipts': len(receipts),
                              'expected': 237, 'receipts': [artifact(p) for p in receipts]}
    # This snapshot deliberately does not incorporate uncompleted score jobs.
    assert not (OUT/'r2-alt-cpu-metrics/result.json').exists()
    stamp = now()
    report = f'''# R2 — cập nhật sau cấp quyền, bản 2

Cập nhật UTC: {stamp}. Bản này thay trạng thái hiện hành trong REPRODUCTION_REPORT.md; bản cũ được giữ làm lịch sử. Phạm vi: **partial reproduction on the locked 474-source cohort**.

## Verified

Người dùng đã AGREED cả lần tạo s1 bổ sung và cast positional embedding float32 trên MPS. Quyền được lưu trước thực thi; kiểm tương đương MPS đạt 8/8 mẫu theo dung sai đã khóa. Người dùng còn cho phép chấm riêng Copy/SonicMaster cố định trên toàn 474 trước FROZEN_SELECTION. Ngoại lệ này không cho phép dùng test83 hoặc 62 nguồn consumed để fit, chọn hay tune, và không cho phép chấm phương pháp mới trên test83 trước freeze.

| Route | Thiết bị | Trạng thái đã xác minh |
|---|---|---|
| s1 private create lần 2 | Kaggle | Đã tạo thành công; chưa xác minh hash từ xa vì SDK gặp JSONDecodeError sau HTTP302 khi đọc lại archive; dừng nhánh |
| s2 private dataset | Kaggle | Create thành công; xác minh metadata gặp HTTP403; dừng nhánh |
| s1 R2-alt | Mac MPS, DEVICE DEVIATION | {states['1']['status']}; {states['1']['completed_receipts']}/237 receipt đầu ra |
| s2 R2-alt | Mac MPS, DEVICE DEVIATION | {states['2']['status']}; {states['2']['completed_receipts']}/237 receipt đầu ra |

Không phát lại intent hoặc gửi Kaggle R2 mới. Hai shard MPS chạy tuần tự, nguyên shard. Suy luận chưa chấm target; metric CPU và phân tích chỉ được mở sau đủ đầu ra đã kiểm hash và preflight CLAP. Tại snapshot này chưa có metric toàn cohort hoàn tất; verdict R2 Kaggle và verdict tái lập bảng R2-alt đều **unavailable**. Số receipt đang chạy không phải số nguồn có kết quả phân tích.

P1-full chỉ dùng 247 train + 82 validation. Chưa hoàn tất gate P1, chưa tạo FROZEN_SELECTION, chưa kiểm định phương pháp mới trên test83. Phạm vi phân tích không thay đổi vì quyền baseline.

Ledger đã đối soát: aajayagh {budget['by_account']['aajayagh']:.12f}; lquangnhtt {budget['by_account']['lquangnhtt']:.12f}; tổng {budget['total_t4_hours']:.12f}/60 T4-h, gate 58. Không có chi phí T4 mới do MPS. Không dùng quota lịch sử để cho phép submission mới.

S1 TypeError đã được chẩn đoán bằng code và tái hiện offline; traceback gốc v14 không được lưu, nên không nhận traceback tái hiện là bản gốc. Bộ nghe, Apollo và DSP là các thí nghiệm riêng, không được tính thành R2.

## Assumed / chưa xác minh

8/8 equivalence không chứng minh toàn cohort bitwise-equivalent hoặc thay thế thực thi Kaggle. Dataset tạo thành công chưa chứng minh archive tải lại đúng hash. Chưa biết metric, verdict bảng hoặc gate P1 toàn cohort. Không suy thành công từ việc đã launch.

Snapshot và danh mục hash: paper/v15/draft-v2/status-evidence.json. Mọi số là trạng thái tại giờ ghi ở đầu tài liệu; xem HANDOFF_v15.md để tìm bước hiện hành.
'''
    report_path = DOCS/'REPRODUCTION_REPORT_v2.md'
    with report_path.open('x') as stream:
        stream.write(report)
    roadmap_path = DOCS/'PAPER_ROADMAP_v2.md'
    roadmap = (DOCS/'PAPER_ROADMAP.md').read_text()
    stale = 'R2 unavailable; s1 thiếu quyền create lần hai, s2 metadata403'
    assert stale in roadmap
    roadmap = roadmap.replace('# Lộ trình paper v15', '# Lộ trình paper v15 — bản 2\n\nBản cập nhật trạng thái sau cấp quyền; thay PAPER_ROADMAP.md cho trạng thái hiện hành, giữ bản cũ làm lịch sử. Xem REPRODUCTION_REPORT_v2.md và HANDOFF_v15.md.', 1)
    roadmap = roadmap.replace(stale, 'Kaggle R2 unavailable; s1 đã create nhưng chưa kiểm hash, s2 metadata403; MPS đạt8/8 equivalence và đang chạy tuần tự hai shard')
    roadmap = roadmap.replace('Khi R2 chưa khả dụng, không tạo FROZEN_SELECTION giả và không chấm test83.', 'Không tạo FROZEN_SELECTION giả. Chỉ baseline Copy/SonicMaster cố định được phép chấm trên474 trước freeze; phương pháp mới trên test83 vẫn bị khóa và mọi chọn/tune chỉ dùng train+validation.')
    with roadmap_path.open('x') as stream:
        stream.write(roadmap)
    manuscript = Path(prior['manuscript']['path']).read_text()
    before = 'R2 hiện unavailable: một shard chưa có quyền tạo dữ liệu lần hai sau lỗi, shard còn lại gặp từ chối truy cập khi xác minh. Đây là thiếu bằng chứng thực thi, không phải kết quả chất lượng âm tính. Chưa chạy P1-full, chưa tạo FROZEN_SELECTION và chưa chấm test.'
    after = 'Kaggle R2 vẫn unavailable: s1 đã được phép và đã tạo private dataset nhưng chưa kiểm được hash từ xa; s2 bị từ chối truy cập khi xác minh. R2-alt trên Mac đã được phép, đạt kiểm tương đương 8/8 và đang suy luận tuần tự hai shard, với nhãn DEVICE DEVIATION. Snapshot này chưa có metric toàn cohort hoặc P1-full hoàn tất. Baseline Copy/SonicMaster cố định được phép chấm trên 474 trước freeze; test83 vẫn không được dùng chọn/tune hoặc chấm phương pháp mới trước FROZEN_SELECTION.'
    assert manuscript.count(before) == 1
    manuscript = manuscript.replace(before, after)
    manuscript = manuscript.replace('R2 phải được gỡ đúng quyền; pilot cần người thật;', 'R2-alt cần đủ đầu ra và kiểm tra theo protocol; pilot cần người thật;')
    manuscript = manuscript.replace('**BẢN THẢO NỘI BỘ - CHƯA CÓ KIỂM ĐỊNH ĐỘC LẬP HOẶC KẾT QUẢ NGHE**', '**BẢN THẢO NỘI BỘ V2 - CHƯA CÓ KIỂM ĐỊNH ĐỘC LẬP HOẶC KẾT QUẢ NGHE**')
    manuscript_path = dest/'manuscript_vi.md'
    with manuscript_path.open('x') as stream:
        stream.write(manuscript)
    status_path = dest/'status-evidence.json'
    put(status_path, {'utc': stamp, 'inputs': list(pins.values()), 'shards': states,
        'fixed_baseline474_authorized': True, 'new_method_test83_scored': False,
        'complete_cohort_metrics_available': False, 'reports': [artifact(report_path), artifact(roadmap_path)]})
    put(dest/'evidence.json', {'utc': now(), 'status': 'draft_generated_pending_review',
        'supersedes': artifact('paper/v15/draft-v1/evidence.json'),
        'inputs': [*prior['inputs'], *pins.values(), artifact(status_path), artifact(report_path), artifact(roadmap_path)],
        'numeric_bindings': prior['numeric_bindings'],
        'status_numeric_bindings': [{'source': str(OUT/'mps-equivalence8/result.json'),
            'pointer': ['sources_completed'], 'operation': 'len', 'display': '8', 'expected': 8}],
        'references': prior['references'], 'manuscript': artifact(manuscript_path),
        'new_inference': False, 'new_metric_computation': False, 'new_method_test_scored': False,
        'human_data': False, 'scope': prior['scope']})
    record(ctx, 'v15_paper_status_revision_v2', [manuscript_path, status_path, dest/'evidence.json', report_path, roadmap_path],
           supersedes='v15_paper_draft_v1')
    print(json.dumps({'draft': str(manuscript_path), 'numeric_bindings': len(prior['numeric_bindings']),
                      'states': {k: {a: b for a, b in v.items() if a != 'receipts'} for k, v in states.items()}}))


if __name__ == '__main__':
    main()
