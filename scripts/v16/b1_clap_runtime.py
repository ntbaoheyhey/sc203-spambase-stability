"""Load the unchanged v15 CPU-v2 CLAP path without legacy common-module imports."""
import ast
import gc
import json
import sys
import types
import zipfile
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from common import artifact, read, sha


def load_clap_v2():
    source=Path('scripts/v12/independent_learned.py')
    assets=Path('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets')
    namespace=dict(P=Path,ASSETS=assets,WHEELS=assets/'wheelhouse',read=read,sha=sha,
        ast=ast,sys=sys,types=types,zipfile=zipfile,json=json,np=np,torch=torch,F=F,gc=gc)
    names={'wheel','definitions','load_clap'}
    nodes=[n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    if {n.name for n in nodes}!=names:
        raise ValueError('Pinned CPU-v2 loader definitions missing')
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),namespace)
    cont=Path(Path('docs/v12/CONTINUATION_OUTPUT').read_text().strip())
    pin=next(p for p in read(cont/'metric-download-complete.json')['models'] if 'clap' in p['repo'])
    if sha(pin['data']['path'])!=pin['expected_sha256']:
        raise RuntimeError('CLAP checkpoint hash mismatch')
    clap,coverage=namespace['load_clap'](Path(pin['data']['path']))
    coverage.update(checkpoint=artifact(pin['data']['path']),
        wheels=[artifact(namespace['wheel'](n)) for n in ('laion_clap','torchlibrosa')],
        implementation=artifact(__file__),loader_source=artifact(source),
        recipe_source=artifact('scripts/v15/clap_core_repair1.py'),
        mean='3 normalized 10s crop vectors; float64 normalization/mean; no renormalization afterwards',
        extraction='Unchanged ASTs of wheel/definitions/load_clap only; no legacy common import')
    return clap,coverage
