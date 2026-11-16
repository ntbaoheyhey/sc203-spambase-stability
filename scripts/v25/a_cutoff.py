"""Conservative timestamp proof for the fixed R1 joint-scoring deadline."""
from datetime import datetime, timezone
import re

CUTOFF = datetime(2026, 11, 19, 11, tzinfo=timezone.utc)
JOINT = {f'J{i:02d}' for i in range(40)}


def require_joint_cutoff(rows, source_ids):
    """Accept collected, hash-bound score identities; never inspect metric values."""
    sources = set(source_ids)
    assert len(sources) == len(source_ids) == 64, 'Require the locked 64-source cohort'
    expected = {(cid, sid) for cid in JOINT for sid in sources}
    seen, jobs = set(), {}
    latest = None
    for row in rows:
        key = (row['config_id'], row['source_id'])
        assert key in expected and key not in seen, 'Duplicate or foreign score identity'
        seen.add(key)
        assert row['official_split'] == 'train'
        assert re.fullmatch(r'[0-9a-f]{64}', row['result_sha256'])
        assert re.fullmatch(r'[0-9a-f]{64}', row['table_sha256'])
        collected = datetime.fromisoformat(row['collected_utc'])
        assert collected.tzinfo is not None, 'Collection timestamp requires a timezone'
        collected = collected.astimezone(timezone.utc)
        assert collected < CUTOFF, 'No pre-cutoff collection evidence; keep importance pending'
        proof = {k: row[k] for k in ['result_sha256', 'table_sha256']}
        proof['collected_utc'] = collected.isoformat()
        job = row['score_job']
        assert job and (job not in jobs or jobs[job] == proof), 'Conflicting score receipt'
        jobs[job] = proof
        latest = collected if latest is None else max(latest, collected)
    assert seen == expected, 'Importance requires 40 joint configurations x 64 scored sources'
    return dict(eligible=True, cutoff_utc=CUTOFF.isoformat(), n_configs=40,
                n_sources_per_config=64, score_identities=len(seen),
                latest_collection_utc=latest.isoformat(), score_jobs=jobs,
                evidence_rule='Hash-verified COMPLETE score outputs collected before the cutoff; '
                              'later analysis is allowed. Late collection alone is insufficient.',
                metric_calculations=0)
