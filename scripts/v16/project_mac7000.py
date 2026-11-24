"""Project cached-run costs; never launch inference or score additional audio."""
from common import *
import csv
import statistics


def main():
    phase = 'mac7000-cost-projection'
    ctx = launch(phase, __file__, device='receipt-analysis', parameters=dict(
        projected_clips=7000, clip_seconds=30, new_inference=0, new_scores=0,
        selection=False, inference_extrapolation='same MPS mixed-precision pipeline only'))
    dest = OUT / phase
    dest.mkdir()
    prior = Path('outputs/v15_20261107T234821Z')
    roots = [prior / f'mps-shard-s{i}' for i in (1, 2)]
    results = [p for root in roots for p in root.glob('result-*.json')]
    assert len(results) == 2
    metric_path = prior / 'r2-alt-cpu-metrics/result.json'
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        source_receipts=[artifact(p) for p in results + [metric_path]],
        script=artifact(__file__), waveform_payload_reads=0))
    rows = []
    for root, rp in zip(roots, results):
        run = read(rp)
        assert run['status'] == 'inference_complete_pending_metrics'
        assert run['expected'] == run['completed'] == 237
        spec = read(root / 'spec.json')
        assert spec['identity_sha256'] == run['identity_sha256']
        expected = {r['id'] for r in spec['rows']}
        paths = sorted((root / 'baseline').glob('*/receipt.json'))
        assert {p.parent.name for p in paths} == expected
        pin_by_path = {p['path']: p['sha256'] for p in run['receipts']}
        for p in paths:
            assert sha(p) == pin_by_path[str(p)]
            r = read(p)
            assert r['device'] == 'mps' and r['identity_sha256'] == run['identity_sha256']
            assert r['parameters'] == run['parameters']
            assert r['seconds'] > 0
            rows.append(dict(sample_id=r['id'], source_id=r['source_id'],
                shard=run['shard'], seconds=r['seconds'], receipt=str(p), sha256=sha(p)))
    assert len(rows) == len({r['sample_id'] for r in rows}) == 474
    metrics = read(metric_path)
    assert metrics['status'] == 'complete' and metrics['expected'] == metrics['completed'] == 474
    values = [r['seconds'] for r in rows]
    shard_runs = [read(p) for p in results]
    n, target = len(rows), 7000
    inference_seconds = sum(r['wall_s'] for r in shard_runs)
    metric_seconds = metrics['wall_s']
    result = dict(utc=now(), status='PROJECTION_NOT_A_RUN', observed_clips=n,
        observed_unique_sources=len({r['source_id'] for r in rows}),
        observed_hardware=dict(chip=subprocess.check_output(['sysctl', '-n', 'machdep.cpu.brand_string'],
            text=True).strip(), physical_memory_bytes=int(subprocess.check_output(['sysctl', '-n', 'hw.memsize']))),
        observed_mps_parameters=shard_runs[0]['parameters'],
        observed_loop_seconds=dict(mean=statistics.mean(values), median=statistics.median(values),
            minimum=min(values), maximum=max(values)),
        observed_inference_wall_seconds=inference_seconds, observed_cpu_metrics_wall_seconds=metric_seconds,
        observed_peak_process_rss_bytes=max(r['peak_ram_bytes'] for r in shard_runs),
        process_rss_is_not_total_unified_or_MPS_memory=True,
        projected_clips=target, projected_inference_hours=inference_seconds/n*target/3600,
        projected_cpu_metrics_hours=metric_seconds/n*target/3600,
        projected_serial_inference_and_metrics_hours=(inference_seconds+metric_seconds)/n*target/3600,
        four_pcm16_branches_payload_bytes=target*2*2*(1323000*2+1320960*2),
        sonicmaster_and_vae_float32_array_payload_bytes=target*2*2*4*1320960,
        source_receipts=[artifact(p) for p in results + [metric_path]],
        exclusions=['download', 'new 7000-source inventory/hash validation', 'whole-corpus FAD/statistics',
                    'B1 branches and selection', 'listening', 'thermal/sleep interruptions', 'training'],
        precision_limitation='MPS transformer autocast float16 with float32 VAE/text/position patch; not run1400 float32 T4 parity.',
        new_model_calls=0, new_metric_calls=0, waveform_payload_reads=0, new_gpu_hours=0)
    with (dest / 'observed_clip_timings.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    put(dest / 'result.json', result)
    doc = f'''# Mac scaling estimate for 7,000 checkpoint clips

This is a projection from completed v15 receipts, not a new 7,000-clip run or a
training estimate. It addresses the user's earlier machine-capacity question
and the roadmap's uncompleted full-test reproduction. B1 remains the priority;
no large run or extra GPU allocation is launched by this analysis.

The current machine is an Apple M3 Pro with 36 GiB physical memory. Its existing
MPS pipeline completed **474 clips from 474 sources**, in two consecutive
237-clip shards. Every per-clip receipt hash and cohort identity was checked
against the completion receipts. Inference includes SonicMaster, the VAE
roundtrip, a prompt embedding and local array export. The two shards took
{inference_seconds/60:.2f} minutes total; the average per-clip loop was
{statistics.mean(values):.3f} seconds. The subsequent baseline CPU metric phase
took {metric_seconds/60:.2f} minutes. No waveform was opened for this estimate.

| Projected work on 7,000 similar 30-second clips | Hours |
|---|---:|
| Existing MPS inference pipeline | {result['projected_inference_hours']:.2f} |
| Existing baseline CPU metric phase | {result['projected_cpu_metrics_hours']:.2f} |
| Serial sum of those phases | {result['projected_serial_inference_and_metrics_hours']:.2f} |

The estimate multiplies each observed phase's wall time by 7000/474. It is a
capacity planning number, not a confidence interval or a guaranteed completion
time. It excludes downloads, new inventory verification, full-corpus
distributional statistics, additional B1 branches, selection and interruptions.
Different prompts, concurrent work, cooling or power management may change it.
The inference log's maximum process RSS was
{result['observed_peak_process_rss_bytes']/2**30:.2f} GiB; this is **not** the total
unified-memory/MPS allocation and does not justify increasing the batch size.

Four PCM16 audio branches at the observed supports require about
{result['four_pcm16_branches_payload_bytes']/2**30:.2f} GiB of sample payload
without deduplicating clean audio. Keeping only S/V as the existing float32 NumPy
arrays instead takes about
{result['sonicmaster_and_vae_float32_array_payload_bytes']/2**30:.2f} GiB, before
inputs, references, models, headers and other outputs. These are alternative
storage descriptions, not two allocations to add automatically. Full B1 float
retention is substantially larger and needs its own capacity plan.

**Conclusion within the measured scope:** the machine has demonstrated that it
can process this checkpoint configuration clip by clip. Scaling the same code
to 7,000 is mainly a runtime/storage question, with roughly 19 hours inference
and 30 hours for inference plus the existing baseline metric phase under the
observed throughput. This does not mean 7,000 clips have been run, that training
from scratch is feasible, or that the official GPU experiment is reproduced
exactly. The Mac flow uses float16 autocast, while VAE/text/positional operations
use float32; run1400 uses float32 T4. Preserve the device/precision deviation.

Evidence: `{dest}/result.json` and `observed_clip_timings.csv`; source receipts are
pinned in the intent and result. All quantities above are measured historical
phases or explicitly labelled arithmetic projections.
'''
    (DOCS / 'MAC_7000_CAPACITY.md').write_text(doc)
    record(ctx, 'v16_mac7000_cost_projection',
        [dest / 'intent.json', dest / 'result.json', dest / 'observed_clip_timings.csv',
         DOCS / 'MAC_7000_CAPACITY.md'], status=result['status'], split='existing_receipts_only')
    print(json.dumps({k: result[k] for k in ('status', 'observed_clips', 'projected_inference_hours',
        'projected_cpu_metrics_hours', 'projected_serial_inference_and_metrics_hours', 'new_gpu_hours')}))


if __name__ == '__main__':
    main()
