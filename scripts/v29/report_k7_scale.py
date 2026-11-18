"""Format independently verified remote K7 results; no scientific computation."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cell(row):
    if row.get('mean') is None or row.get('ci95') is None:
        return 'NA'
    return f"{row['mean']:+.9f} [{row['ci95'][0]:+.9f}; {row['ci95'][1]:+.9f}]"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--latent', action='store_true')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    item, label, prefix = ('k7b', 'K7b', 'v26-k7-latent') if args.latent else ('k7', 'K7a', 'v26-k7')
    proof_path = Path('outputs/v29/provenance') / (item + '_scale_verdict_verified.json')
    proof = read(proof_path)
    assert proof['status'] == 'VERIFIED_K7_OWNER_SCALE_AGGREGATE'
    job = proof['ref'].split('/')[1].removeprefix('sc203-')
    assert job in [prefix + '-owner-aggregate-r1', prefix + '-owner-aggregate-r2']
    folder = Path('outputs/v25/jobs') / job
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    result_path = folder / 'collected' / manifest['result_path']
    assert sha(result_path) == proof['result_sha256']
    result = read(result_path)
    assert result['item'] == item and result['n_sources'] == 56
    assert result['source_ids'] == proof['source_ids'] and len(set(proof['source_ids'])) == 56
    assert result['selection_source_ids'] == proof['selection_source_ids']
    assert not set(proof['source_ids']).intersection(proof['selection_source_ids'])
    assert result['raw_decides'] and not result['natural_contiguous_90s']
    assert result['scoring_profile'] == 'decision' and not result['embedding_transport']
    assert result['owner'] == manifest['account'] == 'tietietie'
    for key in ['verdict', 'decision', 'aligned_sensitivity', 'primary_scalars', 'fad', 'runtime']:
        assert result[key] == proof[key]
    chosen, baseline = result['chosen'], result['baseline']
    assert (chosen, baseline) == (('L_grid', 'W_grid') if args.latent else ('N10', 'L10'))
    lines = [f"# {label} scale — {proof['verdict']} trên proxy đã khóa", '',
        f"Đã kiểm {datetime.now(timezone.utc).isoformat()}: **{proof['verdict']}** cho {chosen}−{baseline} trên confirmation 56 TRAIN, loại selection 8. Verdict lấy nguyên từ aggregate Kaggle đã kiểm độc lập, không tính lại trên Mac. Raw blend_mean quyết định; aligned chỉ sensitivity. Phạm vi là proxy ghép ba degraded variants của cùng excerpt, không phải nhạc 90 s liên tục tự nhiên.", '',
        'Primary giảm chín cửa sổ blend thành mean trong từng nguồn bằng contract đã khóa rồi source-bootstrap ghép cặp 10.000 draws, seed 20261117. Cửa sổ không là các nguồn độc lập. Support 3.966.960 samples; hai splice nhân tạo được loại khỏi target theo geometry trước outcome nhưng vẫn ở whole. Confirmation 56 gồm confirmation 8 pilot và 48 nguồn scale; all 64 chỉ mô tả.', '',
        f"[Prereg](../v26/prereg/K7.md), [scale analysis](../v26/prereg/K7_SCALE_ANALYSIS.md), [pilot]({label.upper()}_PILOT_VERDICT.md), [decision profile](K7_DECISION_PROFILE.md).", '',
        'Các target 3 s đạt điều kiện thực thi trong contract nhưng chưa có validation cảm nhận riêng cho độ dài này. Whole và target dùng các miền độ dài khác nhau; giữ giới hạn của [Learning L10](LEARNING_v29.md), không diễn giải CI như bằng chứng validity hoặc thay gate.', '',
        '| Vùng | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |',
        '|---|---|---|---:|---|---:|']
    for region, metrics in [('blend_mean', ['pq', 'visqol']), ('whole', ['pq', 'visqol', 'mel_ssim', 'kl'])]:
        for metric in metrics:
            raw = proof['primary_scalars']['raw'][region][metric]
            aligned = proof['primary_scalars']['aligned'][region][metric]
            lines.append(f"| {region} | {metric} | {cell(raw)} | {raw['n']} | {cell(aligned)} | {aligned['n']} |")
    lines += ['', '| Whole FAD | Delta [CI95] | n |', '|---|---|---:|']
    for alignment, row in proof['fad'].items():
        lines.append(f"| {alignment} | {cell(row)} | {row['n']} |")
    decision = proof['decision']
    lines += ['', f"Gate raw từ result: `{decision['reason']}`; primary endpoints đạt superiority: "
        + (', '.join(decision.get('winning_endpoints', [])) or ('chưa đủ evidence' if decision.get('missing') else 'không có')) + '.',
        'Whole NI từ result: ' + ('; '.join(f"{k}={'PASS' if v else 'không PASS'}" for k, v in decision.get('noninferiority', {}).items()) or 'chưa đủ evidence để quyết định') + '.',
        f"Aligned sensitivity: **{proof['aligned_sensitivity']['verdict']}**. Required evidence thiếu raw: `{json.dumps(decision.get('missing', []))}`; aligned: `{json.dumps(proof['aligned_sensitivity'].get('missing', []))}`.", '',
        'WIN chỉ có nghĩa đạt quy tắc đã khóa, không tự chứng minh cải thiện cảm nhận. NULL là không đạt WIN khi evidence đủ, không phải equivalence hoặc effect bằng 0. INCONCLUSIVE giữ nguyên required missingness. NI là non-inferiority theo cận CI và margin, không phải No Improvement. Không đổi endpoint, arm hoặc gate theo bảng.', '',
        '## Chín cửa sổ riêng — mô tả, không thêm phép xác nhận', '',
        '| Cửa sổ | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |',
        '|---|---|---|---:|---|---:|']
    for region in (f'blend_{i:02d}' for i in range(9)):
        for metric in ['pq', 'visqol']:
            raw = proof['primary_scalars']['raw'][region][metric]
            aligned = proof['primary_scalars']['aligned'][region][metric]
            lines.append(f"| {region} | {metric} | {cell(raw)} | {raw['n']} | {cell(aligned)} | {aligned['n']} |")
    lines += ['', 'Các bảng giữ n riêng và NA hợp lệ; thiếu một target làm primary của nguồn đó NA. Secondary blend-mean ngoài PQ/ViSQOL chưa được định nghĩa không là số 0. Native/context/block2048 và phase NOT_RUN_DECISION_PROFILE không phải kết quả âm. Whole FAD dùng cohort distances và cùng source draws, không mean FAD từng nguồn; estimator này không loại finite-sample bias.', '',
        '## Runtime và phạm vi kết luận', '',
        f"Runtime đầy đủ pipeline/export, {chosen}−{baseline}: {cell(proof['runtime']['contrast']['seconds'])} s/source. Relative delta {cell(proof['runtime']['contrast']['relative_delta'])} là tỷ lệ, không phần trăm.",
        f"Per-arm mean/CI: {chosen} {cell(proof['runtime']['per_arm'][chosen])}, {baseline} {cell(proof['runtime']['per_arm'][baseline])} s/source. Assembly, model load và worker wall báo riêng trong result."]
    lines += ['', ('Latent giữ matched canonical initialization, tính một lần mỗi arm; A²SB đã có stepwise audio consensus nên không nhận ý tưởng đó là mới.' if args.latent else 'N10 vẫn trả overhead encode carry như implementation pilot; không diễn giải đây là bỏ toàn bộ encode để đo speedup. Carry OFF/ON là contrast đã chọn trước scale.'), '',
        *([] if args.latent else ['L10 ghi decoded chunks trong vùng wall_s ở cả pilot/scale; N10 không ghi các chunk đó. Delta runtime bao gồm chênh I/O của đường chạy đã khóa, không tách riêng effect chi phí conditioning. Không trừ I/O hoặc tính CI điều chỉnh. [Source và flags đủ cohort](../../outputs/v29/provenance/k7a_runtime_scope_reading.json).', '']),
        'CI là paired source-bootstrap pointwise; chưa hiệu chuẩn coverage có điều kiện sau pilot continuation hoặc family-wise trên các K/OR endpoints. Không có human listening, validated robotic detector hoặc natural-song generality. Test 60 v29 giữ đóng, F8 trống; không mở V0/V1 hay thay AudioSR cost gate.', '',
        f"Aggregate `{manifest['kernel_ref']}` COMPLETE cùng owner, submission commit `{manifest['submission_commit']}`. Receipt kiểm {proof['output_hashes']} output hashes, {proof['result_file_hashes']} result file pins, đủ 64 score receipts và mười block 1.000 FAD draw IDs. Không transport hoặc tính metric/bootstrap cục bộ. Result SHA256 `{proof['result_sha256']}`. [Receipt](../../{proof_path}), [result](../../{result_path}).", '']
    path = Path('docs/v29') / (label.upper() + '_SCALE_VERDICT.md')
    assert not path.exists(), 'Preserve an existing report; review changes explicitly'
    path.write_text('\n'.join(lines))
    print(json.dumps(dict(report=str(path), verdict=proof['verdict'], result_sha256=proof['result_sha256'])))


if __name__ == '__main__':
    main()
