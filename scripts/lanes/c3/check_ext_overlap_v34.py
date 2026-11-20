"""Send only released training track identities and staged EXT titles to a private metadata check."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from devfit32_inputs_v34 import OUT
from kaggle_v34 import collect, program, submit
from kaggle_access import authenticate, output_pages
from guard_c3 import guard
from live_capacity import read_only_retry
from splits_v33 import META


def staged_durations(items):
    """Read only the original geometry in the private stage's small JSON records."""
    import requests
    previous = OUT/'jobs/c3-v33-ext-clean-r3/collected/c3-v33-ext-clean/items'
    result, missing = {}, {}
    def record(item, raw):
        assert hashlib.sha256(raw).hexdigest()==item['record_sha256']
        r = json.loads(raw)
        assert r['source_id']==item['source_id'] and r['title']==item['title'] and r['split']=='EXT'
        result[r['source_id']] = r['original_frames']/r['sample_rate']
    for item in items:
        local = previous/item['source_id']/'record.json'
        if local.is_file():
            record(item,local.read_bytes())
        else:
            missing['c3-v33-ext-clean/items/'+item['source_id']+'/record.json'] = item
    if missing:
        owner = 'vanthinhh'
        ref = owner+'/sc203-c3-v34-ext-resume-r1'
        guard(owner,ref)
        api = authenticate(owner)
        for page in output_pages(api,ref):
            for entry in page.files:
                item = missing.get(entry.file_name)
                if item is None:
                    continue
                def read():
                    response = requests.get(entry.url,timeout=35)
                    response.raise_for_status()
                    return response.content
                try:
                    raw = read_only_retry(read)
                except requests.RequestException:
                    raise RuntimeError('Could not read EXT metadata for '+item['source_id']) from None
                record(item,raw)
                del missing[entry.file_name]
            if not missing:
                break
    if missing:
        raise ValueError('Private stage did not return every requested track record')
    return result


def inputs():
    stage = OUT/'ext_v34/sc203-c3-v34-ext-resume-r1/result.json'
    ext = json.loads(stage.read_text())
    assert ext['status']=='COMPLETE' and ext['split']=='EXT' and ext['metric_calls']==0
    lock = json.loads((OUT/'splits_v33/lock.json').read_text())
    receipt = json.loads((META/'receipt.json').read_text())
    assert receipt['revision']==lock['dataset_revision'] and receipt['audio_accessed'] is False
    names, durations = defaultdict(set), defaultdict(set)
    for part in receipt['files']:
        with (META/part['path']).open() as stream:
            for line in stream:
                meta = json.loads(line)['meta']
                if isinstance(meta,str):
                    meta = json.loads(meta)
                if meta['split']=='train':
                    sid = str(int(meta['source_id']))
                    titles = names[sid]
                    if meta.get('name'):
                        titles.add(meta['name'])
                    if meta.get('duration') is not None:
                        durations[sid].add(float(meta['duration']))
    assert len(names)==lock['census']['sources_by_inner_split']['train']==23500
    return dict(titles={r['source_id']:r['title'] for r in ext['items']},
                train={sid:sorted(values) for sid,values in names.items()}, revision=receipt['revision'],
                train_seconds={sid:sorted(values) for sid,values in durations.items()},
                ext_seconds=staged_durations(ext['items']),
                external_membership=ext['membership_sha256'],
                mtg_revision='cafd8e20c265ed84f1e61f1c875327971f43a62f')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args = parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'overlap.csv','candidates.csv','result.json'},'ext_overlap',OUT/'ext_v34'/args.name)
    else:
        submit(args.owner,args.name,program(Path('src/lanes/c3/ext_overlap_v34.py'),inputs(),'ext_overlap'),
               internet=True,timeout=1200)
