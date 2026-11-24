"""Read/hash metadata and pack V5 vectors; all statistics execute remotely."""
from collections import defaultdict
import base64
import gzip
import hashlib
import json
from guard_c3 import ROOT,guard
from prepare_initial import make
from render_followups import verified


def main():
    guard()
    ref='outputs/lanes/c3/jobs/c3-primary-r1/payload.json.gz'
    provenance=json.loads((ROOT/'outputs/lanes/c3/jobs/c3-primary-r1/payload-provenance.json').read_text())
    packed=(ROOT/ref).read_bytes();assert hashlib.sha256(packed).hexdigest()==provenance['compressed_sha256']
    raw=gzip.decompress(packed);assert hashlib.sha256(raw).hexdigest()==provenance['payload_sha256']
    primary=json.loads(raw);result,proof=verified('c3-primary-r1')
    cohort=primary['k1']['cohort'];rows=cohort['rows'];ids=cohort['source_ids']
    assert len(ids)==len(set(ids))==64 and {r['source_id'] for r in rows}==set(ids)
    groups=defaultdict(list)
    for row in rows:groups[row['C_sha256']].append(row['source_id'])
    duplicates=[v for v in groups.values() if len(v)>1]
    assert not duplicates,'Need cluster plan for duplicate content before running this package'
    identity=dict(source_count=len(ids),unique_source_ids=True,distinct_clean_waveform_hashes=len(groups),
        duplicate_clean_byte_groups=duplicates,metadata_row_hashes_unique=len({r['metadata_row_sha256'] for r in rows})==64,
        artist_membership_available=all('artist_id' in r for r in rows),album_membership_available=all('album_id' in r for r in rows),
        source_ids_are_independent_artists='UNPROVED',checkpoint_training_exposure='UNKNOWN',
        no_audio_loaded_locally=True,scope='Identity and existing recorded hashes only; equal-byte exclusion does not detect related songs or recordings')
    (ROOT/'outputs/lanes/c3/provenance/dependence_metadata.json').write_text(json.dumps(identity,indent=2)+'\n')
    vectors=[]
    for study,contrast,candidate in [('k1','S_on-S_off','S_on'),('h1','P5_minus_S_off','P5')]:
        source=primary[study]
        index={(r['source_id'],r['arm'],r['aligned'],r['region']):r for r in source['rows']}
        for mode in ['raw','aligned']:
            for metric in ['pq','visqol']:
                old=next(r for r in result[study]['post_hoc_influence'] if r['contrast']==contrast and r['mode']==mode and r['metric']==metric)
                vectors.append(dict(study=study,contrast=contrast,mode=mode,metric=metric,source_ids=ids,
                    candidate=[index[(sid,candidate,mode=='aligned','tail')][metric] for sid in ids],
                    baseline=[index[(sid,'S_off',mode=='aligned','tail')][metric] for sid in ids],previous_influence=old))
    payload=dict(vectors=vectors,identity_audit=identity,primary_proof=proof)
    raw=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    sources=['src/lanes/c3/independent_stats.py','src/lanes/c3/robustness.py','scripts/lanes/c3/prepare_robustness.py']
    code='\n'.join((ROOT/p).read_text() for p in sources[:2])+'\nimport base64,gzip\n'
    code+='payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(gzip.compress(raw,mtime=0)).decode())+'))\n'
    code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
    code+='run_robustness(json.loads(payload_bytes))\n'
    make('c3-robustness-r1','vanthinhh',code,'c3-robustness',source_files=sources,priority=4,
        inputs=[ref,'outputs/lanes/c3/jobs/c3-primary-r1/payload-provenance.json',proof['result_path'],
                'outputs/lanes/c3/provenance/primary_verified.json','outputs/lanes/c3/provenance/dependence_metadata.json',
                'outputs/v26/cohorts/k1plus_train64.json','docs/lanes/c3/V5_CONTRACT.md'])
    print(json.dumps(dict(vectors=len(vectors),source_identity=identity)))


if __name__=='__main__':main()
