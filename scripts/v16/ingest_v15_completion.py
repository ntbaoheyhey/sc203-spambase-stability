"""Ingest finished v15 receipts and correct their official-split interpretation."""
from common import *
from collections import Counter


def main():
    ctx = launch('v15-completion-ingestion', __file__, parameters=dict(
        new_inference=False, new_scoring=False, official_scope='official_test_descriptive_only',
        historical_results_retained=True))
    dest = OUT/'v15-completion-ingestion'; dest.mkdir()
    old = Path('outputs/v15_20261107T234821Z')
    reports = [Path('docs/v15/P1_FULL_REPORT.md'), Path('docs/v15/HANDOFF_v15.md'),
               Path('docs/v15/BACKLOG_STATUS.md'), Path('docs/v15/CURRENT_ARTIFACTS.md')]
    split_path = Path('outputs/v11_20261107T134644Z/split-final.json')
    put(dest/'intent.json',dict(utc=now(), parameters=ctx['parameters'],
        historical_reports=[artifact(p) for p in reports], split=artifact(split_path)))
    raw = dest/'historical'; raw.mkdir()
    for p in reports:
        (raw/p.name).write_bytes(p.read_bytes())
    controllers = []
    for name in ['r2-review-followup-result.json','p1-review-followup-result.json']:
        p=old/name; r=read(p)
        assert r['status']=='complete_pending_agent_review'
        for pin in r['stages']:
            assert sha(pin['path'])==pin['sha256'], 'Historical controller stage hash mismatch'
        controllers.append(dict(receipt=artifact(p),finished_utc=r['utc_finished'],
                                stages_verified=len(r['stages'])))
    metrics=read(old/'p1-full-cpu-metrics/result.json')
    assert metrics['expected']==metrics['completed']==329 and metrics['status']=='complete'
    refs=metrics['receipts']
    for pin in refs:
        stop()
        assert sha(pin['path'])==pin['sha256'], 'Historical metric receipt hash mismatch'
    ids={Path(r['path']).stem for r in refs}
    splits={r['id']:r for r in read(split_path)['rows']}
    assert len(ids)==329 and all(splits[sid]['official_split']=='test' for sid in ids)
    internal=Counter(splits[sid]['v11_split'] for sid in ids)
    assert dict(internal)=={'train':247,'val':82}
    stats=read(old/'p1-full-statistics/result.json')
    audit=read(old/'verify-full-aggregates-p1.json')
    assert audit['status']=='PASS' and stats['status']=='complete'
    assert stats['FROZEN_SELECTION_created'] is False and stats['new_method_confirmed'] is False

    # Preserve all numbers and the historical PASS while correcting current interpretation.
    report=reports[0].read_text()
    report=report.replace('# P1-full — headroom và gate trên train + validation',
        '# P1-full — phân tích thăm dò trên official test (329 nguồn)')
    report=report.replace('Phạm vi 329 nguồn: 247 train + 82 validation;',
        'Phạm vi 329 nguồn official test: 247/82 là hai phần chia nội bộ của official test, không phải official train/validation;')
    report=report.replace('Gate này chỉ quyết định đủ headroom để xem xét M3 full, không xác nhận phương pháp cải thiện.',
        'Đây là PASS lịch sử của oracle trên các phần chia nội bộ official test; theo v16, nó chỉ mô tả headroom, không cho phép fit/chọn M3, routing, threshold hay checkpoint trên 329 nguồn này và không xác nhận phương pháp cải thiện.')
    report=report.replace('gate theo train/validation riêng', 'gate theo hai phần chia nội bộ official test riêng')
    report=report.replace('không chọn K hoặc alpha sau khi xem test.',
        'mọi lựa chọn tương lai phải dùng official validation; các oracle ở đây đã sử dụng target official test.')
    report += '\n## Đính chính phạm vi theo v16\n\nĐã kiểm đủ receipt của 329 nguồn và official_split=test. Các cờ lịch sử `test_scored=false` nói về phần83 của v11, không nói về official test. Giữ nguyên kết quả/FAIL/PASS và receipt gốc; bản báo cáo trước đính chính được lưu trong `outputs/v16_20261108T162135Z/v15-completion-ingestion/historical/`. Không tạo freeze hoặc quyền chọn phương pháp từ kết quả này.\n'
    reports[0].write_text(report)
    update='\n## Đính chính và hoàn tất controller theo v16\n\nR2/P1 controllers đã hoàn tất; receipt đã được kiểm hash trong `outputs/v16_20261108T162135Z/v15-completion-ingestion/result.json`. P1 đã đủ329 nguồn; PASS oracle lịch sử chỉ là mô tả/thăm dò trên **official test**, vì train247/val82 của v11 là chia nội bộ test. Không fit/tune/freeze từ P1. Trạng thái vận hành hiện hành nằm trong `docs/v16/HANDOFF_v16.md`; snapshot v15 phía trên được giữ làm lịch sử. Không thay phụ lục Monday v15.\n'
    for p in reports[1:]: p.write_text(p.read_text()+update)
    result=dict(utc=now(),status='PASS_RECEIPTS_DESCRIPTIVE_ONLY',controllers=controllers,
        p1_completed=329,metric_receipts_verified=len(refs),official_split_counts={'test':329},
        internal_v11_split_counts=dict(internal),historical_gate=stats['gate_P1_full'],
        historical_passed_candidates=stats['passed_candidates'],independent_audit_count=audit['count'],
        independent_audit_max_error=audit['max_absolute_error'],selection_authorized=False,
        controllers_killed=False,controllers_duplicated=False,new_inference=False,new_scoring=False,
        historical_receipts_unchanged=True,current_report_snapshots=[],historical_reports=[artifact(raw/p.name) for p in reports])
    current=dest/'current';current.mkdir()
    for p in reports:
        (current/p.name).write_bytes(p.read_bytes())
        result['current_report_snapshots'].append(artifact(current/p.name))
    put(dest/'result.json',result)
    record(ctx,'v16_v15_completion_ingestion',[dest/'intent.json',dest/'result.json',
        *[raw/p.name for p in reports],*[current/p.name for p in reports]],
        status=result['status'],split='official_test_descriptive_only')
    print(json.dumps({k:v for k,v in result.items() if k not in ['historical_reports','current_report_snapshots','controllers']}))


if __name__=='__main__':main()
