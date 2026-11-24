"""Verify exact private W5 output listings; never download waveform bodies."""
from collections import defaultdict
from datetime import datetime,timezone
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate,output_pages


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,choices=[1,2],default=1)
    args=parser.parse_args();suffix='' if args.revision==1 else '_v2'
    binding=Path('outputs/v25/provenance/w5_asset_bindings'+suffix+'.json')
    payload=json.loads(binding.read_text());expected=defaultdict(dict)
    for rows in payload['cohorts'].values():
        for row in rows.values():
            assert row['official_split']=='train'
            for arm,pin in row['arms'].items():
                owner,slug=pin['kernel_ref'].split('/')
                assert owner in ALLOWED and slug.startswith('sc203-')
                old=expected[pin['kernel_ref']].setdefault(pin['path'],pin['sha256'])
                assert old==pin['sha256']
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    output=Path('outputs/v25/provenance/w5_remote_listing'+suffix+'.json')
    record=dict(utc=datetime.now(timezone.utc).isoformat(),
        bindings_sha256=hashlib.sha256(binding.read_bytes()).hexdigest(),rows=[],
        audio_bytes_read=0,model_bytes_read=0,sharing_changes=False,
        status='IN_PROGRESS_METADATA_ONLY',waveform_sha_verified_live=False)
    for ref,files in sorted(expected.items()):
        api=authenticate(ref.split('/')[0])
        item=dict(kernel_ref=ref,expected_files=len(files),private_verified=False)
        try:
            request=ApiGetKernelRequest();request.user_name,request.kernel_slug=ref.split('/')
            with api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(request)
            assert r.metadata.is_private, 'Private output required'
            item['private_verified']=True
            names={e.file_name for page in output_pages(api,ref) for e in page.files}
            missing=sorted(set(files)-names)
            item.update(expected_files_listed=len(files)-len(missing),missing=missing,
                all_expected_listed=not missing)
        except Exception as error:
            item.update(error=type(error).__name__,
                http_status=getattr(getattr(error,'response',None),'status_code',None),
                all_expected_listed=False)
        record['rows'].append(item)
        output.write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:v for k,v in item.items() if k!='missing'}),flush=True)
    record.update(status='PRIVATE_LISTINGS_COMPLETE' if all(r['all_expected_listed'] for r in record['rows'])
        else 'MISSING_OR_INACCESSIBLE_OUTPUTS',finished_utc=datetime.now(timezone.utc).isoformat(),
        refs=len(expected),expected_files=sum(len(v) for v in expected.values()))
    output.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ['status','refs','expected_files']}))


if __name__=='__main__':main()
