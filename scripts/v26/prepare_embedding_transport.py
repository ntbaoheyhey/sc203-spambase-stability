"""Private same-owner metadata shards avoid the one-megabyte kernel source limit."""
import hashlib
import json
from pathlib import Path
from embedding_transport import canonical_sha, encode_chunks


def verified_transport_tests():
    from prepare_scale_analysis import verified
    p, m, r = verified('v26-k1plus-embedding-tests-r1', 'embedding-transport-tests/result.json')
    assert r['all_pass'] and r['tests'] == 6
    for name in ['embedding_transport.py','embedding_transport_worker.py','scale_fad_worker.py','heldout_fad_worker.py']:
        assert hashlib.sha256(Path('scripts/v26',name).read_bytes()).hexdigest() == m['source_hashes'][name]
    return p


def ensure_transport(prefix, owners, embeddings, arms, n_sources, shared, inputs):
    from prepare_scale_analysis import package, unpack, verified
    digest = canonical_sha(embeddings)
    chunks = encode_chunks(embeddings, arms, n_sources)
    source = Path('scripts/v26/embedding_transport_worker.py')
    files = {n:shared[n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    files[source.name] = source.read_text()
    planned = []
    for owner_index, owner in enumerate(sorted(set(owners))):
        for chunk in chunks:
            job = prefix+'-embedding-'+chunk['alignment']+'-a'+str(owner_index)+'-r1'
            p = package(job, owner, files, dict(chunk=chunk, embeddings_sha256=digest),
                [*inputs, source, Path('scripts/v26/embedding_transport.py'),
                 Path('docs/v26/prereg/EMBEDDING_TRANSPORT.md')], 'embedding-transport')
            planned.append((owner, chunk, p))
    # Package all shards successfully before writing any, including the size guard.
    ready = True; outputs = {owner:dict(refs=[], chunks=[], receipts=[]) for owner in sorted(set(owners))}
    for owner, chunk, p in planned:
        folder = Path('outputs/v25/jobs')/p['job']
        if not folder.exists():
            folder.mkdir()
            (folder/'run.py').write_text(p['code'])
            for name, key in [('manifest.json','manifest'), ('kernel-metadata.json','metadata')]:
                (folder/name).write_text(json.dumps(p[key], indent=2)+'\n')
        manifest = json.loads((folder/'manifest.json').read_text())
        body = unpack(folder/'run.py')
        assert body['spec']['chunk'] == chunk and body['spec']['embeddings_sha256'] == digest
        assert manifest['source_hashes'] == p['manifest']['source_hashes']
        assert hashlib.sha256((folder/'run.py').read_bytes()).hexdigest() == manifest['script_sha256']
        if manifest['status'] != 'COMPLETE' or not manifest.get('end_utc'):
            ready = False; continue
        proof, _, result = verified(p['job'], 'embedding-transport/result.json')
        sealed = {k:v for k,v in chunk.items() if k != 'payload'}
        assert result['status'] == 'COMPLETE_EXACT_EMBEDDING_TRANSPORT'
        assert result['chunk'] == sealed and result['embeddings_sha256'] == digest
        outputs[owner]['refs'].append(manifest['kernel_ref'])
        outputs[owner]['chunks'].append(sealed); outputs[owner]['receipts'].append(proof)
    if not ready:
        print(json.dumps(dict(status='TRANSPORT_PREPARED_OR_ACTIVE', jobs=[p['job'] for _,_,p in planned],
            submitted=False, scientific_analysis_created=False)))
        return None
    for out in outputs.values():
        out['payload'] = dict(encoding='float64-le-mounted-shards-lossless', shape=[2,3,n_sources,512],
            alignment_order=['raw','aligned'], arm_order=arms, chunks=out.pop('chunks'))
    return outputs
