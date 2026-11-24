"""Format bound Kaggle diagnostic tables without local statistics."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from render_summary_v33 import number, interval


def main(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert proof['status'] == 'VERIFIED_BOUND_DIAGNOSTIC_SUMMARIES' and proof['result_sha256'] == digest
    csv_path = Path('outputs/lanes/c3/summaries') / (job + '.csv')
    csv_path.parent.mkdir(exist_ok=True)
    with csv_path.open('w', newline='') as stream:
        fields = list(result['tables'][0])
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in result['tables']:
            writer.writerow({key: json.dumps(row[key]) if isinstance(row[key], (list, dict)) else row[key] for key in fields})
    lines = ['# Chẩn đoán lag và gain E2 theo nguồn', '',
             'Đã tổng hợp chẩn đoán waveform E2 trên Kaggle theo nguồn và nhóm lỗi; các tín hiệu được giữ raw, '
             'không dịch thời gian, không fit gain, không loại ngoại lai và không thay đổi điểm số.', '',
             f'Kết quả private `{manifest["kernel_ref"]}`, version {manifest["version"]}; JSON `{path}` '
             f'SHA256 `{digest}`; receipt `{proof_path}`; toàn bộ bảng nguồn/nhóm `{csv_path}`.', '',
             f'Có {result["n_rows"]} dòng thuộc {result["n_sources"]} nguồn. '
             'Trung bình variant trong từng nguồn rồi lấy trung bình đều nguồn. CI95 là bootstrap theo nguồn '
             '10.000 lần, seed20261120; n=4 chỉ thăm dò, CI pointwise. Bảng một nguồn chỉ báo điểm, không CI. '
             'Các trường thiếu được giữ trong JSON và CSV; các nhóm lỗi có thể chồng lấn.', '',
             '| Arm | Đại lượng | n nguồn / cặp | Mean [CI95] |',
             '|---|---|---:|---|']
    for row in result['tables']:
        if row['stratum_kind'] == 'all':
            lines.append(f'| {row["arm"]} | {row["metric"]} | {row["n_sources"]} / {row["n_pairs"]} '
                         f'| {number(row["mean"])} {interval(row["ci95"])} |')
    lines += ['', 'Lag dương nghĩa là candidate trễ so với C; độ phân giải tám sample native và cửa sổ tìm '
              '±0,25 giây chỉ phục vụ chẩn đoán. RMS ratio là tỷ lệ tuyến tính raw, không phải gain đã fit. '
              'Peak/clipping dựa trên PCM support [0,1320960), không phải nhãn nghe của con người.', '',
              f'Có {proof["flagged_rows"]} dòng mang cờ chẩn đoán đã định nghĩa trong sidecar gốc. '
              'JSON giữ nguyên diagnostics từng dòng và tối đa năm độ lệch lag/RMS lớn nhất cho mỗi arm; '
              'các cực trị chỉ được mô tả, không là tiêu chí loại bỏ hay chọn phương pháp. '
              'Bản tổng hợp không đọc audio và không gọi model/scorer. Mac chỉ kiểm provenance và định dạng '
              'các số đã tính trên Kaggle. Không dùng DEV_GATE, CONFIRM hay OFFICIAL.', '']
    report = Path('docs/lanes/c3/E2_RAW_DIAGNOSTIC_SUMMARY_v33.md')
    report.write_text('\n'.join(lines))
    print(json.dumps(dict(report=str(report), csv=str(csv_path), local_statistical_execution=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job')
    main(parser.parse_args().job)
