import unittest
import torch
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('v25_tracer',Path(__file__).with_name('trace.py'))
tracer=importlib.util.module_from_spec(spec);spec.loader.exec_module(tracer)


class TracerTests(unittest.TestCase):
    def test_support_counts(self):
        for seconds,count in [(30,2),(70,4)]:
            result=tracer.structure(seconds*44100)
            self.assertEqual(result['n_chunks'],count)
            self.assertEqual(result['shortfall_per_chunk'],2040)

    def test_nonfinite_and_clipping(self):
        result=tracer.stats(torch.tensor([[-2.,0.,1.,float('nan')]]),'waveform')
        self.assertEqual(result['nan_count'],1);self.assertEqual(result['clamp_hits'],2)
        self.assertEqual(result['over_range'],1);self.assertEqual(result['frames'],4)

    def test_diff_missing_stage(self):
        self.assertEqual(len(tracer.diff({'trace':[{'stage':'a','frames':10}]},{'trace':[]})),1)


if __name__=='__main__':unittest.main()
