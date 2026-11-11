"""Synthetic receipt-corruption contracts; execute only inside Kaggle."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from f0_score_receipt_audit_v23 import audit_owner, key, pin, sha


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + '\n')


class ReceiptAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.scored = self.root / 'dft-f0-scored'
        self.spec = dict(arm='DFT', rows=[dict(id='s_deg1', source_id='s', specifics=['eq'])],
                         visqol=dict(source_commit='fixture', binary_sha256='b' * 64))
        self.binding = '1' * 64
        row = dict(sample_id='s_deg1', source_id='s', attributes=['eq'], clean_sha256='c' * 64,
                   render_pairing=dict(sample_id='s_deg1'), scores=dict(dft=dict(ssim=0.6, visqol=4.0)))
        render = dict(sample_id='s_deg1', source_id='s', attributes=['eq'], clean_sha256='c' * 64,
                      pairing=row['render_pairing'], waves=dict(dft=dict(sha256='d' * 64)))
        render_path = self.root / 'original-render/result.json'
        write(render_path, dict(rows=[render]))
        self.spec['render_owners'] = [dict(result=dict(path='original-render/result.json', sha256=sha(render_path)))]
        result = dict(status='COMPLETE_DFT_F0_ORACLE_DEV', official_split='train', role='fgd-dev',
                      selection=False, fresh_test_accessed=False, clean_metric_calls=0,
                      new_inference_calls=0, training_steps=0, samples=1, sources=1,
                      metric_binding=self.binding, rows=[row])
        lock = dict(metric_binding=self.binding)
        for field, name in [('manifest_sha256', 'manifest'), ('checkpoint_sha256', 'checkpoint'),
                            ('evaluation_spec_sha256', 'evaluation_spec'), ('sigma_receipt_sha256', 'sigma_receipt'),
                            ('phase_r_analysis_sha256', 'phase_r_analysis')]:
            self.spec[name] = dict(sha256='a' * 64)
            result[field] = lock[field] = 'a' * 64
        cheap = dict(audio='d' * 64, clean='c' * 64, attributes=['eq'], kind='cheap', runtime=self.binding)
        vi = dict(audio='d' * 64, reference='c' * 64, metric='ViSQOLAudio-3.3.3',
                  build=self.spec['visqol'], runtime=self.binding, sample_rate=48000,
                  resample='soxr_hq', mixdown='stereo mean', transport='PCM16 clamped',
                  support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean')
        self.seals = {}
        for namespace, request, value in [('metrics', cheap, dict(ssim=0.6, kl=0.1)),
                                           ('visqol-metrics', vi, dict(value=4.0))]:
            folder = self.root / namespace / key(request)
            write(folder / 'intent.json', request)
            write(folder / 'result.json', dict(request=request, value=value))
            write(folder / 'complete.json', dict(result_sha256=sha(folder / 'result.json')))
            self.seals[namespace + '/' + key(request)] = sha(folder / 'result.json')
        audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
                     sealed_requests=2, imported_requests=0, new_requests=2, new_request_results=self.seals)
        write(self.scored / 'metric-audit.json', audit)
        result['metric_audit_sha256'] = sha(self.scored / 'metric-audit.json')
        write(self.scored / 'result.json', result)
        write(self.scored / 'run-lock.json', lock)
        write(self.scored / 's_deg1/result.json', row)

    def test_original_seals_read_only(self):
        before = {str(p): (sha(p), p.stat().st_mtime_ns) for p in self.root.rglob('*') if p.is_file()}
        summary, collection, extras = audit_owner(self.root, self.spec)
        self.assertEqual(summary['status'], 'PASS_ORIGINAL_F0_SCORE_RECEIPTS')
        self.assertEqual(len(collection['files']), 9)
        self.assertEqual(len(extras), 1)
        self.assertEqual(before, {str(p): (sha(p), p.stat().st_mtime_ns) for p in self.root.rglob('*') if p.is_file()})

    def test_reject_changed_seal(self):
        path = self.root / next(iter(self.seals)) / 'complete.json'
        write(path, dict(result_sha256='0' * 64))
        with self.assertRaises(AssertionError):
            audit_owner(self.root, self.spec)

    def test_reject_unsealed_request(self):
        write(self.root / 'metrics' / ('f' * 64) / 'intent.json', dict(unsealed=True))
        with self.assertRaises(AssertionError):
            audit_owner(self.root, self.spec)

    def test_reject_changed_row_even_if_summaries_agree(self):
        path = self.scored / 'result.json'
        result = json.loads(path.read_text())
        result['rows'][0]['scores']['dft']['ssim'] = 0.7
        write(path, result)
        write(self.scored / 's_deg1/result.json', result['rows'][0])
        with self.assertRaises(AssertionError):
            audit_owner(self.root, self.spec)

    def test_reject_wrong_render(self):
        spec = copy.deepcopy(self.spec)
        spec['render_owners'][0]['result']['sha256'] = '0' * 64
        with self.assertRaises(AssertionError):
            audit_owner(self.root, spec)

    def test_reject_changed_checkpoint(self):
        spec = copy.deepcopy(self.spec)
        spec['checkpoint']['sha256'] = '0' * 64
        with self.assertRaises(AssertionError):
            audit_owner(self.root, spec)

    def test_reject_summary_pin_change(self):
        with self.assertRaises(AssertionError):
            audit_owner(self.root, self.spec, dict(result=dict(sha256='0' * 64)))
