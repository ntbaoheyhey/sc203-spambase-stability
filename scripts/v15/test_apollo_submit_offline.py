"""Exercise the real typed SDK without credentials or network."""
from submit_apollo_gpu import build_request
request = build_request({'id':'lquangnhtt/sc203-v15-apollo-20261108-a1',
    'title':'sc203 v15 apollo 20261108 a1','dataset_sources':['lquangnhtt/sc203-development-20261106']},'print(1)')
assert request.is_private and request.enable_gpu and not request.enable_tpu
assert request.machine_shape == 'NvidiaTeslaT4' and request.session_timeout_seconds == 2700
assert request.text == 'print(1)' and request.dataset_data_sources == ['lquangnhtt/sc203-development-20261106']
print('Typed SaveKernel request offline PASS; no credential/API call')
