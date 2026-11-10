"""Planted main/interaction effects and source-support refusal checks."""
import unittest
from g3_design import grid, sources_for_rung, finite_grid_fanova


def observations(response):
    rows = []
    for c in grid():
        x = (c['steps']-40)/20
        y = {.05: -1, .1: 0, .2: 1}[c['loudness_weight']]
        rows.append(dict(config=c,official_split='train',rung=0,
            sources=list('abcdef'),source_mean_ssim=response(x,y)))
    return rows


class Design(unittest.TestCase):
    def test_additive_main_effect(self):
        result = finite_grid_fanova(observations(lambda x,y: .5+.02*x))
        parts = {tuple(r['knobs']):r['fraction'] for r in result['components']}
        self.assertAlmostEqual(parts[('steps',)], 1)
        self.assertAlmostEqual(sum(v for k,v in parts.items() if k != ('steps',)), 0)

    def test_pure_interaction(self):
        result = finite_grid_fanova(observations(lambda x,y: .5+.02*x*y))
        parts = {tuple(r['knobs']):r['fraction'] for r in result['components']}
        self.assertAlmostEqual(parts[('steps','loudness_weight')], 1)
        self.assertAlmostEqual(parts[('steps',)], 0)

    def test_no_variance_and_invalid_support(self):
        rows = observations(lambda x,y: .5)
        self.assertEqual(finite_grid_fanova(rows)['status'], 'CONSTANT_RESPONSE')
        rows[-1]['sources'][-1] = 'g'
        with self.assertRaises(AssertionError): finite_grid_fanova(rows)
        with self.assertRaises(AssertionError): finite_grid_fanova(rows[:-1])

    def test_nested_fixed_sources(self):
        sources = [str(i) for i in range(24)]
        rungs = [sources_for_rung(sources, r) for r in range(3)]
        self.assertEqual([len(r) for r in rungs], [6,12,24])
        self.assertEqual(rungs[0], rungs[1][:6])
        self.assertEqual(rungs[1], rungs[2][:12])
        self.assertEqual(rungs[2], sources_for_rung(list(reversed(sources)), 2))


if __name__ == '__main__': unittest.main()
