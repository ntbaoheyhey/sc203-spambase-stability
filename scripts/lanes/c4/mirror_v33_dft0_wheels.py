"""Create a private C4-owned copy of the already local, hash-pinned code wheels.

This changes neither another lane's IAM policy nor the delivered C2 worker.
The archive contains software packages, not audio, latents, or model weights.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from account_pool_c4 import metadata
from guards import ROOT, c4_guard, check_local
from kaggle_access import authenticate


def main():
    import requests
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--delivery', type=Path, required=True)
    args = parser.parse_args()
    check_local(ROOT); c4_guard(args.account)
    assert args.delivery.is_relative_to(Path('outputs/lanes/c4/inputs/v33'))
    delivery = json.loads(args.delivery.read_text())
    pin = delivery['c2_spec']['runtime']
    source = ROOT.parent/'research-v5-panel/.qa/v25-wheel-mirror-source/offline-wheels.bin'
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert len(raw) == pin['archive_bytes'] and digest == pin['archive_sha256']
    slug = 'sc203-c4-v33-wheels-r1'; ref = args.account+'/'+slug
    receipt = Path('outputs/lanes/c4/provenance')/('dft0_wheels_'+args.account+'.json')
    if receipt.exists():
        prior = json.loads(receipt.read_text())
        assert prior['ref'] == ref and prior['archive_sha256'] == digest
        assert prior['status'] == 'PRIVATE_VERIFIED', 'Reconcile prior intent manually; never repeat a create'
        observed = metadata(authenticate(args.account), 'dataset', ref)
        assert observed == prior['metadata']
        print(json.dumps(dict(ref=ref, status='EXISTING_PRIVATE_VERIFIED')))
        return
    record = dict(utc=datetime.now(timezone.utc).isoformat(), ref=ref, owner=args.account,
        archive_sha256=digest, archive_bytes=len(raw),
        original_dataset_ref=pin['dataset_ref'], delivery_file_sha256=hashlib.sha256(args.delivery.read_bytes()).hexdigest(),
        local_source='existing C1 code-wheel archive, opened read-only',
        source_math_changed=False, audio_or_latent_or_checkpoint=False,
        sharing_changes=False, private_requested=True, status='UPLOAD_INTENT')
    receipt.write_text(json.dumps(record, indent=2)+'\n')
    api = authenticate(args.account)
    upload_request = ApiStartBlobUploadRequest()
    upload_request.type = ApiBlobType.DATASET
    upload_request.name = 'offline-wheels.bin'; upload_request.content_length = len(raw)
    with api.build_kaggle_client() as client:
        upload = client.blobs.blob_api_client.start_blob_upload(upload_request)
    try:
        response = requests.put(upload.create_url, data=raw, timeout=(30, 180))
        assert response.status_code in (200, 201)
    except requests.RequestException as error:
        raise RuntimeError('Code-wheel upload failed: '+type(error).__name__) from None
    file = ApiDatasetNewFile(); file.token = upload.token
    request = ApiCreateDatasetRequest(); request.owner_slug = args.account; request.slug = slug
    request.title = 'SC203 C4 v33 pinned code wheels'; request.is_private = True
    request.license_name = 'other'; request.files = [file]
    request.description = 'Private byte-identical copy of the immutable C2 runtime archive. Code packages only.'
    record['status'] = 'CREATE_INTENT'; receipt.write_text(json.dumps(record, indent=2)+'\n')
    c4_guard(args.account)
    with api.build_kaggle_client() as client:
        created = client.datasets.dataset_api_client.create_dataset(request)
    assert not created.error, 'Dataset creation rejected; keep intent and inspect remote metadata'
    observed = metadata(api, 'dataset', ref)
    assert observed['private'] and observed['version'] == 1
    record.update(status='PRIVATE_VERIFIED', metadata=observed)
    receipt.write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(dict(ref=ref, status=record['status'], archive_sha256=digest, bytes=len(raw))))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(json.dumps(dict(event='C4_WHEEL_MIRROR_FAILED', error_type=type(error).__name__)))
        raise SystemExit(1)
