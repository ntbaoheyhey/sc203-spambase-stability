"""Seal diagnosed native-mono compatibility without mutating original evidence."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

def pin(path):
    return dict(path=str(path), sha256=sha(path))

def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    dest = root/'v22/native-mono-compatibility-v1'
    assert not dest.exists()
    diagnosis = root/'v22/original-audio-shape-local-v1/diagnosis.json'
    observation = read(diagnosis)
    assert len(observation['rows']) == 7
    assert all(r['source_id'] == '108700' and r['C']['channels'] == 1
               and r['X']['channels'] == 2 for r in observation['rows'])
    progress('PRE-STEP v22/native mono compatibility: authority=v22 5c diagnosed recovery, amendment-2 and fix-1; duplicate check=original p04 ERROR with zero complete samples, existing locked v8 mono adapter and native FLAC diagnosis, no recovery submitted; account=none/GPU=0. Preserve all original FLAC/shard bytes; explicit channel duplication only, no resample/trim/gain or scientific metric.')
    dest.mkdir(parents=True)
    env = dict(os.environ, PYTHONPATH='src:tests/v21:tests/v22')
    command = ['.qa/v14-device/bin/python', '-m', 'unittest',
        'test_fgd_audio_channels.NativeAudioTests', 'test_fgd_train_audio', 'test_fgd_clean_cache']
    tested = subprocess.run(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest/'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
    assert tested.returncode == 0 and 'Ran 21 tests' in tested.stdout
    files = ['src/sonic_panel/fgd_audio_channels.py', 'src/sonic_panel/fgd_train_audio.py',
             'src/sonic_panel/fgd_clean_cache.py', 'tests/v22/test_fgd_audio_channels.py']
    package = dest/'package'
    package.mkdir()
    for path in files:
        target = package/path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    shutil.copyfile('.qa/v21/scripts/paired_oracle_worker_channels_v22.py', package/'paired_oracle_worker_v22.py')
    receipt = dict(utc=utc(), status='PASS_NATIVE_MONO_COMPATIBILITY_LOCAL', tests=21,
        diagnosis=pin(diagnosis), locked_adapter=pin('src/sonic_v8/audio_io.py'),
        source_hashes={p:sha(p) for p in files}, paired_template=pin(package/'paired_oracle_worker_v22.py'),
        recovery='p04 pending separately named CPU extraction, no completed original sample duplicated',
        native_receipts='Native PCM hash, channel count and duplicate_mono_without_gain plus canonical decoded identity; stereo schema unchanged',
        original_audio_mutations=0, model_calls=0, metric_calls=0, new_jobs=0, gpu_hours=0)
    (dest/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    shutil.copyfile(__file__, dest/Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+receipt['utc']+' — original p04 native-mono cause verified\n\n'
            '- Item: original clean FLAC for all seven variants of train source 108700 is valid mono; X is stereo. The stereo-only extraction guard failed before any complete sample, model or metric. The original stored shard matches its LFS pin.\n'
            '- Evidence: `'+str(diagnosis)+'`; compatibility receipt `'+str(dest/'receipt.json')+'`.\n'
            '- Attempts: one original extraction; one unavailable ERROR-owner mount diagnostic; zero extraction recoveries submitted. Local 21-test suite passed.\n'
            '- Next alternative: separately named CPU recovery using the established v8 mono duplication rule, preserving original bytes and all native/canonical hashes. Run the same contracts in the pinned remote runtime before reading audio. Never relaunch a COMPLETE partition.\n'
            '- User decision: none for this diagnosed format compatibility fix; no data, gate, model or metric pin changed.\n')
    with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
        stream.write('\n## '+receipt['utc']+' — native mono provenance compatibility\n\n'
            'Valid 44.1-kHz, 30-second mono inputs use the exact pre-existing `src/sonic_v8/audio_io.py` duplication rule, without gain change. Original FLAC and stored-shard bytes are preserved. New mono first-seen receipts bind native PCM, the explicit adapter and canonical stereo PCM; reuse verifies both. Existing stereo receipts remain byte-compatible. Extraction, frozen clean encoding and the next paired training template share this check. Twenty-one local tests passed, including equality to the locked adapter and seven-variant single-source encoding. Remote contract verification precedes the recovery. Evidence: `'+str(dest/'receipt.json')+'`. No F0 training or gate result.\n')
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## '+receipt['utc']+' — continued native-mono recovery\n\n'
            '| Item | State | Evidence / next action |\n|---|---|---|\n'
            '| Phase R / fixed baselines / research | DONE | Original committed results retained; no repeated analysis |\n'
            '| Original p04 extraction diagnosis | DONE | `'+str(diagnosis)+'`; valid mono C, unchanged LFS shard |\n'
            '| Mono compatibility implementation | DONE | `'+str(dest/'receipt.json')+'`; 21 tests; original bytes preserved |\n'
            '| Train audio / EC cache | IN PROGRESS | Collect original owners, submit unique prepared EC owners; separately bind p04 recovery |\n'
            '| Matched F0 GPU profile | DONE | Original `f0-profile-v22` passed; actual cache I/O feasibility remains |\n'
            '| F0 FGD/DFT, F1 and F2 | NOT STARTED | No quality result or new training; prerequisites stay binding |\n')
    progress('RESULT v22/native mono compatibility: 21 tests PASS; old v8 adapter exactly matched, original bytes preserved; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 verify native mono compatibility without changing original audio',
        'Collect original train/blend results; submit unique verified EC owners and separately prepare diagnosed p04 native-mono recovery. Bind complete cache and actual I/O profile before matched F0.',
        [dest, *files, 'docs/v21/BLOCKED.md', 'docs/v21/FGD_DESIGN.md', 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(status=receipt['status'], receipt=str(dest/'receipt.json'))), flush=True)

if __name__ == '__main__':
    main()
