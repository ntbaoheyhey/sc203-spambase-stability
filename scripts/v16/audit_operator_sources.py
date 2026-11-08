"""Verify connector source copies against immutable upstream Git blob IDs."""
from common import *
import ast


def main():
    ctx=launch('audit-operator-sources',__file__,parameters={'read_only_sources':True})
    pins={'deg_functions.py':'6338d7275d7d6e6daac159f2ccac23c9759fc5fd',
          'degrade_final_chunks.py':'a64e1d3fd5f1730e0f790e43fe9845df9b436d78',
          'compressor.py':'4a5864f81dfbc780a3e809517ccf19dcad2331d7'}
    rows=[]
    for name,pin in pins.items():
        exact=OUT/'local-only/degradation-source-exact'/name
        used=OUT/'local-only/degradation-source'/name
        data=exact.read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        same=ast.dump(ast.parse(data))==ast.dump(ast.parse(used.read_bytes()))
        rows.append(dict(filename=name,expected_git_blob=pin,actual_git_blob=blob,
            exact=artifact(exact),diagnostic_copy=artifact(used),
            full_ast_equal=same,copy_only_added_final_newline=used.read_bytes()==data+b'\n'))
        assert blob==pin and same
    dest=OUT/'operator-source-audit';dest.mkdir()
    result=dict(utc=now(),status='PASS',sources=rows,
        upstream_commit='ab32b2d456e461b6bbc188d666caf2eabefa2f31',
        explanation='Initial tool-to-file copies added one final newline; their ASTs are identical. Exact Git-blob-verified copies are preserved separately. Earlier diagnostic inputs remain unchanged.')
    put(dest/'result.json',result)
    record(ctx,'v16_operator_source_audit',[dest/'result.json'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
