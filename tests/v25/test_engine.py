"""Run on Kaggle only: structural fixtures with known sample support."""
import unittest
import torch
from core import chunk_starts, stitch_chunks, fit_length, CHUNK, STRIDE


class EngineStructureTest(unittest.TestCase):
    def test_chunk_counts_and_shortfall(self):
        self.assertEqual(chunk_starts(CHUNK, False), [0, STRIDE])
        self.assertEqual(chunk_starts(CHUNK, True), [0])
        self.assertEqual(len(chunk_starts(70*44100, False)), 4)
        self.assertEqual(len(chunk_starts(70*44100, True)), 3)
        decoded = torch.ones(1, 2, 1320960)
        final = fit_length(decoded, CHUNK)
        self.assertEqual(CHUNK-decoded.shape[-1], 2040)
        self.assertEqual(final.shape[-1], CHUNK)
        self.assertTrue(torch.equal(final[..., -2040:], torch.zeros(1,2,2040)))

    def test_position_correct_crossfade(self):
        length = CHUNK
        starts = [0, STRIDE]
        raw_n = 1320960
        chunks = [(torch.arange(raw_n, dtype=torch.float32)+s)[None,None].repeat(1,2,1)/length for s in starts]
        actual = stitch_chunks(chunks, starts, length, 'fix')
        expected = torch.arange(length, dtype=torch.float32)[None,None].repeat(1,2,1)/length
        self.assertLess(float((actual-expected).abs().max()), 2e-7)
        legacy = stitch_chunks(chunks, starts, length, 'official')
        self.assertEqual(legacy.shape[-1], 2200920)
        self.assertGreater(float((legacy[..., :length]-expected).abs().max()), .001)


if __name__ == '__main__':
    unittest.main()
