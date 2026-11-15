"""Resolve locked K0 inputs from production metadata; never fetch waveforms."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v24'))
from kaggle_access import authenticate, output_pages, ALLOWED


def main():
    import requests
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    cohort_path = Path('outputs/v25/cohorts/k0_regeneration20.json')
    cohort = json.loads(cohort_path.read_text())
    destination = Path('outputs/v25/provenance/k0/regeneration_inputs.json')
    records = []
    for ref, pin in sorted(cohort['configs_by_kernel'].items()):
        account, slug = ref.split('/')
        assert account in ALLOWED and slug.startswith('sonicmaster-7000-')
        api = authenticate(account)
        request = ApiGetKernelRequest(); request.user_name = account; request.kernel_slug = slug
        with api.build_kaggle_client() as client:
            remote = client.kernels.kernels_api_client.get_kernel(request)
        source = remote.blob.source
        assert hashlib.sha256(source.encode()).hexdigest() == pin['source_sha256']
        assert remote.metadata.is_private
        nodes = [n for n in ast.parse(source).body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'RUN' for t in n.targets)]
        assert len(nodes) == 1
        run = ast.literal_eval(nodes[0].value)
        ids = {r['item_id'] for r in cohort['items'] if r['kernel_ref'] == ref}
        cases = [r for r in run['cases'] if r['sample_id'] in ids]
        assert len(cases) == len(ids) and all(r['split'] == 'test' for r in cases)
        stage = None
        for page in output_pages(api, ref):
            for entry in page.files:
                if entry.file_name != 'run7000_production/input_provenance.json':
                    continue
                response = requests.get(entry.url, timeout=60)
                response.raise_for_status()
                assert len(response.content) < 5_000_000
                stage = json.loads(response.content)
            if stage is not None:
                break
        assert stage is not None, 'Missing production input provenance'
        assert stage['shard'] == run['shard']
        assert stage['cases_sha256'] == run['case_sha256']
        assert stage['dataset_revision'] == run['config']['dataset']['revision']
        inputs = [a for a in stage['assets'] if a['sample_id'] in ids]
        assert {a['sample_id'] for a in inputs if a['branch'] == 'input'} == ids
        datasets = list(remote.metadata.dataset_data_sources)
        assert all(r.split('/')[0] in ALLOWED for r in datasets)
        record = dict(ref=ref, source_sha256=pin['source_sha256'], private=True,
            shard=run['shard'], dataset_sources=datasets,
            kernel_sources=list(remote.metadata.kernel_data_sources),
            stage_manifest_sha256=run['stage_manifest_sha256'],
            cases_sha256=run['case_sha256'], selected_cases=cases, selected_assets=inputs,
            config=run['config'], expected_output_frames=run['expected_output_frames'])
        records.append(record)
        destination.write_text(json.dumps(dict(status='DISCOVERY_IN_PROGRESS',
            observed_utc=datetime.now(timezone.utc).isoformat(),
            cohort_sha256=hashlib.sha256(cohort_path.read_bytes()).hexdigest(),
            audio_downloaded=False, kernels=records), indent=2) + '\n')
        print(json.dumps(dict(ref=ref, selected=len(cases), datasets=datasets,
                              audio_downloaded=False)), flush=True)
    payload = json.loads(destination.read_text())
    assert sum(len(r['selected_cases']) for r in records) == 20
    payload['status'] = 'COMPLETE_LOCKED_INPUT_DISCOVERY'
    destination.write_text(json.dumps(payload, indent=2) + '\n')


if __name__ == '__main__':
    main()
