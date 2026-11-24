"""Write the Vietnamese reproduction report from recognized, hashed aggregates."""
from pathlib import Path

from sonic_refine.common import read_json, write_json, sha, now

OUT = Path('outputs/v8_20261107T051659Z')


def fmt(value):
    return 'N/A' if value is None else f'{value:.6g}'


def main():
    assert not Path('STOP').exists()
    summary_path = OUT / 'r2-analysis/summary.json'
    summary = read_json(summary_path)
    for path, expected in summary['evidence'].items():
        assert sha(path) == expected
        assert read_json(path)['status'] == 'verified'
    for record in summary['summaries'].values():
        assert sha(record['path']) == record['sha256']
    assert sha(OUT / 'registry.jsonl') == summary['registry_sha256']
    ledger = read_json(OUT / 'budget-ledger.json')
    r2_charge = sum(v['charged_t4_hours'] for k, v in ledger['attempts'].items() if k.startswith('r2-'))
    decisions = summary['decisions']
    assert all(d['recognized'] for d in decisions.values())
    stop_e = sum(d['level'] == 'không khớp' for d in decisions.values()) >= 2
    lines = ['# Báo cáo tái lập SonicMaster — SC203 v8-AUTO', '',
             'Đây là **tái lập một phần**, trên 474 clip thuộc 474 nguồn test official, đủ 19 thuộc tính. '
             'Không phải tái lập full test 7000 clip, full song, piano, RemFX hoặc tất cả baseline của bài.', '',
             '| Bảng snippet | Phán theo C | Ô trong dung sai | Chiều baseline−input khớp bài |',
             '| --- | --- | --- | --- |']
    for table, d in decisions.items():
        lines.append(f"| {table} | **{d['level']}** | {d['cells_within_tolerance']}/{d['cells_total']} | {d['directions_match']}/{d['directions_total']} |")
    lines += ['', f'R2 tiêu thụ {r2_charge:.6f} T4-giờ; toàn phase {ledger["charged_t4_hours"]:.6f}/60. '
              'Gate gửi GPU 58, giữ 2 giờ dự phòng. Quota Kaggle tách khỏi ngân sách khoa học.', '',
              '## Phạm vi và cách phán', '',
              'Dùng đúng cohort và seed khóa ở R1; một biến thể mỗi nguồn. Mỗi bảng được phán riêng. '
              'Dung sai mỗi ô là 20% trị tuyệt đối số bài cộng nửa đơn vị chữ số cuối. '
              'Nếu tất cả ô khớp số thì mức gốc là “khớp”; nếu chỉ mọi dấu chênh baseline−input khớp thì '
              '“khớp định tính”; các trường hợp khác là “không khớp”. Sai khác protocol hạ mức khớp số '
              'xuống khớp định tính. CI percentile 95% từ 10.000 bootstrap nguồn, seed 9203, dùng để mô tả '
              'bất định; không dùng nới dung sai.', '',
              'Euler 10, guidance 1, original prompt, seed 0, đoạn 30 s và prefix chung 1320960 mẫu. '
              'Không chạy thêm sweep hoặc chọn cấu hình bằng test. FAD original HTSAT-tiny/default checkpoint '
              'được báo riêng với FAD v5 HTSAT-base/ba crop; không thay thế lẫn nhau.', '',
              '## Số bài và số tái lập', '',
              'Bảng 1–2 dùng đơn vị bài gốc; clipping và KL đã nhân 1000. Mỗi hàng ghi n nguồn thật '
              'của thuộc tính/nhóm. CI trong ngoặc vuông. Bảng 1–3 của bài không công bố CI tương ứng.', '']
    for table, cells in summary['cells'].items():
        lines += [f'### {table}', '',
                  '| Metric/nhóm | n | Input bài | Input ta [CI95] | SonicMaster bài | SonicMaster ta [CI95] | Cùng chiều |',
                  '| --- | ---: | ---: | --- | ---: | --- | --- |']
        for c in cells:
            def with_ci(role):
                ci = c[role + '_ci95']
                return f'{fmt(c[role])} [{fmt(ci[0])}, {fmt(ci[1])}]'
            lines.append(f"| {c['name']} | {c['n_sources']} | {fmt(c['paper_input'])} | {with_ci('input')} | "
                         f"{fmt(c['paper_baseline'])} | {with_ci('baseline')} | {'có' if c['direction_matches'] else 'không'} |")
        lines += ['']
    lines += ['## Metric bổ sung, toàn cohort', '',
              '| Metric | Copy-input [CI95] | SonicMaster [CI95] | Target |',
              '| --- | --- | --- | --- |']
    for key in ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq', 'kl', 'fad_original', 'fad_v5']:
        data = read_json(summary['summaries']['all-' + key]['path'])
        def entry(role):
            value = data.get(role, {})
            ci = value.get('ci95')
            return fmt(value.get('mean')) if ci is None else f"{fmt(value['mean'])} [{fmt(ci[0])}, {fmt(ci[1])}]"
        lines.append(f'| {key} | {entry("input")} | {entry("baseline")} | {entry("target")} |')
    lines += ['', 'SI-SDR theo recipe v5 capped tại 100 dB; giá trị tự so sánh không phải chất lượng vô hạn. '
              'FAD là metric tập, không gán FAD cho từng clip. Mẫu 474 nguồn có thiên lệch cỡ mẫu và tỷ lệ '
              'thuộc tính khác full test; CI không loại bỏ các sai khác protocol này.', '',
              '## Kiểm chứng độc lập', '',
              'Đủ 1422 dòng registry (474 nguồn × baseline/input/target). Hash waveform và receipt được kiểm '
              'cho mọi nguồn. 24 nguồn (hơn 5%) chọn bằng seed 8205 trước kết quả được replay trên CPU, '
              'gồm metric tham chiếu, thuộc tính, KL, PQ và cả hai embedding CLAP. Dung sai scalar 1e-7 '
              '(kể cả đơn vị báo cáo), learned CPU/GPU 1e-4; không thay đổi sau khi đo. FAD dùng kiểm '
              'độc lập scipy.sqrtm ở float64, dung sai 1e-7.', '',
              '| Shard | Nguồn replay CPU | Hash receipt kiểm chứng |', '| --- | ---: | --- |']
    for index in [1, 2]:
        p = OUT / f'r2-s{index}/verification.json'
        v = read_json(p)
        lines.append(f'| {index} | {v["cpu_sources"]} | `{sha(p)}` |')
    lines += ['', '## Sai khác và giới hạn diễn giải', '',
              '- Cohort là mẫu phân tầng một biến thể/nguồn; độ lớn sai khác so full test chưa được quy kết nhân quả cho sampling.',
              '- Upstream không khóa RNG crop, metric version hoặc Audiobox checkpoint theo byte. Hai recipe CLAP và seed crop của ta đã khóa và công bố.',
              '- Prefix ~29,954 s, waveform float32, FP16 transformer và đầu ra clamp khác các bước ghi FLAC trong code upstream. Chưa đo đủ tác động để coi chúng là lời giải thích cho sai số.',
              '- Bài thật có input mel-SSIM 0,777 cao hơn SonicMaster 0,609; FAD single cũng không ưu tiên SonicMaster. Không được giả định mọi metric của bài cùng cải thiện.',
              '- Không dùng oracle/held-out để chọn mô hình triển khai; chưa có kết quả người nghe hoặc bằng chứng mọi thay đổi metric phản ánh chất lượng.', '',
              '## Cổng F và bước tiếp', '']
    if stop_e:
        lines += ['Ít nhất hai trong ba bảng chính không khớp. Các sai khác protocol hiện là những nguyên nhân '
                  'có thể có, chưa đủ bằng chứng giải thích các bảng thất bại. Theo F, **không thực hiện E**; '
                  'chỉ điều tra trên dữ liệu đã có và hoàn tất audit. Không cấp thêm GPU để thử đến khi khớp bài.']
    else:
        lines += ['Chưa đạt ngưỡng dừng F (ít nhất hai bảng không khớp do nguyên nhân chưa giải thích). '
                  'Chuyển R3 và chấm rubric D trên bằng chứng đã kiểm. Phần E chỉ thực hiện sau khi quyết định '
                  'R3 và dự toán H1 được ghi nhận; không suy điều này thành tái lập toàn bộ bài.']
    lines += ['', '## Bằng chứng', '',
              f'- Summary: `{summary_path}`, SHA256 `{sha(summary_path)}`.',
              f'- Registry: `{OUT / "registry.jsonl"}`, SHA256 `{summary["registry_sha256"]}`.',
              f'- Paper numbers: `{OUT / "paper-numbers.json"}`, SHA256 `{summary["paper_sha256"]}`.',
              '- Protocol và nguồn: `docs/v8/PREREG_v8.md`, `docs/v8/REPRO_MATRIX.md`, `docs/v8/BLOCKERS.md`.', '']
    path = Path('docs/v8/REPRODUCTION_REPORT.md')
    assert not path.exists()
    path.write_text('\n'.join(lines))
    gate = OUT / 'r2-gate-F.json'
    assert not gate.exists()
    write_json(gate, {'utc': now(), 'rule': 'PREREG_v8 F', 'summary_sha256': sha(summary_path),
                      'report_sha256': sha(path), 'unmatched_tables': summary['unmatched_tables'],
                      'explained_by_tested_cause': [], 'stop_E': stop_e,
                      'decision': 'diagnose_existing_data_only' if stop_e else 'proceed_R3_rubric'})
    print({'report': str(path), 'gate_F': read_json(gate)['decision']}, flush=True)


if __name__ == '__main__':
    main()
