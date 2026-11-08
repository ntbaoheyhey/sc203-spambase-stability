"""Bounded renderer integration on two existing generated signals; no scoring."""
from common import *
import copy
import resource
from unittest.mock import patch
import numpy as np
import soundfile as sf
from b1_streaming_render import StreamingFixedRender
from b1_analysis_contract import BRANCHES
from b1_score_cache import hash_value
from lossless_float_archive import decode_verified
from lossless_dyadic_archive import DYADIC_BRANCHES,decode_dyadic,write_dyadic


def main():
    ctx=launch('b1-streaming-render-controls-v3',__file__,parameters=dict(
        seed=20261108,official_audio_read=False,new_metric_calls=0,new_gpu_hours=0,
        purpose='Per-sample input IO, bit-exact archive/export and durable resume'))
    dest=OUT/'b1-streaming-render-controls-v3';dest.mkdir()
    local=OUT/'local-only/b1-streaming-render-controls-v3';local.mkdir()
    fixture=read(OUT/'b1-file-execution-controls/fixture.json')
    prior=read(OUT/'b1-fixed-file-controls-repair1/tables.json')
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_streaming_render.py'),
        fixture=artifact(OUT/'b1-file-execution-controls/fixture.json'),
        prior=artifact(OUT/'b1-fixed-file-controls-repair1/tables.json')))
    manifest=[]
    for row in fixture['rows']:
        sid=row['sample_id']
        audio={}
        for branch,letter in [('input','X'),('vae','V'),('sonicmaster','S'),('clean','C')]:
            path=Path(fixture['paths'][sid][letter])
            assert sha(path)==fixture['input_pins'][sid][letter]
            audio[branch]=dict(path=str(path),sha256=sha(path),original_frames=sf.info(path).frames)
        manifest.append(dict(sample_id=sid,source_id=row['source_id'],scope='synthetic',
            group='Single',attributes=row['attributes'],audio=audio))
    checks=[];engine=None;reports=[]
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def reject(name,call):
        try:call();ok=False
        except (ValueError,RuntimeError,FileExistsError,BlockingIOError):ok=True
        check(name,ok)
    try:
        real=read(OUT/'official-execution-preflight-v2/test_manifest.json')['rows']
        reject('official_gates_reject_before_waveform_read',lambda:StreamingFixedRender(
            local/'never-official',manifest=real,support_frames=1320960,scope='official_test'))
        check('official_failure_creates_no_directory',not (local/'never-official').exists())
        kwargs=dict(manifest=manifest,support_frames=131072,scope='synthetic')
        engine=StreamingFixedRender(local/'execution',**kwargs)
        check('constructor_does_not_scan_waveform_payloads',engine.audio_reads==engine.bytes_hashed==0)
        reject('competing_writer_refused',lambda:StreamingFixedRender(local/'execution',**kwargs))
        first=manifest[0]['sample_id'];other_paths={v['path'] for v in manifest[1]['audio'].values()}
        original_sha=sha
        touched=[]
        def tracked_sha(path):
            touched.append(str(path))
            return original_sha(path)
        with patch('b1_streaming_render.sha',tracked_sha):
            first_report=engine.sample(first)
        reports.append(first_report)
        check('sample_never_hashes_other_source_payload',not other_paths.intersection(touched))
        check('sample_reads_four_sources_once',engine.audio_reads==4)
        check('sample_hashes_only_four_inputs_twice',engine.bytes_hashed==2*sum(
            Path(v['path']).stat().st_size for v in manifest[0]['audio'].values()))
        check('sample_renders_only_six_new_branches',engine.renders==6)
        second_report=engine.sample(manifest[1]['sample_id']);reports.append(second_report)
        for report in reports:
            sid=report['sample_id']
            check('complete_branch_set_'+sid,set(report['branches'])==set(BRANCHES)|{'clean'})
            for branch in BRANCHES:
                actual=report['branches'][branch]
                pin=next(r['render'] for r in prior['receipts'] if r['sample_id']==sid and r['branch']==branch)
                assert artifact(pin['path'])==pin
                old=read(pin['path'])
                check('PCM_matches_previous_'+sid+'_'+branch,actual['audio']['sha256']==old['audio']['sha256'])
                if branch in ('input','vae','sonicmaster'):
                    check('baseline_bytes_reused_'+sid+'_'+branch,actual['baseline_reused'])
                else:
                    fp=read(actual['float_receipt']['path'])
                    decoder=decode_dyadic if branch in DYADIC_BRANCHES else decode_verified
                    restored=decoder(fp['archive']['path'],fp)
                    previous=np.load(old['float_audio']['path'],allow_pickle=False)
                    check('exact_preclamp_bits_'+sid+'_'+branch,restored.tobytes()==previous.tobytes())
        tiny=np.zeros((2048,2),dtype=np.float64);tiny[0,0]=0.1
        reject('lossy_value_refused',lambda:write_dyadic(local/'never-lossy',tiny,branch='blend_0p5'))
        reject('B1_never_downcast',lambda:write_dyadic(local/'never-B1',np.zeros_like(tiny),branch='B1-0'))
        reject('alpha_0p1_never_downcast',lambda:write_dyadic(local/'never-alpha',np.zeros_like(tiny),branch='blend_alpha_0p1'))
        check('two_sources_twelve_new_renders',engine.renders==12 and engine.audio_reads==8)
        engine.close();engine=StreamingFixedRender(local/'execution',**kwargs)
        resumed=[engine.sample(r['sample_id']) for r in manifest]
        check('durable_receipts_resume_exactly',resumed==reports)
        check('resume_no_transform',engine.renders==0)
        changed=copy.deepcopy(manifest);changed[0]['audio']['input']['sha256']='0'*64
        engine.close()
        reject('binding_change_refused',lambda:StreamingFixedRender(local/'execution',
            manifest=changed,support_frames=131072,scope='synthetic'))
        engine=StreamingFixedRender(local/'execution',**kwargs)
        # Dedicated generated copy exercises input corruption without touching the prior fixture.
        bad=local/'bad.wav';bad.write_bytes(Path(manifest[0]['audio']['input']['path']).read_bytes())
        desc=dict(manifest[0]['audio']['input'],path=str(bad))
        raw=bytearray(bad.read_bytes());raw[-1]^=1;bad.write_bytes(raw)
        reject('corrupted_input_refused_before_decode',lambda:engine.load(desc))
        fp=read(reports[0]['branches']['B1-0']['float_receipt']['path'])
        archive=Path(fp['archive']['path']);raw=archive.read_bytes()
        try:
            archive.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
            reject('corrupted_resume_archive_refused',lambda:engine.sample(first))
        finally:archive.write_bytes(raw)
        # Shorter common support verifies unique-reference reuse, without a new transform.
        prefix=StreamingFixedRender(local/'prefix',manifest=manifest,support_frames=130560,scope='synthetic')
        try:
            desc=manifest[0]['audio']['clean'];wave=prefix.load(desc)
            r1=prefix.reference(desc,wave);r2=prefix.reference(desc,wave)
            emitted,sr=sf.read(r1['audio']['path'],dtype='float64',always_2d=True)
            check('trimmed_reference_exact_prefix',sr==44100 and emitted.shape==(130560,2)
                and emitted.tobytes()==wave.tobytes() and not r1['baseline_reused'])
            check('shared_reference_resumes_without_copy',r1==r2)
        finally:prefix.close()
        capped=StreamingFixedRender(local/'capacity',**kwargs)
        try:
            from collections import namedtuple
            usage=namedtuple('usage','total used free')(100,99,1)
            with patch('b1_streaming_render.shutil.disk_usage',return_value=usage):
                reject('capacity_failure_before_transform',lambda:capped.sample(first))
            check('capacity_failure_no_transform_or_partial_branch',capped.renders==0 and
                not list((local/'capacity/renders').iterdir()))
        finally:capped.close()
        # Intent ambiguity must not transform again or silently replace a branch.
        ambiguous=StreamingFixedRender(local/'ambiguous',**kwargs)
        try:
            b=reports[0]['branches']['blend_0p5'];where=ambiguous.directory/'renders'/hash_value(b['specification'])
            where.mkdir(parents=True);put(where/'intent.json',dict(simulated_interruption=True))
            reject('unresolved_intent_refuses_automatic_retry',lambda:ambiguous.sample(first))
            check('ambiguous_branch_not_recomputed',ambiguous.renders==0 and not (where/'result.json').exists())
        finally:ambiguous.close()
        result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
            scope='Two previously generated signals only; no scientific outcome',
            new_official_waveform_reads=0,new_metric_calls=0,new_gpu_hours=0,
            reference_support_frames=131072,peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            full_music_capacity_verified=False,original_gates_unchanged=True)
        put(dest/'records.json',reports)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',checks=checks,error_type=type(exc).__name__,
            error=redact(str(exc)),new_official_waveform_reads=0,new_metric_calls=0,new_gpu_hours=0)
    finally:
        if engine:engine.close()
    put(dest/'result.json',result)
    record(ctx,'v16_b1_streaming_render_controls_v3',sorted(dest.glob('*.json')),
        status=result['status'],split='generated_synthetic_audio')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
