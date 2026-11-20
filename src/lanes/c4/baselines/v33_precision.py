"""Explicit author-FP32 precision; retain the unused IEEE override for evidence.

The admitted path compiles the upstream AST unchanged. The earlier two-flag
override is retained as unused historical evidence, not a science recipe.
"""
import ast
import copy
import hashlib

TF32_TARGETS = (
    "torch.backends.cuda.matmul.allow_tf32",
    "torch.backends.cudnn.allow_tf32",
)


def validate_precision(record):
    expected = dict(dtype="float32", autocast=False, matmul_allow_tf32=True,
                    cudnn_allow_tf32=True)
    if not isinstance(record, dict) or any(type(record.get(k)) is not type(v)
                                         or record[k] != v for k, v in expected.items()):
        raise ValueError("Pinned C3/author FP32 requires no autocast and both TF32 flags true")
    for key in ("c1_ack_message", "c3_ack_message"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError("C1/C3 precision acknowledgement must be pinned before science")
    return record


def author_fp32_cli(source, filename):
    tree = ast.parse(source, filename=filename)
    assignments = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = ast.unparse(node.targets[0])
            if name in TF32_TARGETS:
                if name in assignments or not isinstance(node.value, ast.Constant) or node.value.value is not True:
                    raise ValueError("Upstream author precision changed")
                assignments[name] = True
    if set(assignments) != set(TF32_TARGETS):
        raise ValueError("Expected both author TF32 flags")
    return compile(tree, filename, "exec"), dict(
        upstream_sha256=hashlib.sha256(source.encode()).hexdigest(),
        effective_ast_sha256=hashlib.sha256(ast.dump(tree, include_attributes=False).encode()).hexdigest(),
        source_file_unchanged=True, executed_ast_unchanged=True, overrides={})


def exact_fp32_cli(source, filename):
    """Preserved, unused proposal; not admitted by the scientific manifest."""
    original = ast.parse(source, filename=filename)
    tree = copy.deepcopy(original)
    changed = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        name = ast.unparse(node.targets[0])
        if name in TF32_TARGETS:
            if name in changed or not isinstance(node.value, ast.Constant) or node.value.value is not True:
                raise ValueError("Unexpected upstream TF32 assignment")
            changed[name] = node
            node.value.value = False
    if set(changed) != set(TF32_TARGETS):
        raise ValueError("Expected exactly two upstream TF32 assignments")
    effective_ast = ast.dump(tree, include_attributes=False)
    # Prove the reversible AST delta is limited to the two declared booleans.
    for node in changed.values():
        node.value.value = True
    if ast.dump(tree, include_attributes=False) != ast.dump(original, include_attributes=False):
        raise ValueError("Unregistered change to the upstream CLI")
    for node in changed.values():
        node.value.value = False
    return compile(tree, filename, "exec"), dict(
        upstream_sha256=hashlib.sha256(source.encode()).hexdigest(),
        effective_ast_sha256=hashlib.sha256(effective_ast.encode()).hexdigest(),
        source_file_unchanged=True, executed_ast_unchanged=False,
        overrides={name: dict(upstream=True, effective=False) for name in TF32_TARGETS})
