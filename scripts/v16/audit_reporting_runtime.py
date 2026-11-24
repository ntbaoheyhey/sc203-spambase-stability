"""Identify actual scorer and report runtimes from bound receipts; no scoring."""
from common import *
import importlib.metadata


def main():
    ctx=launch('reporting-runtime-identity',__file__,device='cpu-metadata-audit',
        parameters=dict(new_metric_calls=0,new_gpu_hours=0,processes_changed=False))
    dest=OUT/'reporting-runtime-identity';dest.mkdir()
    files=[OUT/'b1-official-fixed/runtime.json',OUT/'b1-official-validation/runtime.json',
        OUT/'selected-parallel-controls/runtime.json',
        OUT/'selected-parallel-controls-statistical-runtime/runtime.json']
    pins=[artifact(p) for p in files]
    put(dest/'intent.json',dict(utc=now(),inputs=pins,parameters=ctx['parameters']))
    fixed,val,first,report=[read(p) for p in files]
    actual={name:importlib.metadata.version(name) for name in ('numpy','scipy','torch','matplotlib')}
    assert {k:fixed['scorer']['packages'][k] for k in ('numpy','scipy','torch')}=={k:actual[k] for k in ('numpy','scipy','torch')}
    assert {k:val['metric_packages'][k] for k in ('numpy','scipy','torch')}=={k:actual[k] for k in ('numpy','scipy','torch')}
    assert fixed['renderer']['numpy']==actual['numpy']==report['numpy']=='1.26.4'
    assert first['numpy']=='2.1.3'
    result=dict(utc=now(),status='PASS',actual_model_and_reporting_packages=actual,
        initial_controller_test_numpy=first['numpy'],
        interpretation='The two live audio scorers and report environment use the same NumPy/SciPy versions. The separate controller test used NumPy2.1.3. Numerical reports match sequential/parallel within each environment; no cross-version identity claim.',
        processes_changed=False,new_metric_calls=0,new_gpu_hours=0,inputs=pins)
    assert all(artifact(p['path'])==p for p in pins)
    put(dest/'result.json',result)
    record(ctx,'v16_reporting_runtime_identity',[dest/'intent.json',dest/'result.json'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
