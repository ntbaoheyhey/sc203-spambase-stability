"""Untuned Apollo and loudness baseline on the same validation64, CPU only."""
import sys, importlib.util, types, time
from pathlib import Path
sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old
spec = importlib.util.spec_from_file_location('v15_common', 'scripts/v15/common.py')
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
import numpy as np
import torch
import librosa
import pyloudnorm as pyln
from scipy.signal import resample_poly
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.metrics import paired_metrics
spec = importlib.util.spec_from_file_location('hf_independent', 'scripts/v15/clap_independent_repair1.py')
hf = importlib.util.module_from_spec(spec); spec.loader.exec_module(hf)


def load_apollo():
    assets = c.read(c.OUT/'second-model/assets.json')
    for item in assets['sources']:
        assert c.sha(item['path']) == item['sha256']
    root = c.OUT/'local-only/apollo/look2hear/models'
    package = types.ModuleType('sc203_apollo'); package.__path__ = [str(root)]
    sys.modules['sc203_apollo'] = package
    for name in ['base_model', 'apollo']:
        spec = importlib.util.spec_from_file_location('sc203_apollo.'+name, root/(name+'.py'))
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module; spec.loader.exec_module(module)
    model = module.Apollo(sr=44100, win=20, feature_dim=256, layer=6)
    checkpoint = torch.load(assets['checkpoint']['path'], map_location='cpu', weights_only=False)
    assert checkpoint['model_name'] == 'Apollo'
    model.load_state_dict(checkpoint['state_dict'], strict=True)
    return model.cpu().eval().requires_grad_(False)


def loudness_baseline(audio):
    meter = pyln.Meter(44100)
    value = float(meter.integrated_loudness(audio.T))
    assert np.isfinite(value)
    gain = 10**((-14-value)/20)
    peak = max(float(np.abs(audio).max()), float(np.abs(resample_poly(audio, 4, 1, axis=-1)).max()))
    gain = min(gain, 10**(-1/20)/peak)
    result = (audio*gain).astype(np.float32)
    return result, {'input_lufs':value,'gain':gain,'achieved_lufs':float(meter.integrated_loudness(result.T)), 'peak_limit_dbfs':-1}


def main():
    ctx = c.launch('second-model-apollo-recovery1', 'scripts/v15/second_model_apollo_recovery1.py', parameters={'methods':['Loudness_DSP','Apollo'], 'sources':64,'device':'cpu'})
    guard = c.mutex('second-model-run'); slot = c.mutex('heavy-cpu-slot-2')
    limits = threadpool_limits(limits=1); torch.set_num_threads(2); torch.manual_seed(15007)
    selection = c.read(c.OUT/'second-model/selection.json')
    assert selection['selected'] == ['Apollo','Loudness_DSP']
    dest = c.OUT/'second-model/results'; dest.mkdir(exist_ok=True)
    assert c.read(dest/'Loudness_DSP-complete.json')['sources'] == 64
    pins = c.read(old.CONT/'metric-download-complete.json')['models']
    pqpin = next(x for x in pins if 'audiobox' in x['repo'])
    clpin = next(x for x in pins if 'clap' in x['repo'])
    for pin in (pqpin,clpin): assert c.sha(pin['data']['path']) == pin['expected_sha256']
    pq, _ = old.load_pq(Path(pqpin['data']['path']))
    clap, _ = old.load_clap(Path(clpin['data']['path']))
    independent, extractor, _ = hf.load_hf(Path(clpin['data']['path']))
    subset = set(c.read(c.OUT/'clap-v2/core-plan.json')['independent_sources'])
    rows = sorted(c.read(c.V12/'pilot-rows.json'),key=lambda r:str(r['source_id']))
    all_receipts = []
    for name in ['Apollo']:
        model = load_apollo() if name == 'Apollo' else None
        embeds, independent_embeds = [], []
        for row in rows:
            c.stop(); started = time.monotonic()
            inp, _, target = old.waves(row)
            if model is None:
                wave, details = loudness_baseline(inp)
            else:
                with torch.inference_mode():
                    wave = model(torch.from_numpy(np.ascontiguousarray(inp)).unsqueeze(0))[0].cpu().numpy()
                details = {'full_file_inference':True,'autocast':False,'default_architecture':{'sr':44100,'win':20,'feature_dim':256,'layer':6}}
            assert wave.shape == inp.shape and np.isfinite(wave).all()
            folder = c.OUT/'local-only/second-model'/name; folder.mkdir(parents=True,exist_ok=True)
            path = folder/(row['id']+'.npy')
            with path.open('xb') as stream: np.save(stream,wave,allow_pickle=False)
            metrics = paired_metrics(wave,target)
            mono = librosa.resample(wave.mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
            metrics['pq'] = pq(mono); embedding = clap(mono); embeds.append(embedding)
            check = None
            if row['source_id'] in subset:
                other = hf.embedding(independent,extractor,wave)
                error = float(np.max(np.abs(other-embedding)))
                check = {'max_abs_error':error,'tolerance':1e-4,'pass':error<=1e-4}
                independent_embeds.append(other)
                assert check['pass'], 'stop independent metric branch; no tolerance tuning'
            rp = dest/(name+'-'+row['id']+'.json')
            c.put(rp,{'utc':c.now(),'source_id':row['source_id'],'method':name,'metrics':metrics,'waveform':c.artifact(path),
                      'details':details,'clap_check':check,'wall_s':time.monotonic()-started})
            all_receipts.append(c.artifact(rp))
            print(name,len(embeds),'/64',row['id'],round(time.monotonic()-started,2),flush=True)
        ep = dest/(name+'-embeddings.npz')
        with ep.open('xb') as stream: np.savez_compressed(stream,embeddings=np.asarray(embeds),independent=np.asarray(independent_embeds),source_ids=np.array([r['source_id'] for r in rows]),independent_source_ids=np.array([r['source_id'] for r in rows if r['source_id'] in subset]))
        c.put(dest/(name+'-complete.json'),{'utc':c.now(),'status':'complete','embedding':c.artifact(ep),'sources':64})
    c.put(dest/'result.json',{'utc':c.now(),'status':'complete','sources':64,'methods':['Loudness_DSP','Apollo'],'receipts':all_receipts,'reused_DSP':c.artifact(dest/'Loudness_DSP-complete.json'),'supersedes_failed_run':c.artifact(c.OUT/'second-model-run-recovery1-wrapper-result.json'),'test_scored':False})
    c.record(ctx,'v15_second_model_apollo_recovery1',[dest/'result.json',dest/'Loudness_DSP-complete.json',dest/'Apollo-complete.json'])


if __name__ == '__main__': main()
