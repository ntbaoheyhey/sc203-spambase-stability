"""Exercise exact storage using already-rendered generated audio, no rescoring."""
from common import *
import copy
import gzip
import io
import shutil
import numpy as np
from lossless_float_archive import write_archive, decode_verified


def main():
    ctx=launch('lossless-float-storage-controls',__file__,parameters=dict(
        new_renders=0,new_metrics=0,official_audio_read=False,lossless=True))
    dest=OUT/'lossless-float-storage-controls';dest.mkdir()
    local=OUT/'local-only/lossless-float-storage-controls';local.mkdir()
    tables=read(OUT/'b1-fixed-file-controls-repair1/tables.json')
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        source=artifact('scripts/v16/lossless_float_archive.py'),
        fixture=artifact(OUT/'b1-fixed-file-controls-repair1/tables.json')))
    checks=[]; records=[]
    def check(name,condition):checks.append(dict(name=name,passed=bool(condition)))
    def reject(name,call):
        try:call();ok=False
        except (ValueError,RuntimeError,FileExistsError):ok=True
        check(name,ok)
    try:
        for row in tables['receipts']:
            if row['branch']=='clean':continue
            pin=row['render'];assert artifact(pin['path'])==pin
            render=read(pin['path']);pin=render['float_audio'];assert artifact(pin['path'])==pin
            wave=np.load(pin['path'],allow_pickle=False)
            where=local/(row['sample_id']+'-'+row['branch'])
            receipt,created=write_archive(where,wave)
            restored=decode_verified(where/'float.npy.gz',receipt)
            check('exact_float_bits_'+where.name,restored.dtype==wave.dtype and
                  restored.shape==wave.shape and restored.tobytes()==wave.tobytes())
            check('exact_existing_npy_'+where.name,receipt['uncompressed_sha256']==pin['sha256'])
            records.append(dict(sample_id=row['sample_id'],branch=row['branch'],
                original=pin,receipt=artifact(where/'result.json'),
                raw_bytes=receipt['uncompressed_bytes'],compressed_bytes=receipt['compressed_bytes']))
        saved=receipt
        resumed,created=write_archive(where,wave)
        check('resume_without_recompress',not created and resumed==saved)
        second,_=write_archive(local/'deterministic-repeat',wave)
        check('deterministic_gzip_bytes',second['archive']['sha256']==saved['archive']['sha256'])
        altered=wave.copy();altered[0,0]=np.nextafter(altered[0,0],np.inf)
        reject('changed_float_identity_rejected',lambda:write_archive(where,altered))
        reject('float32_precision_conversion_rejected',lambda:write_archive(local/'never-float32',wave.astype(np.float32)))
        nonfinite=wave.copy();nonfinite[0,0]=np.nan
        reject('nonfinite_rejected',lambda:write_archive(local/'never-nan',nonfinite))
        reject('insufficient_capacity_rejected',lambda:write_archive(local/'never-full',wave,headroom_bytes=2**70))
        check('capacity_failure_has_no_transaction',not (local/'never-full').exists())
        ambiguous=local/'ambiguous';ambiguous.mkdir();put(ambiguous/'intent.json',dict(synthetic_interruption=True))
        reject('ambiguous_intent_not_retried',lambda:write_archive(ambiguous,wave))
        bad=local/'corrupted.gz';raw=bytearray(Path(saved['archive']['path']).read_bytes());raw[len(raw)//2]^=1;bad.write_bytes(raw)
        corrupt=copy.deepcopy(saved);corrupt['archive']['path']=str(bad)
        reject('corruption_rejected_by_hash',lambda:decode_verified(bad,corrupt))
        result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            arrays=len(records),raw_bytes=sum(r['raw_bytes'] for r in records),
            compressed_bytes=sum(r['compressed_bytes'] for r in records),
            new_audio_rendered=0,new_metric_calls=0,official_audio_read=False,new_gpu_hours=0,
            scope='Existing generated-audio fixture only; compression ratio is not a real-data forecast')
        put(dest/'records.json',records)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error_type=type(exc).__name__,error=redact(str(exc)),
            checks=checks,new_metric_calls=0,official_audio_read=False)
    put(dest/'result.json',result)
    record(ctx,'v16_lossless_float_storage_controls',sorted(p for p in dest.iterdir() if p.is_file()),
        status=result['status'],split='generated_synthetic_audio')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
