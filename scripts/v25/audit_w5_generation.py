"""Index sealed generation metadata for W5; audio and outcomes stay unopened."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    inventory=Path('outputs/v25/cohorts/w5_inventory.json');cohorts=json.loads(inventory.read_text())['cohorts']
    allowed={k:{r['id']:r for r in v['metadata']} for k,v in cohorts.items()}
    source_sets={k:set(v['eligible_sources']) for k,v in cohorts.items()}
    root=Path('outputs/v16_20261108T162135Z/v20b');inputs=[];generation={k:{} for k in cohorts};codec={k:{} for k in cohorts}

    def verified(path):
        folder=path.parents[2];choices=[]
        for name in ['summary-collection.json','metadata-collection.json']:
            receipt=folder/name
            if not receipt.exists():continue
            m=json.loads(receipt.read_text())
            if m.get('status')!='COMPLETE':continue
            for r in m.get('files',[]):
                if r['path']==str(path) and r['sha256']==sha(path):choices.append(receipt)
        assert choices,'Missing sealed metadata hash: '+str(path)
        ref=json.loads((folder/'submission.json').read_text())['ref'].removeprefix('/code/')
        assert ref.split('/')[0] in {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
        assert ref.split('/')[1].startswith('sc203-')
        inputs.append(dict(ref=str(path),sha256=sha(path),collection=str(choices[0]),collection_sha256=sha(choices[0]),kernel_ref=ref))
        return ref

    for kind,pattern in [('phase_r','*/collected/generated/result.json'),('fgd_dev','*/collected/fgd-baseline-generated/result.json')]:
        for path in sorted(root.glob(pattern)):
            data=json.loads(path.read_text())
            if not data['status'].startswith('COMPLETE'):continue
            selected=[r for r in data['rows'] if r['id'] in allowed[kind]]
            if not selected:continue
            ref=verified(path)
            for row in selected:
                item=row['id'];assert item not in generation[kind] and row['source_id']==allowed[kind][item]['source_id']
                hashes={a:row['hashes'][a+('.wav' if kind=='fgd_dev' else '')] for a in ['V','S']}
                generation[kind][item]=dict(source_id=row['source_id'],kernel_ref=ref,result_sha256=sha(path),waveform_hashes=hashes)
                if kind=='fgd_dev' and row['source_id'] not in codec[kind]:
                    receipt=path.parent/row['source_id']/'receipt.json'
                    assert sha(receipt)==row['clean_receipt']['sha256']
                    c=json.loads(receipt.read_text());assert c['source_id']==row['source_id']
                    codec[kind][row['source_id']]=dict(kernel_ref=ref,sha256=c['hashes']['Cv.wav'],
                        clean_sha256=c['C_pcm16_sha256'],receipt_sha256=sha(receipt))
    for path in sorted(root.glob('*/collected/codec-generated/result.json')):
        data=json.loads(path.read_text())
        if data['status']!='COMPLETE':continue
        selected=[r for r in data['rows'] if r['source_id'] in source_sets['phase_r']]
        if not selected:continue
        ref=verified(path)
        for row in selected:
            sid=row['source_id'];assert sid not in codec['phase_r']
            codec['phase_r'][sid]=dict(kernel_ref=ref,sha256=row['sha256'],clean_sha256=row['input_sha256'],result_sha256=sha(path))
    for kind in cohorts:
        assert set(generation[kind])==set(allowed[kind])
        assert set(codec[kind])==source_sets[kind]
    record=dict(utc=datetime.now(timezone.utc).isoformat(),status='SEALED_GENERATION_METADATA_COMPLETE_NOT_LIVE_MOUNT_CHECKED',
        inventory_ref=str(inventory),inventory_sha256=sha(inventory),inputs=inputs,generation=generation,codec=codec,
        summary={k:dict(sources=len(source_sets[k]),V_S_variants=len(generation[k]),Cv_sources=len(codec[k])) for k in cohorts},
        scientific_compute=False,audio_accessed=False,quality_numbers_read=0,reserve_outcomes_accessed=False,
        remaining=['verify C/X pins and common support','verify private owner-local mounts and concrete paths',
            'domain labels and any required stems','adopted pairs and frozen TRAIN thresholds before scoring'])
    output=Path('outputs/v25/provenance/w5_generation_inventory.json');assert not output.exists()
    output.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record['summary']))


if __name__=='__main__':main()
