"""Small concurrent CSV logger used by every v25 engine call."""
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import uuid

FIELDS = ('run_id,date_utc,job,account,code_commit,engine_mode,flag_persistent,'
    'flag_2gpu,flag_vae_fp16,flag_amp,flag_skip_redundant,split,n_items,'
    'item_list_sha256,steps,solver,guidance,seed,precision_transformer,precision_vae,'
    'precision_t5,vae_mode,prompt_mode,chunk_mode,input_gain_mode,clamp,other_params_json,'
    'outputs_ref,metrics_ref,wall_s,s_per_item,gpu_h,backfilled').split(',')


def append_run(path, context, config, item, wall_s, extra=None):
    row = {key: '' for key in FIELDS}
    row.update({key: context.get(key, '') for key in ('job', 'account', 'code_commit')})
    row.update(run_id=uuid.uuid4().hex, date_utc=datetime.now(timezone.utc).isoformat(),
        engine_mode=config.mode, flag_persistent=int(config.persistent),
        flag_2gpu=int(config.two_gpu), flag_vae_fp16=int(config.vae_fp16),
        flag_amp=int(config.amp), flag_skip_redundant=int(config.skip_redundant),
        split=item.get('official_split', 'unspecified'), n_items=1,
        item_list_sha256=hashlib.sha256((item['id']+'\n').encode()).hexdigest(),
        steps=config.steps, solver=config.solver, guidance=config.guidance,
        seed=config.seed, precision_transformer='amp_fp16' if config.amp else 'float32',
        precision_vae='float16' if config.vae_fp16 else 'float32', precision_t5='float32',
        vae_mode=config.vae_mode, prompt_mode=config.prompt_mode,
        chunk_mode='single_or_skip' if config.skip_redundant else 'two_or_official_loop',
        input_gain_mode=config.input_gain, clamp=int(config.clamp),
        other_params_json=json.dumps(dict(item_id=item['id'], stitch=config.stitch,
            **(extra or {})), sort_keys=True), outputs_ref=item.get('outputs_ref', ''),
        wall_s=wall_s, s_per_item=wall_s, gpu_h=wall_s/3600., backfilled=0)
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0, 2)
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if stream.tell() == 0:
            writer.writeheader()
        writer.writerow(row)
        stream.flush()
    return row['run_id']
