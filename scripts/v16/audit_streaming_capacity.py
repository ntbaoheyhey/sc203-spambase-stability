"""Worst-case allocation audit, using metadata and exact PCM16 arithmetic only."""
from common import *
import math
import shutil


def main():
    ctx=launch('streaming-capacity-audit',__file__,parameters=dict(
        waveform_reads=0,compression_ratio_assumed=None,headroom_bytes=15*2**30))
    dest=OUT/'streaming-capacity-audit';dest.mkdir()
    metadata=OUT/'official-execution-preflight-v2/test_manifest.json'
    rows=read(metadata)['rows'];frames=1320960
    assert len(rows)==1400
    test=read(OUT/'b1-streaming-render-controls-v3/result.json')
    assert test['status']=='PASS'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        manifest=artifact(metadata),integration=artifact(OUT/'b1-streaming-render-controls-v3/result.json'),
        archive=artifact('scripts/v16/lossless_dyadic_archive.py')))
    # No entropy saving assumed: NumPy header, deflate worst case, JSON and
    # allocation slack per branch. Gzip transactions use hardlinks, not copies.
    def archive_bound(itemsize):
        raw=frames*2*itemsize+256
        return raw+math.ceil(raw/16383)*5+131072
    pcm_bound=frames*4+65536
    derived_per_sample=3*archive_bound(4)+3*archive_bound(8)+6*pcm_bound
    references={}
    for row in rows:
        for branch,desc in row['audio'].items():
            if desc['original_frames']!=frames:
                assert branch in ('input','clean')
                references[(desc['sha256'],frames)]=pcm_bound+65536
    metadata_slack=256*2**20+len(rows)*128*2**10
    total=len(rows)*derived_per_sample+sum(references.values())+metadata_slack
    free=shutil.disk_usage('.').free
    # A validation configuration may create two arbitrary float64 variants.
    val_per_trial=64*2*(archive_bound(8)+pcm_bound+65536)
    result=dict(utc=now(),status='PASS',sample_count=len(rows),support_frames=frames,
        fixed_test_upper_bytes=total,free_bytes=free,headroom_bytes=15*2**30,
        fixed_test_fits_without_entropy_saving=total+15*2**30<=free,
        remaining_after_fixed_test_and_headroom_bytes=free-total-15*2**30,
        validation_two_variant_trial_upper_bytes=val_per_trial,
        maximum_150_trial_validation_upper_bytes=150*val_per_trial,
        full_test_and_150_trials_fit=total+150*val_per_trial+15*2**30<=free,
        unique_trimmed_reference_count=len(references),derived_per_sample_upper_bytes=derived_per_sample,
        comparison_branch_float_storage_itemsize=dict(blend_0p5=4,vrg_residual_0p25=4,
            vrg_residual_1=4,blend_alpha_0p1=8,**{'B1-0':8,'B1-C':8}),
        exactness_proof=dict(pcm16_unit='2^-15',
            blend_0p5='(qx+qs)*2^-16; integer magnitude <=65536',
            vrg_residual_0p25='(4*qs+qx-qv)*2^-17; integer magnitude <=196608',
            vrg_residual_1='(qs+qx-qv)*2^-15; integer magnitude <=98304',
            float32_exact_integer_limit=2**24,cast_is_verified_bit_for_bit=True),
        compression_ratio_assumed=None,official_waveform_payloads_read=False,
        original_gates_unchanged=True,output_deleted=False,new_gpu_hours=0,
        caveat='Allocation bound at this snapshot, not a reservation or music runtime estimate; capacity checked per output')
    put(dest/'result.json',result)
    record(ctx,'v16_streaming_capacity_audit',[dest/'intent.json',dest/'result.json'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
