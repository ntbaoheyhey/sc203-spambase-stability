"""Render only verified full-cohort Kaggle summaries; no numerical execution."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cell(row):
    if row['mean'] is None or row['ci95'] is None:
        return f"NA ({row['n']}/{row['expected_n']})"
    low, high = row['ci95']
    return f"{row['mean']:.6f} [{low:.6f}; {high:.6f}] ({row['n']}/{row['expected_n']})"


def main():
    job = 'v29-test-aggregate-r1'
    folder = Path('outputs/v25/jobs') / job
    manifest = json.loads((folder/'manifest.json').read_text())
    proof_path = Path('outputs/v29/provenance')/(job+'_verified.json')
    proof = json.loads(proof_path.read_text())
    result_path = folder/'collected'/manifest['result_path']
    result = json.loads(result_path.read_text())
    target = Path('outputs/v29/provenance/localisation_report_rendered.json')
    assert not target.exists(), 'Do not rewrite a completed report without new authority'
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert manifest['kernel_ref'] == 'nthkhanh/sc203-'+job
    assert proof['result_sha256'] == sha(result_path)
    assert sha(folder/'run.py') == manifest['script_sha256']
    spec = unpack(folder/'run.py')['spec']
    assert len(spec['parts']) == 90 and len(spec['bundles']) == 6
    cohort_path = Path('outputs/v29/cohorts/test60.json')
    cohort = json.loads(cohort_path.read_text())
    assert result['cohort_sha256'] == sha(cohort_path)
    assert result['source_ids'] == cohort['source_ids'] and result['n_sources'] == 60
    assert result['primary_vocal_n'] == 48 and result['seed'] == 20261118
    assert result['bootstrap_draws'] == 10000 and result['residual_mode']
    assert result['native_resum_status'] == 'NOT_APPLICABLE_IDENTITY'
    assert result['test_outside_subset_accessed'] is False
    assert result['status'] == 'COMPLETE_V29_LOCALISATION_AGGREGATE'
    assert result['verdict'] in ['LOCALISED_VAE', 'LOCALISED_TRANSFORMER', 'SEPARATOR_FLOOR_TOO_HIGH']
    assert len(result['selected_models']) == 3
    for key in ['cohort_sha256', 'selection_sha256', 'prereg_sha256', 'source_hashes', 'evaluator_binding']:
        assert result[key] == spec[key]
    local_pins = {pin['path']: pin for pin in manifest['outputs']}
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
    remote_pins = {pin['path']: pin for pin in manifest.get('remote_only_outputs', [])}
    for pin in result['files']:
        path = result_path.parent/pin['path']
        if path.exists():
            assert str(path) in local_pins and sha(path) == pin['sha256']
        else:
            remote = remote_pins[result_path.parent.name+'/'+pin['path']]
            assert remote['sha256'] == pin['sha256']
    tables = []
    for pin in result['table_partitions']:
        assert pin['start'] == len(tables)
        path = result_path.parent/pin['path']
        assert sha(path) == pin['sha256']
        rows = json.loads(path.read_text())
        assert len(rows) == pin['rows']
        tables.extend(rows)
    canonical = (json.dumps(tables, indent=2, allow_nan=False)+'\n').encode()
    table_pin = next(pin for pin in result['files'] if pin['path'] == 'tables.json')
    assert hashlib.sha256(canonical).hexdigest() == table_pin['sha256']
    models = result['selected_models']
    now = datetime.now(timezone.utc).isoformat()
    relative = '../../'+str(result_path)
    lines = ['# Localisation test60 — verdict đủ cohort', '',
        f"**{result['verdict']}**; subreason: `{result['subreason'] or 'không áp dụng'}`. "
        f"Render {now} từ [aggregate Kaggle]({relative}) đã verified; không tính lại metric, CI hoặc verdict tại Mac.", '',
        'Cohort khóa60 nguồn:48 vocal+12 no-vocal, sáu nhóm, X/C/Cv/V/S, common1320960. '
        'Native vocal giữ nguyên; accompaniment=mixture−vocal; resum NOT_APPLICABLE_IDENTITY không là stem accuracy. '
        'F8 trống; không đánh giá official hoặc mở waveform ngoài60.', '',
        f"Ba separators: {', '.join(models)}. Stratified source-bootstrap10000/seed20261118; "
        'vocal8 và no-vocal2 nguồn/nhóm, cùng draws giữa metrics/models. Raw primary, aligned sensitivity; '
        'verdict được chép nguyên từ worker theo ≥2/3, floor và veto đã prereg.', '',
        '## A, B và sàn trên vocal whole', '',
        'A=d(Sep(Cv),Sep(C)); B=d(Sep(S),Sep(Cv)); F là empirical separator envelope. '
        'Mỗi ô: mean [CI95]; số nguồn finite/expected. Không phải PQ distance hoặc true-stem error bound.', '',
        '| Separator | Mode | A | B | F |', '|---|---|---|---|---|']
    for model in models:
        for mode in ['raw', 'aligned']:
            values = result['primary'][model][mode]['contrasts']
            lines.append('| '+' | '.join([model, mode, *[cell(values[k]) for k in ['A', 'B', 'F']]])+' |')
    lines += ['', '## Paired contrasts quyết định', '',
        '| Separator | Mode | Contrast | Mean [CI95] (n) |', '|---|---|---|---|']
    keys = ['A_minus_F', 'B_minus_F', 'A_minus_B', 'B_minus_A',
        'loss_mel_A_minus_B', 'loss_mel_B_minus_A', 'loss_visqol_A_minus_B', 'loss_visqol_B_minus_A']
    for model in models:
        for mode in ['raw', 'aligned']:
            for key in keys:
                lines.append(f"| {model} | {mode} | {key} | {cell(result['primary'][model][mode]['contrasts'][key])} |")
    lines += ['', '## Gate receipt và missingness', '',
        'Không tính lại ngưỡng trong renderer. Primary thiếu nguồn không được thay bằng available-case verdict.']
    for stage, gate in result['gates'].items():
        lines += ['', f"- {stage}: pass_all={gate['pass_all']}; raw_geometry={gate['raw_geometry']}; "
            f"aligned_confirmed={gate['aligned_confirmed']}; metrics_agree={gate['metrics_agree']}; "
            f"opposite_direction_veto={gate['opposite_direction_veto']}."]
    lines += ['', f"[Missing records](../../{result_path.parent}/missing.json), "
        f"[leakage/no-vocal](../../{result_path.parent}/leakage.json), "
        f"[draw IDs/hash](../../{result_path.parent}/draws.json). "
        'Pitch có NA khi thiếu jointly voiced frames; no-vocal không tham gia primary vocal verdict.', '',
        '## Bảng đầy đủ và controls', '',
        'Các phần JSON dưới giữ toàn bộ rows đã tính trên Kaggle: kind/core/supplement, separator, '
        'vocal/accompaniment/mixture, raw/aligned, head/tail/whole, A/B/I/J, metric, vocal class và từng nhóm/ALL. '
        'Mỗi row giữ n/expected_n/missing_ids/finite_draws/status. Chia file chỉ phục vụ metadata collection; '
        'không lọc outcome hoặc tính lại mean/CI. PQ là candidate−reference; losses và KL giữ hướng metric ghim. '
        'No-vocal, group, head/tail và features là descriptive; không chọn subgroup để đổi verdict.']
    for pin in result['table_partitions']:
        lines += ['', f"- [{pin['path']}](../../{result_path.parent}/{pin['path']}): "
            f"rows {pin['start']}–{pin['start']+pin['rows']-1}, SHA `{pin['sha256']}`."]
    lines += ['', '## Calibration, provenance và giới hạn', '',
        f"Cohort SHA `{result['cohort_sha256']}`; residual selection SHA `{result['selection_sha256']}`; "
        f"prereg SHA `{result['prereg_sha256']}`; result SHA `{sha(result_path)}`. "
        f"[Proof](../../{proof_path}) pin submission commit `{manifest['submission_commit']}`.",
        '[Inference index](../../outputs/v29/provenance/test_inference_index.json) giữ model/config/weight/output hashes; '
        '[calibration TRAIN](../../outputs/v29/provenance/train_selection_residual_v29b.json) giữ f_s. '
        'F=max(TRAIN f_s,cross-separator C distances), không chọn theo Cv/S outcomes.', '',
        '[Native FAIL lịch sử](LOCALISATION_NATIVE_MODE_APPENDIX.md) giữ nguyên; '
        '[TRAIN1592523](TRAIN_OUTLIER_1592523.md) không dùng loại nguồn. '
        'Không true stems; nhãn HTDemucs tự động, pseudo-reference và shared separator bias; '
        'CI pointwise không bao phủ systematic model bias hoặc familywise inference. '
        'LOCALISED_TRANSFORMER chỉ restoration-path dominance, không transformer-only causality; '
        'LOCALISED_VAE không chứng minh đường còn lại vô lỗi. Không nghe, không WIN, không tune test60. '
        'Method B thuộc C2 theo v32; C1 không thiết kế hoặc chọn phương pháp từ test60. '
        'C2 nhận verdict sau khi gửi SHA prereg mù đã commit/push.']
    report = Path('docs/v29/LOCALISATION_REPORT.md')
    report.write_text('\n'.join(lines)+'\n')
    outbox = Path('docs/v26/CHAT_OUTBOX.md')
    note = [f"## {now} — localisation test60 đủ cohort", '',
        f"Verdict `{result['verdict']}`, subreason `{result['subreason'] or 'không áp dụng'}`. "
        'Ba quantities raw whole vocal (mean/CI95,48nguồn), không pooling separator:']
    for model in models:
        v = result['primary'][model]['raw']['contrasts']
        note += ['', f"- {model}: Sep(Cv)−Sep(C) A={cell(v['A'])}; Sep(S)−Sep(Cv) B={cell(v['B'])}; floor F={cell(v['F'])}."]
    note += ['', 'Giới hạn: không true stems, nhãn tự động/pseudo-reference có bias; attribution operational. '
        '[Report](../v29/LOCALISATION_REPORT.md). Method B chỉ thiết kế TRAIN; F8/official evaluation vẫn đóng.', '']
    outbox.write_text('\n'.join(note)+'\n'+outbox.read_text())
    receipt = dict(utc=now, source_result=str(result_path), result_sha256=sha(result_path),
        report=str(report), report_sha256=sha(report), outbox_sha256=sha(outbox),
        table_rows_renderable=len(tables), verdict=result['verdict'],
        metric_calls_local=0, bootstrap_calls_local=0, rendering_only=True)
    target.write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
