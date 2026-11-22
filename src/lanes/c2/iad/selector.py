"""One fresh, serial H-C1 input-separator trial under the C4 timing convention."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import numpy as np
import soundfile as sf

from .data import file_hash
from .ext_render import CHECKPOINT, FRAMES, RATE, canonical_hash, checked_file, compare_float, native_audio, predicted_chunks
from .nct_contract import SUPPORT


def seconds(start):
    return (perf_counter_ns() - start) / 1e9


def atomic_json(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))
    temp.replace(path)


def timed(sync, fn, *args):
    sync()
    start = perf_counter_ns()
    try:
        value = fn(*args)
    finally:
        sync()
    return value, seconds(start)


def precision():
    import torch
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.benchmark = False


def make_decoder(checkpoint, vae):
    import torch
    from .render import load_render_checkpoint, render_waveform
    from .round2 import type_vector
    from .vendor.fullsong_chunking import make_vae_native_geometry
    model, recipe, step = load_render_checkpoint(checkpoint, CHECKPOINT, vae, "cuda:0")
    if (step != 2000 or recipe["latent_source"] != "sonic" or model.no_x or model.hop != 2048
            or (model.prompt_mode,model.vocal_mode) != ("labels","stem")):
        raise ValueError("Expected the frozen full H-C1 checkpoint")
    model.requires_grad_(False).eval()
    geometry = make_vae_native_geometry(model.hop,645,RATE)
    @torch.inference_mode()
    def decode(x, z, types, vocal):
        degraded = torch.from_numpy(np.ascontiguousarray(x.T)).to("cuda:0")
        stem = torch.as_tensor(vocal)[None].to("cuda:0")
        if stem.shape != (1,2,len(x)) or not torch.isfinite(stem).all():
            raise ValueError("Input separator returned invalid native stem")
        extras = {"vocal":stem,"labels":type_vector(types,"cuda:0")}
        return render_waveform(model,degraded,degraded,geometry,[0.5],
                               latent_chunks=torch.from_numpy(z),conditioning=extras)[0.5][0]
    return decode


def make_separator(arm, assets, code):
    import torch
    if arm == "htdemucs":
        from .round2 import VocalCache
        cache = VocalCache("cuda:0")
        def produce(x):
            return cache.extract(torch.from_numpy(np.ascontiguousarray(x.T)))
        settings = dict(model=arm,overlap=0.25,split=True,shifts=0,tta=False,
                        normalization="frozen H-C1 mono mean/std",sources=list(cache.model.sources),
                        segment_seconds=[float(m.segment) for m in cache.model.models])
    else:
        from separator_adapters import Separator
        native = Separator(arm,assets,code,device="cuda:0")
        def produce(x):
            return native(np.ascontiguousarray(x.T))[0]
        settings = dict(native.settings)
    # The v29 constructor sets global TF32 flags. Restore the frozen H-C1 precision for every arm.
    precision()
    settings.update(tf32=True,tf32_cudnn=True,dtype="float32",amp=False,device="cuda:0",batch_size=1)
    return produce, settings


def read_inputs(roots,row):
    xp = checked_file(roots,row["x"])
    zp = checked_file(roots,row["z_hat"])
    x = native_audio(xp,pcm_hash=row["x"].get("pcm_float32_sha256"))
    z = predicted_chunks(zp)
    return x,z,row["x"].get("sha256") or file_hash(xp),row["z_hat"].get("sha256") or file_hash(zp)


def export_audio(path, wave):
    path.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged=Path(tmp)/"mix.wav"
        sf.write(staged,wave,RATE,subtype="FLOAT")
        actual=native_audio(staged,require_float=True)
        if not np.array_equal(actual,wave):
            raise ValueError("FLOAT export changed the decoder output")
        digest=file_hash(staged)
        staged.replace(path)
    return digest


def restore(roots, previous, relative, signature, key, arm):
    if previous is None:
        return None
    path=previous/relative/"row.json"
    if not path.is_file():
        return None
    rec=json.loads(path.read_text())
    if (rec.get("status")!="READY" or rec.get("input_identity")!=signature
            or (rec.get("row_id"),rec.get("arm"))!=(key,arm)):
        return None
    checked_file(roots,rec["audio"])
    return dict(rec,reused=True)


def evaluate_row(spec, roots, output, previous, row, model_name, separator, decoder, sync):
    arm = spec["arm_names"][model_name]
    rel = Path("items")/row["row_id"]/model_name
    result = dict(row_id=row["row_id"],source_id=row["source_id"],arm=arm,separator=model_name,
                  checkpoint_sha256=CHECKPOINT,weight_sha256=spec["weights"][model_name],
                  w=0.5,split=spec["split"],types=row["types"],prompt=row["prompt"],reused=False,
                  audio=None,measurement_ref=spec["kernel_ref"],measurement_version=1)
    result.update({k:row[k] for k in ("native_x","clip_start","clip_end","metadata_row_sha256") if k in row})
    tick=perf_counter_ns()
    stage="read"
    try:
        (x,z,x_sha,z_sha), result["read_s"] = timed(sync,read_inputs,roots,row)
        signature=canonical_hash([spec["system"],spec["design_commit"],spec["roster_sha256"],spec["split"],
                                  row["source_id"],row["row_id"],row["prompt"],row["types"],x_sha,z_sha,
                                  arm,spec["weights"][model_name]])
        result.update(input_identity=signature,x=row["x"],latent=row["z_hat"],x_sha256=x_sha,latent_sha256=z_sha)
        try:
            old = restore(roots,previous,rel,signature,row["row_id"],arm)
        except (KeyError,OSError,ValueError) as exc:
            result["prior_output_rejected"] = repr(exc)
            old = None
        if old:
            old["reuse_check_s"]=seconds(tick)
            atomic_json(output/rel/"row.json",old)
            return old
        stage="separator"
        stem, result["separator_s"] = timed(sync,separator,x)
        stage="decoder"
        wave, result["decoder_s"] = timed(sync,decoder,x,z,row["types"],stem)
        stage="export"
        digest,result["write_readback_s"] = timed(sync,export_audio,output/rel/"mix.wav",wave)
        result.update(status="READY",reason="",frames=len(wave),channels=2,sample_rate=RATE,export="FLOAT",
                      score_support=SUPPORT,inference_s=result["separator_s"]+result["decoder_s"],
                      audio=dict(ref=spec["kernel_ref"],version=1,path=f"{spec.get('output_name','selector')}/{rel}/mix.wav",sha256=digest))
        result["row_wall_s"]=seconds(tick)
    except Exception as exc:
        result.update(status="ERROR",reason=repr(exc),failed_stage=stage,audio=None,row_wall_s=seconds(tick))
    atomic_json(output/rel/"row.json",result)
    return result


def arm_trial(spec, cfg, arm, out):
    import torch
    if torch.cuda.device_count()!=1 or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("C4 timing requires one active T4 visible per child process")
    roots={ref:Path(path) for ref,path in cfg["roots"].items()}
    previous=roots[spec["resume_ref"]]/spec.get("output_name","selector") if spec.get("resume_ref") else None
    sync=lambda: torch.cuda.synchronize(0)
    precision()
    torch.manual_seed(20261118)
    # CUDA context creation and interpreter startup precede the explicit model-loading boundary.
    sync()
    begin=perf_counter_ns()
    decoder, decoder_load=timed(sync,make_decoder,cfg["checkpoint"],cfg["vae"])
    (produce, settings), sep_load=timed(sync,make_separator,arm,cfg["assets"],cfg["code"])
    rows=[]
    for row in spec["rows"]:
        rec=evaluate_row(spec,roots,out,previous,row,arm,produce,decoder,sync)
        rows.append(rec)
        print("SELECTOR_ROW",arm,row["row_id"],rec["status"],flush=True)
    sync()
    post=seconds(begin)
    # The development comparison is outside the timing boundary for every arm.
    if spec["split"] == "DEV_FIT" and arm == "htdemucs":
        for row, rec in zip(spec["rows"],rows):
            if rec["status"] == "READY":
                wav = out / "items" / row["row_id"] / arm / "mix.wav"
                if rec["reused"]:
                    wav = checked_file(roots,rec["audio"])
                rec["dev_parity"] = compare_float(native_audio(wav,require_float=True),
                    native_audio(checked_file(roots,row["hc1_reference"]),require_float=True))
                atomic_json(out/"items"/row["row_id"]/arm/"row.json",rec)
    ready=[r for r in rows if r["status"]=="READY"]
    fresh=[r for r in ready if not r["reused"]]
    measured=sum(r["frames"]/RATE for r in fresh)
    tracks=Counter(r["source_id"] for r in ready)
    summary=dict(model=arm,arm=spec["arm_names"][arm],settings=settings,
                 gpu=torch.cuda.get_device_name(0),torch=torch.__version__,cuda=torch.version.cuda,
                 allocated_gpus=cfg["allocated_gpus"],used_gpus=1,warmup_calls=0,weight_sha256=spec["weights"][arm],
                 decoder_load_s=decoder_load,separator_load_s=sep_load,post_pr5_wall_s=post,
                 unique_ready=len(ready),n_attempted=len(rows),n_reused=len(ready)-len(fresh),n_failed=len(rows)-len(ready),
                 native_audio_s=sum(r["frames"]/RATE for r in ready),new_native_audio_s=measured,
                 post_pr5_s_per_new_audio_s=post/measured if measured else None,
                 directly_measured_full_pipeline_s=None,reconstructed_full_pipeline_s=None,
                 pr5_time_reason="PR5 is precomputed by C3. Its matching timed stage must be joined separately.",
                 tracks_with_seven_variants=sum(n==7 for n in tracks.values()),rows=rows)
    atomic_json(out/"arms"/(arm+".json"),summary)


if __name__ == "__main__":
    import sys
    spec=json.loads(Path(sys.argv[1]).read_text())
    cfg=json.loads(Path(sys.argv[2]).read_text())
    out=Path.cwd()/spec.get("output_name","selector")
    child_start=perf_counter_ns()
    try:
        arm_trial(spec,cfg,sys.argv[3],out)
    except Exception as error:
        atomic_json(out/"arms"/(sys.argv[3]+".error.json"),{"error":repr(error),"failed_child_wall_s":seconds(child_start)})
        raise
