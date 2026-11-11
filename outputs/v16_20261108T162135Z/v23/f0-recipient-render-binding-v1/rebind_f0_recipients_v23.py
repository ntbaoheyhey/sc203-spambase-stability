"""Bind only never-submitted F0 render partitions to verified SC203 recipients."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def unpack(meta):
    path = Path(meta['script'])
    assert pin(path)['sha256'] == meta['script_sha256']
    tree = ast.parse(path.read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    return json.loads(zlib.decompress(base64.b64decode(encoded)))


def main():
    documents = reenter()
    root = BASE.parent
    dest = root / 'v23/f0-recipient-render-binding-v1'
    assert not dest.exists()
    accounts = ['aajayagh', 'mnhcutephoomaique', 'sirvesta128', 'vientaifjs',
                'tietietie', 'cementtttt', 'tnpham1710', 'lquangnhtt']
    originals = {arm: read(pin(root / ('v23/' + arm + '-final-render-binding-v1/receipt.json'))['path'])
                 for arm in ('fgd', 'dft')}
    probes, bootstraps = {}, {}
    for account in accounts:
        if account != 'lquangnhtt':
            matches = [p for p in (root / 'v23/f0-recipient-probes').glob(account + '-*/receipt.json')
                       if read(p).get('status') == 'PRIVATE_DEPENDENCY_METADATA_READ']
            assert matches, 'Recipient dependencies not verified: ' + account
            probes[account] = pin(sorted(matches)[-1])
        matches = []
        for p in BASE.glob('*/collected*/offline-bootstrap/result.json'):
            value = read(p)
            if value.get('status') == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and value.get('target_account') == account:
                matches.append(p)
        assert matches, 'No original pinned bootstrap: ' + account
        bootstraps[account] = pin(sorted(matches)[-1])
    progress('PRE-STEP v23/F0 recipient render bindings: authority=W.6/5b; duplicate check=original '
             'immutable partitions, absent submission/intent and global registry; accounts=verified eight '
             'SC203 profiles, CPU only/GPU=0. Preserve both submitted partition-01 owners and every original '
             'prepared bundle; bind only account and offline-bootstrap account in new never-submitted bundles.')
    dest.mkdir(parents=True)
    jobs, superseded = [], []
    registry = read(BASE / 'kaggle-runs.json')['runs']
    for index in range(2, 20):
        account = accounts[(index - 2) % len(accounts)]
        for arm in ('fgd', 'dft'):
            original, = [j for j in originals[arm]['jobs'] if j['index'] == index]
            folder = Path(original['folder'])
            for name in ('submission.json', 'submission-intent.json', 'submission-result.json'):
                assert not (folder / name).exists(), 'Existing dispatch evidence: ' + str(folder)
            meta = read(pin(folder / 'spec.json')['path'])
            template = read(pin(folder / 'inputs.json')['path'])
            assert not any(r['ref'] == meta['ref'] for r in registry)
            payload = unpack(meta)
            assert payload['spec'] == template
            if account != 'lquangnhtt':
                probe = read(probes[account]['path'])
                assert {x['ref'] for x in probe['datasets']} >= set(meta['datasets'])
                assert {x['ref'] for x in probe['kernels']} >= set(meta['kernels'])
                assert all(x['status'].startswith('PRIVATE_') for x in probe['datasets'] + probe['kernels'])
            certificate = read(bootstraps[account]['path'])
            assert certificate['archive_sha256'] == template['offline_bootstrap']['archive_sha256']
            assert certificate['expected_sha256'] == template['offline_bootstrap']['expected_sha256']
            native = read(template['original_native_certificate']['path'])
            assert certificate['runtime'] == native['runtime']
            if account == meta['account']:
                jobs.append(dict(folder=str(folder), account=account, arm=arm.upper(), index=index,
                                 original=True, bootstrap=bootstraps[account], samples=len(template['rows'])))
                continue
            spec = copy.deepcopy(template)
            spec['account'] = account
            spec['offline_bootstrap']['account'] = account
            unchanged = copy.deepcopy(spec)
            unchanged['account'] = template['account']
            unchanged['offline_bootstrap']['account'] = template['offline_bootstrap']['account']
            assert unchanged == template
            package = dest / 'packages' / (arm + '-' + format(index, '02d'))
            files = {}
            for name, body in payload['files'].items():
                path = package / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
                files[name] = str(path)
            entry = ('import time\nsession_started=time.monotonic()\n'
                     'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
                     'from f0_final_render_worker_v23 import main\nmain(bundle["spec"],session_started)')
            name = arm + '-f0-render-' + format(index, '02d') + '-dist-v23'
            made = pack(name, account, files, entry, spec, timeout=meta['timeout_s'],
                        datasets=meta['datasets'], kernels=meta['kernels'])
            jobs.append(dict(folder=str(made), account=account, arm=arm.upper(), index=index,
                             original=False, original_preparation=pin(folder / 'spec.json'),
                             bootstrap=bootstraps[account], recipient=probes[account],
                             samples=len(spec['rows']), source_hashes_unchanged=True))
            superseded.append(dict(folder=str(folder), replacement=str(made),
                                   disposition='PREPARED_ONLY_SUPERSEDED_NEVER_SUBMIT', remote_attempts=0))
    record = dict(utc=utc(), status='PREPARED_DISTRIBUTED_F0_RENDER_OWNERS', documents=documents,
                  jobs=jobs, superseded_preparations=superseded, accounts=accounts,
                  first_submitted_partitions_retained=True, scientific_changes=0,
                  new_jobs=0, training_steps=0, metrics=0, gpu_hours=0, mac_audio_bytes=0,
                  scheduling='At most four simultaneous new render jobs per recipient in the initial wave; '
                             'later partitions wait for verified free CPU slots. Preserve all original jobs.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v23/RECONCILE_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — distributed F0 continuation\n\n'
                     '| Item | State | Evidence |\n|---|---|---|\n'
                     '| Phase R, manifests, model provenance, v22 research/design/validity/baselines | DONE | Original committed receipts retained. |\n'
                     '| W.1 exact sampler and W.2 private mounted dataset | DONE | Original PASS hashes retained. |\n'
                     '| W.3 literature, paper outline and encoder-X software contracts | DONE for preparation | Pinned-weight profiling and F1 integration still pending. |\n'
                     '| FGD/DFT CPU training | DONE | Original matched 77-step final checkpoints, no retraining. |\n'
                     '| F0 rendering, scoring and sanity | IN PROGRESS | Both original first render owners retained; remaining unique partitions distributed. |\n'
                     '| Private assets and original runtime bootstrap | DONE for selected recipients | Hashed original per-account receipts in distribution record. |\n'
                     '| Pareto frontier | IN PROGRESS | First three source owners collected; subsequent registered owners pending. |\n'
                     '| W.4/W.5/W.6 and state/accounting | IN PROGRESS | Kaggle-only compute; original ledger, disk and eight-profile limits retained. |\n'
                     '| F1/G-F1/ablations/seeds/type robustness/fANOVA | NOT STARTED | Independent F0 gates still pending; existing dev latents retained. |\n'
                     '| V.6 method switch | NOT STARTED | No-switch proposal remains binding. |\n'
                     '| F2 freeze, preregistration, latent preparation and final report | NOT STARTED | F1 gates pending; no fresh-test scoring. |\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`. Original prepared bundles are preserved '
                     'and explicitly superseded only where no submission or intent ever existed.\n')
    progress('RESULT v23/F0 distribution: 36 unique remaining source partitions bound; no job submitted; '
             'evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 distribute unsubmitted final F0 render partitions',
               'Submit only eligible unique distributed render owners, preserving both original first '
               'owners; collect original terminal outputs, bind sealed scoring and continue serial Pareto. '
               'All compute on Kaggle; F1/F2 remain gated.',
               [dest / 'receipt.json', dest / Path(__file__).name, doc,
                *[j['folder'] for j in jobs if not j['original']]])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'), jobs=len(jobs))), flush=True)


if __name__ == '__main__':
    main()
