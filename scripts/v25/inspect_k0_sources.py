"""Read explicitly scoped SC203 kernel sources; never submit or fetch audio."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v24'))
from kaggle_access import authenticate, output_pages

REFS = {
    'lquangnhtt': ['sonicboost-v2', 'boost-speed-evaluation', 'sonic-boost-speed', 'audio-triplet-chunk'],
    'tietietie': ['boost-v4', 'evaluation-boost', 'triplet-chunk'],
}


def sanitize(text):
    # Notebook outputs are discarded; redact literal credentials before disk.
    text = re.sub(r'(?:hf_|ghp_)[A-Za-z0-9]{30,}|(?:github_pat_|KGAT_)[A-Za-z0-9_\-]{20,}', '[REDACTED]', text)
    lines = []
    for line in text.splitlines():
        if re.search(r'(?i)\b(hf_token|access_token|password|secret|api_key|kaggle_key)\b', line):
            line = re.sub(r'([=:]\s*)[\'\"][^\'\"]{12,}[\'\"]', r'\1"[REDACTED]"', line)
        lines.append(line)
    return '\n'.join(lines) + '\n'


def collect(account):
    import requests
    api = authenticate(account)
    root = Path('outputs/v25/provenance/k0') / account
    for slug in REFS[account]:
        record_path = root/(slug+'.json')
        record = json.loads(record_path.read_text())
        collected = []
        for page in output_pages(api, account+'/'+slug):
            for entry in page.files:
                rel = Path(entry.file_name)
                assert not rel.is_absolute() and '..' not in rel.parts
                if rel.suffix not in ['.json', '.jsonl', '.csv', '.txt', '.log']:
                    continue
                if rel.parts[0] == 'SonicMaster':
                    continue
                response = requests.get(entry.url, timeout=60)
                response.raise_for_status()
                assert len(response.content) < 5_000_000
                source = response.content.decode('utf-8-sig')
                cleaned = sanitize(source)
                dest = root/slug/rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(cleaned)
                collected.append(dict(path=str(dest),original_bytes=len(response.content),
                    original_sha256=hashlib.sha256(response.content).hexdigest(),
                    stored_sha256=hashlib.sha256(cleaned.encode()).hexdigest(),
                    redacted=cleaned.rstrip()!=source.rstrip()))
        record['collected_metadata'] = collected
        record['metadata_collected_utc'] = datetime.now(timezone.utc).isoformat()
        record_path.write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps(dict(ref=record['ref'],metadata_files=len(collected),audio_downloaded=False)),flush=True)


def main(account):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    api = authenticate(account)
    root = Path('outputs/v25/provenance/k0') / account
    root.mkdir(parents=True, exist_ok=True)
    for slug in REFS[account]:
        request = ApiGetKernelRequest(); request.user_name = account; request.kernel_slug = slug
        with api.build_kaggle_client() as client:
            remote = client.kernels.kernels_api_client.get_kernel(request)
        source = remote.blob.source
        try:
            notebook = json.loads(source)
            cells = notebook['cells']
            source_code = '\n\n'.join('# CELL '+str(i)+'\n'+''.join(c.get('source', []))
                for i, c in enumerate(cells) if c.get('cell_type') == 'code')
        except (ValueError, KeyError, TypeError):
            source_code = source
        cleaned = sanitize(source_code)
        (root/(slug+'.py')).write_text(cleaned)
        metadata = remote.metadata
        files = []
        try:
            for page in output_pages(api, account+'/'+slug):
                files.extend(dict(name=f.file_name) for f in page.files)
        except Exception as exc:
            files = [dict(listing_error=type(exc).__name__)]
        record = dict(ref=account+'/'+slug, observed_utc=datetime.now(timezone.utc).isoformat(),
            original_source_sha256=hashlib.sha256(source.encode()).hexdigest(),
            inspected_code_sha256=hashlib.sha256(cleaned.encode()).hexdigest(),
            private=metadata.is_private, source_bytes=len(source.encode()),
            outputs_listing=files, redacted=cleaned != source_code,
            source_only=True, waveform_downloaded=False)
        (root/(slug+'.json')).write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:record[k] for k in ['ref','private','source_bytes','waveform_downloaded']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('account', choices=list(REFS))
    parser.add_argument('--collect',action='store_true')
    args=parser.parse_args()
    (collect if args.collect else main)(args.account)
