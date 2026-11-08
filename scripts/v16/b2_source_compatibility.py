"""Check the architecture source used in static design against upstream v0.35.1."""
from common import *
import ast


def methods(path):
    return {n.name:{f.name:ast.dump(f,include_attributes=False) for f in n.body
        if isinstance(f,ast.FunctionDef)} for n in ast.parse(Path(path).read_text()).body
        if isinstance(n,ast.ClassDef)}


def main():
    ctx=launch('b2-source-compatibility',__file__,parameters={'static_only':True})
    local=Path('.qa/v14-device/lib/python3.11/site-packages/diffusers/models/autoencoders/autoencoder_oobleck.py')
    pinned=OUT/'local-only/degradation-source-exact/autoencoder_oobleck_0351.py'
    a,b=methods(local),methods(pinned)
    assert set(a)==set(b)
    rows=[dict(class_name=k,methods=len(a[k]),all_method_asts_equal=a[k]==b[k]) for k in a]
    result=dict(utc=now(),status='PASS' if all(r['all_method_asts_equal'] for r in rows) else 'FAIL',
        local_package='diffusers==0.30.0',reference_package='diffusers==0.35.1',
        local=artifact(local),reference=artifact(pinned),classes=rows,
        reference_url='https://github.com/huggingface/diffusers/blob/v0.35.1/src/diffusers/models/autoencoders/autoencoder_oobleck.py',
        boundary='Method AST equivalence supports static parameter/shape accounting; not whole-package or compiled-kernel equivalence.')
    dest=OUT/'b2-source-compatibility';dest.mkdir()
    put(dest/'result.json',result)
    record(ctx,'v16_b2_source_compatibility',[dest/'result.json'],status=result['status'])
    print(json.dumps(result))


if __name__=='__main__':main()
