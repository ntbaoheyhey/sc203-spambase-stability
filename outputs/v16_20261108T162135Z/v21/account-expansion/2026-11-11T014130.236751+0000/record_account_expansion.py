"""Record explicit user account/group authority once and update future guards."""
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
receipt = root/'account-expansion/2026-11-11T014130.236751+0000/receipt.json'
names = [r['username'] for r in read(receipt)['accounts']]
assert names == ['cementtttt','tnpham1710']
auth = Path('docs/v20/AUTHORIZATION.md')
marker = '## v21c additional accounts and SC203 group sharing'
assert marker not in auth.read_text()
progress('PRE-STEP user steering/record account expansion and group scope: authority=explicit user request in current continuation; duplicate check=one registration receipt, unique authorization heading, existing profile identities; account=none/GPU=0. No new job or permission mutation.')
with auth.open('a') as stream:
    stream.write('\n'+marker+'\n\n'
        'Explicit user request received during the 2026-11-11 continuation: add the two supplied Kaggle accounts to the same external profile store as the existing six, and put all SC203 datasets/notebooks into the SC203 group. Credentials are never included in repository evidence or logs.\n\n'
        '- Verified new identities: `cementtttt` and `tnpham1710`; credential-registration evidence: `'+str(receipt)+'`, SHA256 `'+sha(receipt)+'`. Both credentials remain in owner-only files in the external SC203 profile directory.\n'
        '- The approved personal-account set is now eight: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710. This supersedes the earlier six-account limit only for these two verified identities. Use the same authentication adapter, actual quota checks, pinned-asset verification and passing bootstrap before first research use.\n'
        '- Inspect the actual SC203 group and its membership. Provision private group access for every SC203-owned dataset/notebook under the approved accounts, preserving existing grants, owners, resource IDs, versions, scripts, data and seals. Interpret grouping through supported group IAM without resubmitting notebooks or copying/renaming evidence. Do not substitute a foreign group, expose public resources or touch non-SC203 work. If the exact group is ambiguous, resolve its identity before a write.\n'
        '- Group permission writes are explicitly authorized by this request; owner/recipient readback must verify the result. Membership invitations/messages, public sharing, a new group or scientific gate changes are not inferred. Record platform limitations and continue independent work under section 5e.\n'
        '- All original scientific/data-integrity gates, no fresh-test scoring or test-driven choice, no duplicate or interrupted jobs, private draft PR, >=50 GB free and evidence preservation remain binding.\n')
remote = Path('scripts/v20/remote_v20c.py')
old = "ACCOUNTS=('aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie')"
new = "ACCOUNTS=('aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710')"
assert remote.read_text().count(old) == 1
remote.write_text(remote.read_text().replace(old,new))
state = Path('scripts/v21/state_checkpoint.py')
value = state.read_text()
value = value.replace('six profiles at :33.', 'eight profiles: original six plus cementtttt/tnpham1710 under the additional-accounts amendment.')
value = value.replace('six explicitly allowed profiles only;', 'eight explicitly allowed profiles only (additional-accounts amendment);')
state.write_text(value)
subprocess.run(['python3','-m','py_compile',str(remote),str(state)],check=True)
with Path('docs/v21/KAGGLE_SHARING.md').open('a') as stream:
    stream.write('\n## '+utc()+' — explicit eight-account/group continuation\n\n'
        'The user explicitly added `cementtttt` and `tnpham1710` and requested all SC203 datasets/notebooks grouped under SC203. Both identities are verified and externally registered; eight accounts are now allowed. Exact group discovery and private resource-policy inventory precede any grant. Existing source owners, versions and seals are preserved. No group-wide success is claimed until policy and recipient readback pass.\n')
dest = receipt.parent
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/register_two_accounts.py',dest/'register_two_accounts.py')
progress('RESULT user steering/account expansion: eight-account guard and unique authorization recorded; next resolve exact SC203 group and inventory private resources, preserving ongoing Phase R. Receipt='+str(receipt))
checkpoint('v21 authorize two verified accounts and private SC203 group access',
    'Identify the SC203 group, inventory SC203 datasets/notebooks and preserve private existing versions while applying verified group access; keep original Phase R jobs monitored.',
    [auth,remote,state,dest,'docs/v21/KAGGLE_SHARING.md'])
