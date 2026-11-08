"""Metadata-only disk feasibility under the committed float-retention rules."""
from common import *
import shutil


def main():
    ctx=launch('selection-storage-budget',__file__,parameters=dict(
        waveform_reads=0,metric_calls=0,new_gpu_hours=0,protocol_changed=False,
        retention='Keep every generated pre-clamp float output and PCM export'))
    dest=OUT/'selection-storage-budget';dest.mkdir()
    previous=read(OUT/'streaming-capacity-audit/result.json')
    free=shutil.disk_usage('.').free;headroom=15*2**30
    fixed=previous['fixed_test_upper_bytes'];trial=previous['validation_two_variant_trial_upper_bytes']
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        prior=artifact(OUT/'streaming-capacity-audit/result.json'),
        protocol=artifact(DOCS/'WS5_PROSPECTIVE_SELECTION.md'),
        prereg=artifact(DOCS/'PREREG_v16_B1.md'),
        assumption='Worst-case independent incompressible outputs; no compression gain or deletion assumed'))
    plans=[]
    for each in (1,5,10,11,15,20,30):
        total=5*each;need=fixed+total*trial+headroom
        plans.append(dict(trials_per_seed=each,total_trials=total,
            upper_allocation_bytes=need,additional_free_bytes_required=max(0,need-free),
            fits_now=need<=free,adaptive_suggestions_per_seed=max(0,each-10),
            note='Resource scenario only; no trial cap or prospective selection rule changed'))
    result=dict(utc=now(),status='PASS',scope='resource_arithmetic_only',free_bytes=free,
        fixed_test_upper_bytes=fixed,per_two_variant_validation_trial_upper_bytes=trial,
        headroom_bytes=headroom,max_full_validation_configs_after_fixed_test=max(0,(free-fixed-headroom)//trial),
        even_five_seed_allocation_upper=max(0,(free-fixed-headroom)//(trial*5)),
        scenarios=plans,external_data_volume_available=False,
        volume_observation='Only system/APFS/recovery mounts were visible to df; no separate data disk observed',
        constraints=['No output deletion','No lossy quantization','No implicit float-retention amendment',
            'No selection on test','Original KL/PQ/alignment gates unchanged'],
        outcome='Full150-trial retention does not fit; resource plan requires additional capacity or explicit prospective redesign',
        no_launch=True,official_waveform_payloads_read=False,new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_selection_storage_budget',[dest/'intent.json',dest/'result.json'],status='PASS')
    print(json.dumps({k:v for k,v in result.items() if k!='scenarios'}))


if __name__=='__main__':main()
