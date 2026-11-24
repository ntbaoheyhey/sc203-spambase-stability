"""Read SC203 run7000 scoring provenance; never fetch waveform or model data."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v24'))
from kaggle_access import ALLOWED, authenticate, output_pages
from inspect_k0_sources import sanitize


def main():
    import requests
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    root = Path('outputs/v25/provenance/k0/scorers'); root.mkdir(exist_ok=True)
    records = []
    for account in sorted(ALLOWED):
        inventory = json.loads((Path('outputs/v25/provenance')/(account+'_inventory.json')).read_text())
        refs = [r['ref'] for r in inventory['kernels'] if re.search(r'sonicmaster-7000-(metrics|kl-ssim|pq-clap|attributes)', r['ref'])]
        api = authenticate(account)
        for ref in refs:
            dest = root/account/ref.split('/')[1]; dest.mkdir(parents=True, exist_ok=True)
            receipt = dest/'provenance.json'
            previous=json.loads(receipt.read_text()) if receipt.exists() else None
            if previous and previous.get('complete_small_output_collection'):
                records.append(previous); continue
            req = ApiGetKernelRequest(); req.user_name, req.kernel_slug = ref.split('/')
            with api.build_kaggle_client() as client:
                remote = client.kernels.kernels_api_client.get_kernel(req)
            raw = remote.blob.source
            try:
                nb = json.loads(raw)
                source = '\n\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
            except (ValueError, KeyError, TypeError):
                source = raw
            source = sanitize(source)
            # Data literals can be enormous; keep executable source with large literal assignments omitted.
            try:
                lines = source.splitlines(keepends=True)
                for n in reversed(ast.parse(source).body):
                    if isinstance(n, ast.Assign) and sum(len(s) for s in lines[n.lineno-1:n.end_lineno])>30000:
                        lines[n.lineno-1:n.end_lineno] = ['# Large data literal omitted; full source hash in provenance.json.\n']
                source = ''.join(lines)
            except SyntaxError:
                pass
            (dest/'source.py').write_text(source)
            record = dict(ref=ref, observed_utc=datetime.now(timezone.utc).isoformat(),
                source_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                inspected_sha256=hashlib.sha256(source.encode()).hexdigest(),
                private=remote.metadata.is_private, datasets=list(remote.metadata.dataset_data_sources),
                kernels=list(remote.metadata.kernel_data_sources), outputs=[])
            for page in output_pages(api, ref):
                for entry in page.files:
                    p = Path(entry.file_name)
                    assert not p.is_absolute() and '..' not in p.parts
                    # Numeric per-item tables and summaries; skip dependencies, embeddings and caches.
                    if p.suffix not in {'.csv','.json','.jsonl'} or any(t in p.parts for t in ['SonicMaster','cache','site-packages']):
                        continue
                    if p.name=='partial.json':
                        continue
                    response=requests.get(entry.url, timeout=60); response.raise_for_status()
                    if len(response.content)>=5_000_000: continue
                    text=response.content.decode('utf-8-sig'); clean=sanitize(text)
                    target=dest/p; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(clean)
                    record['outputs'].append(dict(path=str(target),remote_path=p.as_posix(),
                        sha256=hashlib.sha256(response.content).hexdigest(),stored_sha256=hashlib.sha256(clean.encode()).hexdigest(),bytes=len(response.content)))
            record['complete_small_output_collection']=True
            receipt.write_text(json.dumps(record,indent=2)+'\n');records.append(record)
            print(json.dumps(dict(ref=ref,kernels=record['kernels'],files=len(record['outputs']))),flush=True)
        print(account,'scoring kernels',len(refs),flush=True)
    (root/'index.json').write_text(json.dumps(dict(records=records,accounts=sorted(ALLOWED),
        waveform_downloaded=False,observed_utc=datetime.now(timezone.utc).isoformat()),indent=2)+'\n')


if __name__=='__main__':main()
