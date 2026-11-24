"""Describe locked metadata composition without reading audio scores or changing selection."""
from collections import Counter
from pathlib import Path

from sonic_refine.common import now, read_json, read_jsonl, sha, write_json

OUT = Path('outputs/v8_20261107T051659Z')


def main():
    assert not Path('STOP').exists()
    population_path = OUT / 'official-test-catalog.json'
    manifest_path = OUT / 'r2-manifest.jsonl'
    selection = read_json(OUT / 'selection.json')
    assert sha(population_path) == selection['catalog_sha256']
    assert sha(manifest_path) == selection['manifest_sha256']
    population, sample = read_json(population_path), read_jsonl(manifest_path)
    assert len(population) == 7000 and len(sample) == 474
    by_id = {r['id']: r for r in population}
    assert len(by_id) == 7000
    for row in sample:
        assert {k: v for k, v in row.items() if k != 'split'} == by_id[row['id']]
    attributes = sorted({a for r in population for a in r['specifics']})

    def counts(rows):
        return {'attributes': dict(Counter(a for r in rows for a in r['specifics'])),
                'degradation_count': dict(Counter(str(len(r['specifics'])) for r in rows)),
                'group': dict(Counter(r['group'] for r in rows)),
                'hidden_clipping': dict(Counter(str(r['hidden_clipping']) for r in rows))}

    full, cohort = counts(population), counts(sample)
    # Independent membership scan, instead of the Counter update path.
    for attr in attributes:
        assert full['attributes'][attr] == sum(attr in r['specifics'] for r in population)
        assert cohort['attributes'][attr] == sum(attr in r['specifics'] for r in sample)
        assert cohort['attributes'][attr] == selection['attribute_source_counts'][attr]
    comparisons = {}
    for group in full:
        comparisons[group] = []
        for key in sorted(set(full[group]) | set(cohort[group])):
            n_full, n_cohort = full[group].get(key, 0), cohort[group].get(key, 0)
            comparisons[group].append({'name': key, 'full_rows': n_full, 'cohort_rows': n_cohort,
                                       'full_percent': 100 * n_full / len(population),
                                       'cohort_percent': 100 * n_cohort / len(sample),
                                       'difference_percentage_points': 100 * (n_cohort / len(sample) - n_full / len(population))})
    result = {'utc': now(), 'status': 'metadata_verified', 'new_audio_metrics': False,
              'sources': {'population': 1000, 'cohort': 474}, 'rows': {'population': 7000, 'cohort': 474},
              'catalog_sha256': sha(population_path), 'manifest_sha256': sha(manifest_path),
              'selection_sha256': sha(OUT / 'selection.json'), 'comparisons': comparisons,
              'independent_attribute_counts_checked': 2 * len(attributes),
              'interpretation': 'Composition differences are verified protocol deviations, not evidence that they explain a metric mismatch.'}
    receipt = OUT / 'cohort-diagnostic.json'
    report = Path('docs/v8/COHORT_DIAGNOSTIC.md')
    assert not receipt.exists() and not report.exists(), 'Preserve prior diagnostic'
    write_json(receipt, result)
    lines = ['# Thành phần cohort R2 — kiểm metadata trước kết quả', '',
             'Cohort đã khóa gồm 474 clip từ 474 nguồn, so với official test 7000 clip/1000 nguồn. '
             'Mỗi nguồn của ta xuất hiện một lần; official test có bảy biến thể/nguồn. '
             'Không đọc score/audio mới, không đổi cohort hoặc trọng số phán bảng.', '',
             'Tỷ lệ dưới đây tính trên clip. Một clip có thể mang nhiều thuộc tính; các tỷ lệ thuộc tính không cộng thành 100%. '
             'Chênh lệch thành phần là sai khác protocol đã kiểm, **chưa chứng minh** nó gây ra sai khác metric. '
             'Không dùng bảng này làm lý do bỏ qua cổng F nếu R2 không khớp.', '']
    titles = {'attributes': 'Thuộc tính', 'degradation_count': 'Số degradation theo metadata',
              'group': 'Nhóm metadata', 'hidden_clipping': 'Cờ hidden_clipping'}
    for group, rows in comparisons.items():
        lines += ['## ' + titles[group], '', '| Mục | Official n/7000 | Cohort n/474 | Official % | Cohort % | Chênh điểm % |',
                  '| --- | ---: | ---: | ---: | ---: | ---: |']
        for row in rows:
            lines.append(f"| {row['name']} | {row['full_rows']} | {row['cohort_rows']} | {row['full_percent']:.3f} | {row['cohort_percent']:.3f} | {row['difference_percentage_points']:+.3f} |")
        lines += ['']
    lines += ['## Kiểm độc lập và giới hạn', '',
              'Đối chiếu từng row cohort với catalog gốc; 38 ô đếm thuộc tính được tính lại bằng vòng membership riêng, '
              'đồng thời so số đếm cohort với selection.json đã khóa. Không có waveform hay score mới nên replay metric N/A.', '',
              '- Tập con không thay thế full official test; CI bootstrap không loại bỏ sai khác thành phần.',
              '- Số degradation và hidden_clipping là nhãn metadata, không phải thang mức độ tổn hại đã được kiểm bằng người nghe.',
              '- Không suy ra chất lượng từ tần suất thuộc tính hoặc lựa chọn một biến thể/nguồn.',
              '- Không chọn lại mẫu, reweight kết quả chính hoặc nới ngưỡng sau khi đọc bảng này.',
              '- Chỉ phân tích nguyên nhân cụ thể khi có kết quả được kiểm; giả thuyết chưa kiểm phải ghi là giả định.', '',
              f'Receipt: `{receipt}`, SHA256 `{sha(receipt)}`.', '']
    report.write_text('\n'.join(lines))
    print({'status': result['status'], 'independent_counts': result['independent_attribute_counts_checked'],
           'largest_attribute_difference': max(comparisons['attributes'], key=lambda r: abs(r['difference_percentage_points']))})


if __name__ == '__main__':
    main()
