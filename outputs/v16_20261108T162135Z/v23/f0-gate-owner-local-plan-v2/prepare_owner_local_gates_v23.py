"""Route unsubmitted F0 analyses to an original owner with blocked outward IAM."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
original = base / 'v23/f0-gate-private-plan-v1/access-plan.json'
diagnosis = base / 'v23/gate-permission-readback/2026-11-12T050635.641951+0000/receipt.json'
assert read(diagnosis)['observations'][0]['recipient_is_viewer'] is False
assert read(diagnosis)['observations'][1]['http_status'] == 403
plan = read(original)
for job in plan['jobs']:
    assert not Path(job['folder']).exists(), 'A prepared/submitted gate must be preserved'
dest = base / 'v23/f0-gate-owner-local-plan-v2'
assert not dest.exists()
progress('PRE-STEP v23/F0 original-owner analysis routing: authority=5e/W.6; duplicate check=no gate folder/intent or sealed verdict and original 38 scorers unchanged; account=sirvesta128/CPU/GPU=0. Outward grant rejection and recipient 403 are proven. Move only the never-submitted analysis destination; no training, rendering, metrics or statistics on Mac.')
dest.mkdir(parents=True)
all_refs = sorted({ref for job in plan['jobs'] for ref in job['all_input_refs']})
assert len(all_refs) == 40
datasets = plan['jobs'][0]['datasets']
assert all(job['datasets'] == datasets for job in plan['jobs'])
target = 'sirvesta128'
updated = dict(jobs=[dict(account=target, arms=['FGD', 'DFT'],
                folders=[job['folder'] for job in plan['jobs']],
                source_refs=[ref for ref in all_refs if ref.split('/')[0] != target],
                all_input_refs=all_refs, datasets=datasets)], private_only=True,
                metric_calls=0, scientific_gate_changes=0,
                purpose='Original-owner F0 seal audit and unchanged analyses; replaces only the unsubmitted destination in v1.',
                original_plan=dict(path=str(original), sha256=sha(original)),
                diagnosis=dict(path=str(diagnosis), sha256=sha(diagnosis)))
(dest / 'access-plan.json').write_text(json.dumps(updated, indent=2) + '\n')
source = Path('.qa/v21/scripts/prepare_final_gate_recovered_v23.py')
body = source.read_text()
anchor = "    spec = dict(account=meta['account'], arm=arm, gate=gate, score_inputs=score_inputs,"
assert body.count(anchor) == 1
insert = ("    # Account-only routing after documented outward IAM rejection.\n"
          "    route = pin('outputs/v16_20261108T162135Z/v23/f0-gate-owner-local-plan-v2/access-plan.json')\n"
          "    assert read(route['path'])['jobs'][0]['account'] == 'sirvesta128'\n"
          "    original_account = meta['account']\n"
          "    meta['account'] = gate['account'] = 'sirvesta128'\n"
          "    gate['offline_bootstrap']['account'] = 'sirvesta128'\n")
body = body.replace(anchor, insert + anchor)
record_anchor = '                  arm=arm, folder=str(folder), sources=64, samples=448, original_scores=summaries,'
assert body.count(record_anchor) == 1
body = body.replace(record_anchor, record_anchor + '\n                  original_analysis_account=original_account, analysis_account=meta["account"], routing=route,')
builder = Path('.qa/v21/scripts/prepare_final_gate_owner_local_v23.py')
assert not builder.exists()
builder.write_text(body)
subprocess.run(['python3', '-m', 'py_compile', str(builder)], check=True)
shutil.copyfile(builder, dest / builder.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), status='PREPARED_ORIGINAL_OWNER_ANALYSIS_ROUTE', documents=documents,
              original_plan=updated['original_plan'], diagnosis=updated['diagnosis'],
              access_plan=dict(path=str(dest / 'access-plan.json'), sha256=sha(dest / 'access-plan.json')),
              builder_sha256=sha(builder), account=target, original_score_owners=38,
              metric_calls=0, statistical_calls=0, new_jobs=0, gpu_hours=0,
              unchanged=['training checkpoints', 'CPU 77-step pair', 'dev support', 'Cv seals',
                         '19 unique score owners per arm', 'numerical source hashes', 'runtime versions', 'gates'])
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original-owner F0 analysis route\n\n'
                 '- Item: sirvesta128 outward notebook Viewer grant denied (403); owner read succeeds, lquangnhtt recipient read denied, and policy remains unchanged.\n'
                 '- Evidence: `' + str(diagnosis) + '`; routing `' + str(dest / 'receipt.json') + '`.\n'
                 '- Attempts: one denied write, followed by read-only reconciliation; no repeated denied write.\n'
                 '- Next: run both never-submitted gates on sirvesta128 after verifying private incoming access and all 19 completed original partitions per arm. CPU training pair, seals and numerical gates stay fixed.\n'
                 '- User decision: none within the approved original-account CPU alternative; no permission or integrity waiver.\n')
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — F0 analysis destination correction\n\n'
                 'All 38 scorers and the matched CPU checkpoints are retained. The unsubmitted F0 seal audits/gates will use sirvesta128 after a verified outward IAM denial. Only the destination account and corresponding bootstrap identity change; original numerical source hashes, seals, support and gates do not. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/F0 original-owner route prepared: evidence=' + str(dest / 'receipt.json') + '; private recipient verification still required before either gate.')
checkpoint('v23 route unsubmitted F0 gates to original score owner',
           'Complete private incoming grants for the v2 sirvesta128 plan; collect original scorers, bind each gate only after 19 complete partitions, verify all inputs and submit once. Preserve original blend chain and all scientific gates.',
           [dest, 'docs/v21/BLOCKED.md', 'docs/v23/RECONCILE_v23.md'])
print(json.dumps(dict(status=record['status'], plan=str(dest / 'access-plan.json'))), flush=True)
