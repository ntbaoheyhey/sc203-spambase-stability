"""Derive full E2 from the verified smoke without changing embedded scientific code."""
import ast
import copy
import json

ALLOWED_RECIPE_CHANGES={'steps','require_sources','session_seconds'}


def read_spec(source):
    tree=ast.parse(source)
    candidates=[node for node in tree.body if isinstance(node,ast.Assign)
                and any(isinstance(target,ast.Name) and target.id=='SPEC' for target in node.targets)]
    if len(candidates)!=1:
        raise ValueError('Expected exactly one immutable worker specification')
    node=candidates[0]
    if (not isinstance(node.value,ast.Call) or ast.unparse(node.value.func)!='json.loads'
            or len(node.value.args)!=1 or node.col_offset!=0):
        raise ValueError('Unsupported worker specification encoding')
    return node,json.loads(ast.literal_eval(node.value.args[0]))


def derive_e2(source,shared):
    node,original=read_spec(source)
    if (shared['phase']!='full-E2' or shared['paired_owner']!='C4'
            or original['code_commit']!=shared['code_commit']
            or shared['recipe']['latent_source']!='oracle'
            or shared['recipe']['no_x'] or shared['recipe']['resume'] is not None
            or shared['recipe']['resume_sha256'] is not None):
        raise ValueError('Full E2 requires the unchanged oracle code and fresh paired initialization')
    if set(shared['recipe'])!=set(original['recipe']):
        raise ValueError('Do not silently add or drop scientific arguments')
    for key,value in original['recipe'].items():
        if key not in ALLOWED_RECIPE_CHANGES and shared['recipe'][key]!=value:
            raise ValueError('Shared full E2 changed an unapproved scientific field: '+key)
    if shared['manifest_sha256']!=shared['c3_data']['result_sha256']:
        raise ValueError('Full E2 manifest pin mismatch')
    if shared['c3_data']['split_lock_sha256']!=original['c3_data']['split_lock_sha256']:
        raise ValueError('Full E2 cannot change split membership authority')
    if (not 0<shared['recipe']['session_seconds']<=shared['server_timeout_s']-180
            or shared['recipe']['steps']<=0 or shared['recipe']['require_sources']<=0):
        raise ValueError('Invalid declared training work/session margin')
    spec=copy.deepcopy(original)
    spec.update(recipe=copy.deepcopy(shared['recipe']),c3_data=copy.deepcopy(shared['c3_data']))
    lines=source.splitlines(keepends=True)
    updated=''.join(lines[:node.lineno-1])+'SPEC=json.loads('+repr(json.dumps(spec))+')\n'+''.join(lines[node.end_lineno:])
    return updated,spec
