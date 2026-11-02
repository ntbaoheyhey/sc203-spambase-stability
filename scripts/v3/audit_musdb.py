"""Audit official song names via bounded HTTP ranges; never download audio."""
import argparse
import csv
from pathlib import Path
import sys

import requests
from remotezip import RemoteZip

from msr_lab.provenance import run_directory, write_json


class RangeSession(requests.Session):
    def get(self, url, **kwargs):
        response = super().get(url, **kwargs)
        if response.status_code != 206:
            response.close()
            raise ValueError('Server did not honor range request; refuse whole-archive download')
        return response


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--out', required=True)
    args = parser.parse_args(); out = Path(args.out)
    with run_directory(out, ' '.join(sys.argv), kind='dataset_metadata_audit', packages=['requests', 'remotezip']) as run:
        url = 'https://zenodo.org/api/records/3338373'
        response = requests.get(url, timeout=30); response.raise_for_status()
        meta = response.json(); write_json(out / 'record.json', meta)
        archive = next(f for f in meta['files'] if f['key'] == 'musdb18hq.zip')
        run['archive_checksum'] = archive['checksum']
        try:
            with RangeSession() as session, RemoteZip(archive['links']['self'], session=session, timeout=30) as zipped:
                names = zipped.namelist()
            rows = []
            for name in names:
                parts = name.split('/')
                if not name.endswith('/mixture.wav'):
                    continue
                split = next(s for s in ['train', 'test'] if s in parts)
                rows.append({'path': name, 'split': split, 'song_id': parts[parts.index(split) + 1],
                             'song_id_source': url, 'identity_scope': 'official release title; cross-dataset aliases unresolved'})
            with (out / 'songs.csv').open('w', newline='') as stream:
                writer = csv.DictWriter(stream, list(rows[0])); writer.writeheader(); writer.writerows(rows)
            overlap = {r['song_id'] for r in rows if r['split'] == 'train'} & {r['song_id'] for r in rows if r['split'] == 'test'}
            audit = {'songs': len(rows), 'members': len(names), 'splits': {s: sum(r['split'] == s for r in rows) for s in ['train', 'test']},
                     'title_overlap': sorted(overlap), 'audio_downloaded': False, 'audio_checksums_verified': False,
                     'checkpoint_contamination': 'unresolved', 'pilot_overlap': 'unresolved',
                     'eligible_for_confirmation': False}
        except (requests.RequestException, ValueError, OSError) as exc:
            audit = {'blocked': str(exc), 'audio_downloaded': False, 'eligible_for_confirmation': False}
        write_json(out / 'audit.json', audit); print(audit)


if __name__ == '__main__':
    main()
