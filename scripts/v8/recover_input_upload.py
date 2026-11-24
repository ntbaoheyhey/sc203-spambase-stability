"""Reconcile an interrupted upload, preserving its intent and exact dataset ref."""
import argparse
import fcntl
import time
from pathlib import Path

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json
from private_inputs_shard import main as verify_dataset

OUT = Path('outputs/v8_20261107T051659Z')


def finish(index):
    verify_dataset(index)
    receipt = OUT / f'input-preparation-s{index}.json'
    if not receipt.exists():
        write_json(receipt, {'utc': now(), 'status': 'packaged_upload_attempt_completed',
                             'note': 'Read remote verified.json before GPU submission; no GPU submitted by this helper.'})


def main(index):
    assert index in (1, 2) and not Path('STOP').exists()
    folder = OUT / f'dataset-s{index}'
    with (folder / '.recovery.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ref = f'aajayagh/sc203-v8-inputs-20261107-s{index}'
        intent = read_json(folder / 'upload-intent.json')
        build = read_json(folder / 'build.json')
        assert intent['dataset'] == ref and intent['public'] is False
        assert intent['build_sha256'] == sha(folder / 'build.json')
        assert read_json(folder / 'payload/dataset-metadata.json')['id'] == ref
        assert sha(folder / 'payload/SC203_v8_inputs.bin') == build['sha256']
        api = authenticate('aajayagh')
        record = {'utc': now(), 'dataset': ref, 'account': 'aajayagh'}
        try:
            record['status'] = api.dataset_status(ref)
        except Exception as error:
            code = getattr(getattr(error, 'response', None), 'status_code', None)
            if code not in (403, 404):
                raise RuntimeError('Cannot establish remote state; do not reupload') from None
            record['status_http'] = code
        if 'status' in record:
            write_json(folder / f'reconcile-{time.time_ns()}.json', record)
            finish(index)
            return

        # A 403 alone is ambiguous. Require authenticated access to a known
        # private asset and a complete owner inventory before one recovery.
        record['private_control_status'] = api.dataset_status(
            'aajayagh/sc203-frozen-assets-20261104')
        assert record['private_control_status'] == 'ready'
        refs = []
        for page in range(1, 11):
            items = api.dataset_list(mine=True, page=page, sort_by='updated') or []
            refs.extend(item.ref for item in items)
            if not items:
                record['inventory_complete'] = True
                break
        assert record.get('inventory_complete'), 'Owner inventory incomplete'
        assert ref not in refs, 'Dataset exists in owner inventory; reconcile only'
        record['owner_dataset_refs'] = sorted(set(refs))
        record['decision'] = 'one_recovery_same_ref_after_confirmed_absence'
        receipt = folder / f'reconcile-{time.time_ns()}.json'
        write_json(receipt, record)
        recovery = folder / 'upload-recovery-1-intent.json'
        assert not recovery.exists(), 'Recovery already attempted; no automatic retry'
        assert not (folder / 'upload.json').exists()
        assert not Path('STOP').exists()
        write_json(recovery, {'utc': now(), 'dataset': ref, 'public': False,
                             'original_intent_sha256': sha(folder / 'upload-intent.json'),
                             'build_sha256': sha(folder / 'build.json'),
                             'reconciliation_sha256': sha(receipt)})
        print({'dataset': ref, 'action': 'recover_same_ref_once'}, flush=True)
        response = api.dataset_create_new(str(folder / 'payload'), public=False,
                                          quiet=True, convert_to_csv=False)
        if response.error:
            raise RuntimeError('Creation rejected; preserve recovery intent and reconcile')
        write_json(folder / 'upload.json', {'utc': now(), 'dataset': ref,
                                            'recovery_intent_sha256': sha(recovery),
                                            'status': str(response.status)})
        finish(index)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--index', type=int, required=True)
    args = parser.parse_args()
    try:
        main(args.index)
    except Exception as error:
        receipt = {'utc': now(), 'error_type': type(error).__name__,
                   'http_status': getattr(getattr(error, 'response', None), 'status_code', None),
                   'action': 'inspect receipts; no automatic resubmission'}
        write_json(OUT / f'dataset-s{args.index}' / f'recovery-stop-{time.time_ns()}.json', receipt)
        print(receipt, flush=True)
        raise SystemExit(1)
