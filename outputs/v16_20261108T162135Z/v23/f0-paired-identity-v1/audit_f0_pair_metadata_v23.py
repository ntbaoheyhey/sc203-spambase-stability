"""Check original F0 identity receipts only; no audio, metrics or statistics."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-paired-identity-v1'
assert not dest.exists(), 'Preserve original pairing audit'
progress('PRE-STEP v23/F0 paired identity receipt check: authority=W.1 pairing rule/W.6/5b; duplicate check=no prior paired-identity receipt, all 38 original renders retained; account=none/GPU=0. Compare small JSON identity fields only; no audio, statistical analysis, metric request or new job.')
pins, arms, training = {}, {}, {}

def pinned(path, expected=None):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    digest = sha(path)
    assert expected is None or expected == digest, path
    pins[str(path)] = digest
    return read(path)

manifest_path = base / 'v21/fgd-data-v2/fgd-dev.json'
manifest = pinned(manifest_path)
expected = {row['id']: row for row in manifest['rows']}
assert manifest['sources'] == 64 and len(expected) == 448
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    rows, owners, checkpoints, runtimes = {}, [], set(), set()
    for index in range(1, 20):
        name = first if index == 1 else arm.lower() + '-f0-score-' + format(index, '02d') + '-v23'
        spec = pinned(base / 'v20b' / name / 'inputs.json')
        assert spec['arm'] == arm and spec['partition_index'] == index
        assert spec['manifest']['sha256'] == sha(manifest_path)
        for owner in spec['render_owners']:
            binding = owner['result']
            result = pinned(binding['path'], binding['sha256'])
            assert result['samples'] == len(result['rows'])
            assert result['manifest_sha256'] == spec['manifest']['sha256']
            checkpoints.add(result['checkpoint_sha256'])
            runtimes.add(result['metric_binding'])
            owners.append(binding)
            for row in result['rows']:
                sample = row['sample_id']
                assert sample in expected and sample not in rows, sample
                assert row['source_id'] == expected[sample]['source_id']
                assert row['official_split'] == 'train' and row['role'] == 'fgd-dev'
                assert row['attributes'] == expected[sample]['specifics']
                rows[sample] = row
    assert set(rows) == set(expected) and len(owners) == 19
    assert len(checkpoints) == len(runtimes) == 1
    for key in ('training_config', 'training_result', 'checkpoint_receipt', 'matched_plans'):
        binding = spec[key]
        training.setdefault(arm, {})[key] = pinned(binding['path'], binding['sha256'])
    arms[arm] = dict(rows=rows, owners=owners, checkpoint_sha256=next(iter(checkpoints)),
                     metric_binding=next(iter(runtimes)))

assert arms['FGD']['metric_binding'] == arms['DFT']['metric_binding']
shared_fields = ('sample_id', 'sigma', 'noise_recipe', 'clean_latent_sha256',
                 'latent_noise_sha256', 'shared_perturbed_latent_sha256',
                 'training_target', 'checkpoint_selected_on_dev')
cross_job_off_differences = []
for sample in sorted(expected):
    fgd, dft = (arms[arm]['rows'][sample] for arm in ('FGD', 'DFT'))
    assert fgd['clean_sha256'] == dft['clean_sha256']
    assert all(fgd['pairing'][key] == dft['pairing'][key] for key in shared_fields), sample
    assert dft['pairing']['model_inputs'] == ['z']
    if fgd['pairing']['w0_reference_sha256'] != dft['pairing']['w0_reference_sha256']:
        cross_job_off_differences.append(dict(sample_id=sample,
            fgd=fgd['pairing']['w0_reference_sha256'], dft=dft['pairing']['w0_reference_sha256'],
            fgd_within_render_bit_exact=fgd['pairing']['w0_bit_exact'],
            dft_within_render_bit_exact=dft['pairing']['w0_bit_exact']))
for arm in ('FGD', 'DFT'):
    result = training[arm]['training_result']
    assert result['steps'] == training[arm]['checkpoint_receipt']['step'] == 77
    assert result['fixed_steps_complete'] and result['training_target'] == 'C'
    assert result['conservative_budget']['device'] == 'cpu' and result['t4_count'] == 0
for key in ('training', 'matched_plans', 'train_manifest', 'sigma_receipt', 'train_cache'):
    assert training['FGD']['training_config'][key] == training['DFT']['training_config'][key], key

dest.mkdir(parents=True)
record = dict(utc=utc(), status='PASS_ORIGINAL_F0_PAIRED_IDENTITIES', documents=documents,
              source_pins=pins, sources=64, samples=448, device='cpu', training_steps_per_arm=77,
              shared_pairing_fields=list(shared_fields), clean_reference_hashes_equal=True,
              shared_metric_binding=arms['FGD']['metric_binding'],
              checkpoints={arm: arms[arm]['checkpoint_sha256'] for arm in arms},
              original_render_owners={arm: arms[arm]['owners'] for arm in arms},
              cross_job_off_reference_differences=cross_job_off_differences,
              cross_job_off_reference_cause='Unknown; no numerical audio analysis performed',
              initial_checker_issue='Initial local helper added cross-job off-hash equality, which is not W.1 or F0.2. Original failure retained; user requires within-render off equality and same training device type/steps. No scientific gate or original pin changed.',
              metric_calls=0, statistical_calls=0, model_calls=0, new_jobs=0, gpu_hours=0,
              scope='Identity receipt comparison only; quality and F0.2 require original full-support Kaggle gates')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/audit_f0_pair_metadata_v23_initial.py', dest / 'initial-checker.py')
(dest / 'initial-checker.redacted.log').write_text(Path('.qa/v21/scripts/audit-f0-pair-metadata-v23.log').read_text().replace(str(Path.home()), '<HOME>'))
with Path('docs/v23/F0_RESULTS.md').open('a') as stream:
    stream.write('\n## Verified paired identities\n\n'
                 'All 448 original dev render receipts agree across FGD/DFT on clean-latent, Gaussian-noise, '
                 'perturbed-latent hashes, clean reference, sigma and noise recipe. '
                 'The metric binding matches, and both final CPU checkpoints are step 77 with the same '
                 'training schedule, train cache and sigma. This checks recorded identities only; it '
                 'does not infer quality or replace the original remote gate/seal audit. Evidence: `'
                 + str(dest / 'receipt.json') + '`.\n\n'
                 'Cross-job base off-path reference hashes differ for ' + str(len(cross_job_off_differences))
                 + ' samples, despite matching input-latent hashes. The cause and numerical magnitude are '
                 'unmeasured; hardware or floating-point drift is only a hypothesis. The locked F0.2 rule '
                 'compares off/base within each original render, not bit equality between independent jobs. '
                 'Preserve these differences as a reproducibility limitation; no rerender or gate change follows.\n')
progress('RESULT v23/F0 paired identity: PASS, 448 paired original render receipts; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 verify original F0 paired latent and checkpoint identities',
           'Preserve original scorer controller; collect each full arm, bind its unique sirvesta128 CPU gate, verify private inputs and submit once. F1/F2 remain gated. Continue original blend predecessor chain.',
           [dest, 'docs/v23/F0_RESULTS.md'])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
