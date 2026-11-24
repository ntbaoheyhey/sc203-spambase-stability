"""Strict source-matched C1 distribution FAD, using unchanged pinned functions."""
import ast
from pathlib import Path


def pinned_engine(source):
    assert (Path('/')/'kaggle/input').is_dir(), 'FAD executes on Kaggle only'
    import numpy as np
    nodes = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)
             and node.name in ('psd_sqrt', 'frechet_distance')]
    if len(nodes) != 2:
        raise ValueError('Missing or duplicate pinned FAD definitions')
    namespace = dict(np=np)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'c1-pinned-fad', 'exec'), namespace)
    return namespace['frechet_distance']


def matrix(records, source_ids):
    import numpy as np
    if len(source_ids) < 2 or len(source_ids) != len(set(source_ids)):
        raise ValueError('Invalid expected source population')
    found = {}
    for row in records:
        sid = row['source_id']
        if sid in found or sid not in source_ids:
            raise ValueError('Duplicate or unexpected source embedding')
        found[sid] = row['embedding']
    if set(found) != set(source_ids):
        raise ValueError('Incomplete fixed source population')
    values = np.asarray([found[sid] for sid in source_ids], dtype=np.float64)
    if values.shape != (len(source_ids), 512) or not np.isfinite(values).all():
        raise ValueError('Invalid embedding dimension or nonfinite input')
    return values
