"""Release only verified compression savings of immutable completed branches.

Future audio keeps the original incompressible bound. No artifact is deleted,
re-encoded or rescored; category limits and 15 GiB headroom are unchanged.
"""
import math
from pathlib import Path
import shutil

from common import OUT, artifact, read, stop
from b1_collected_evidence import EvidenceReader, digest
from b1_official_controller import FIXED_LIMIT, VALIDATION_RESERVE, HEADROOM

FIXED_ROOTS=(OUT/'b1-official-fixed',OUT/'local-only/b1-official-fixed')
VALIDATION_ROOTS=(OUT/'b1-official-validation',OUT/'local-only/b1-official-validation')
DERIVED={'blend_0p5':4,'vrg_residual_0p25':4,'vrg_residual_1':4,
         'blend_alpha_0p1':8,'B1-0':8,'B1-C':8}


def allocation(roots):
    used=0;seen=set();device=Path.cwd().stat().st_dev
    for root in map(Path,roots):
        if root.is_symlink() or not root.resolve().is_relative_to(Path.cwd().resolve()):
            raise RuntimeError('Budget roots must be regular workspace paths')
        if not root.exists():continue
        for path in (root,*root.rglob('*')):
            if path.is_symlink():raise RuntimeError('Budgeted path cannot be a symlink')
            try:st=path.stat()
            except FileNotFoundError:continue  # Undercounting only tightens free capacity.
            if st.st_dev!=device:raise RuntimeError('Budgeted filesystem changed')
            identity=(st.st_dev,st.st_ino)
            if identity not in seen:
                used+=max(st.st_size,st.st_blocks*512);seen.add(identity)
    return used


def branch_bound(itemsize,frames=1320960):
    raw=frames*2*itemsize+256
    return raw+math.ceil(raw/16383)*5+131072+frames*4+65536


def required_free(fixed_used,validation_used,credit):
    if any(type(x) is not int or x<0 for x in (fixed_used,validation_used,credit)):
        raise ValueError('Nonnegative integer accounting required')
    if fixed_used>FIXED_LIMIT or validation_used>VALIDATION_RESERVE or fixed_used+credit>FIXED_LIMIT:
        raise RuntimeError('Original category capacity exceeded')
    return HEADROOM+FIXED_LIMIT-fixed_used-credit+VALIDATION_RESERVE-validation_used


class RealizedSavings:
    def __init__(self):
        self.reader=EvidenceReader();self.signatures={};self.completed={};self.branches={}

    def verify_unchanged(self):
        for name,signature in self.signatures.items():
            p=Path(name);s=p.stat()
            if p.is_symlink() or signature!=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns):
                raise RuntimeError('A branch credited as immutable changed; no capacity release')

    def audit(self):
        stop();self.verify_unchanged()
        binding=read(FIXED_ROOTS[0]/'binding.json')
        rows={r['sample_id']:r for r in binding['plan']['rows']}
        campaign=read(FIXED_ROOTS[1]/'campaign/binding.json')
        renderer=read(FIXED_ROOTS[1]/'renders/binding.json')
        if (len(rows)!=1400 or renderer['manifest']!=binding['plan']['rows'] or
                renderer['support_frames']!=1320960 or
                digest(renderer)!=campaign['renderer_sha256']):
            raise RuntimeError('Original completed-campaign identity required')
        for path in sorted((FIXED_ROOTS[1]/'campaign/samples').glob('*.json')):
            if str(path) in self.completed:continue
            record=self.reader.document(artifact(path));sid=record['sample_id'];row=rows.get(sid)
            if (row is None or path.name!=digest(sid)+'.json' or
                    record['source_id']!=row['source_id'] or record['binding_sha256']!=digest(campaign)):
                raise RuntimeError('Completed sample identity differs')
            score=self.reader.document(record['sample'])
            if (score['sample_id']!=sid or score['runtime_sha256']!=campaign['scorer_sha256'] or
                    score['render_binding_sha256']!=digest(renderer)):
                raise RuntimeError('Completed score is not bound to the original renderer')
            rpath=FIXED_ROOTS[1]/'renders/samples'/(digest(sid)+'.json')
            rendered=self.reader.document(artifact(rpath))
            if rendered['sample_id']!=sid or rendered['binding_sha256']!=digest(renderer):
                raise RuntimeError('Completed render identity differs')
            for branch,itemsize in DERIVED.items():
                saved=rendered['branches'][branch]
                spec=dict(branch=branch,inputs={b:row['audio'][b]['sha256']
                    for b in ('input','vae','sonicmaster')},support_frames=1320960,
                    stft=renderer['stft'],sources=renderer['sources'])
                directory=FIXED_ROOTS[1]/'renders/renders'/digest(spec)
                if str(directory) in self.branches:continue
                if saved!=self.reader.document(artifact(directory/'result.json')) or saved['specification']!=spec:
                    raise RuntimeError('Completed derived branch differs')
                self.reader.verify(saved['audio'])
                floats=self.reader.document(saved['float_receipt']);self.reader.verify(floats['archive'])
                if (floats['shape']!=[1320960,2] or floats['no_precision_loss'] is not True or
                        Path(saved['audio']['path'])!=directory/'audio.wav' or
                        Path(floats['archive']['path'])!=directory/'floats/float.npy.gz'):
                    raise RuntimeError('Exact completed float/PCM archive required')
                used=allocation([directory]);upper=branch_bound(itemsize)
                if used>upper:raise RuntimeError('Completed branch exceeds its original bound')
                self.branches[str(directory)]=dict(upper_bytes=upper,actual_bytes=used,credit_bytes=upper-used)
            self.completed[str(path)]=sid
        for name in self.reader.pins:
            if name not in self.signatures:
                s=Path(name).stat();self.signatures[name]=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        self.verify_unchanged()
        return sum(r['credit_bytes'] for r in self.branches.values())

    def capacity(self,validation_charge=None):
        credit=self.audit()
        fixed=allocation(FIXED_ROOTS)
        # Validation may have reserved an imminent write: never erase that charge.
        validation=allocation(VALIDATION_ROOTS) if validation_charge is None else validation_charge
        required=required_free(fixed,validation,credit);free=shutil.disk_usage('.').free
        if free<required:raise RuntimeError('Remaining incompressible outputs and headroom do not fit')
        return dict(free_bytes=free,required_free_bytes=required,used_fixed_bytes=fixed,
            used_validation_bytes=validation,realized_credit_bytes=credit,
            verified_completed_samples=len(self.completed),verified_completed_branches=len(self.branches),
            fixed_limit_bytes=FIXED_LIMIT,validation_limit_bytes=VALIDATION_RESERVE,headroom_bytes=HEADROOM,
            future_compression_assumed=False,output_deleted=False)
