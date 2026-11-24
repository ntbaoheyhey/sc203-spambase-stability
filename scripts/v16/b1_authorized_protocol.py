"""Explicit user-approved deviations; original evidence remains unchanged."""
from pathlib import Path
import copy
import subprocess
from common import OUT, artifact, read, stop

AUTH = Path('docs/v16/GATE_AMENDMENT_AUTHORIZED.json')
CANONICAL = OUT / 'canonical-runtime-audit-v2/result.json'
_verified = None


def _signature(path):
    s=Path(path).stat()
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


def authorization():
    from b1_official_plan import committed_json, original_gate_report
    stop()
    value, pin = committed_json(AUTH)
    if (value['status'] != 'USER_AUTHORIZED' or
            set(value['authorized_exceptions']) !=
            {'external_scalar_parity', 'external_PQ_parity', 'raw_lag_veto'}):
        raise RuntimeError('Explicit scoped user authorization required')
    for evidence in value['proposal_documents'] + value['original_evidence']:
        if artifact(evidence['path']) != evidence:
            raise RuntimeError('Authorized proposal or original evidence changed')
    original = original_gate_report()
    if any(f['gate'] not in {'Step0', 'external_scalar_parity', 'external_PQ_parity'}
           for f in original['failures']):
        raise RuntimeError('A failure outside the authorized exceptions remains')
    summary = read(OUT / 'step0-summary/result.json')
    if (summary['samples'] != 1400 or summary['alignment_applied'] or
            read(summary['vae_stochasticity']['path'])['status'] != 'PASS'):
        raise RuntimeError('Incomplete cohort, changed timing or invalid VAE path')
    return dict(authorization=pin, original=original)


def execution_gate_report():
    global _verified
    from b1_official_plan import original_gate_report, committed_json
    stop()
    if _verified is not None:
        report, signatures = _verified
        if all(Path(p).exists() and _signature(p)==v for p,v in signatures.items()):
            return copy.deepcopy(report)
        _verified=None
    original = original_gate_report()
    if not AUTH.exists():
        return original
    authorized = authorization()
    if not CANONICAL.exists():
        return dict(status='BLOCKED', failures=[dict(gate='canonical_runtime_controls',
            status='PENDING')], **authorized, amendment_accepted=True)
    audit, pin = committed_json(CANONICAL)
    if (audit['status'] != 'PASS_CANONICAL_CONTROLS_EXTERNAL_DEVIATIONS_REPORTED' or
            audit['external_samples'] != 50 or audit['internal_failures'] or
            audit['authorization'] != authorized['authorization']):
        raise RuntimeError('Canonical runtime audit is incomplete or failed')
    for item in audit['sources'] + audit['evidence']:
        if artifact(item['path']) != item:
            raise RuntimeError('Canonical audit source/evidence changed')
    report = dict(status='PASS_WITH_DISCLOSED_DEVIATIONS', failures=[], **authorized,
        amendment_accepted=True, canonical_audit=pin, exact_external_parity=False,
        lag_physically_resolved=False, caller_override_allowed=False)
    auth=read(AUTH)
    paths=[AUTH,CANONICAL,*[p['path'] for p in audit['sources']+audit['evidence']+
        original['evidence']+auth['proposal_documents']+auth['original_evidence']],
        Path(subprocess.check_output(['git','rev-parse','--git-path','index'],text=True).strip())]
    _verified=(copy.deepcopy(report),{str(p):_signature(p) for p in paths})
    return report


def require_execution_gates():
    report = execution_gate_report()
    if report['status'] not in ('PASS', 'PASS_WITH_DISCLOSED_DEVIATIONS'):
        raise RuntimeError('B1_OFFICIAL_GATE_CLOSED: ' + str(report['failures']))
    return report
