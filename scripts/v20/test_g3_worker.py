"""Planted halving boundaries and source weighting; no research audio."""
import unittest
from g3_design import grid
from g3_worker import candidates, rank_survivors, source_mean, feasibility, config_id


def summaries(values):
    return [dict(config=grid()[i], config_index=i, config_id=config_id(grid()[i]),
            source_mean_ssim=value, source_mean_pq=7.+i/10,
            feasibility=dict(passed=True)) for i, value in enumerate(values)]


class Halving(unittest.TestCase):
    def test_boundary_ties_stay_alive(self):
        rows = summaries([.9, .8, .8, .7])
        alive = candidates(rows, 2)
        self.assertEqual([r['config_index'] for r in alive], [0, 1, 2])
        self.assertEqual([r['config_index'] for r in rank_survivors(alive, 2)], [0, 2])

    def test_failed_fit_cannot_win(self):
        rows = summaries([.99, .8, .7]); rows[0]['feasibility']['passed'] = False
        self.assertEqual(candidates(rows, 1)[0]['config_index'], 1)
        for r in rows: r['feasibility']['passed'] = False
        self.assertEqual(candidates(rows, 1), [])

    def test_primary_rank_precedes_pq(self):
        rows = summaries([.8, .81]); rows[0]['source_mean_pq'] = 10
        self.assertEqual(rank_survivors(rows, 1)[0]['config_index'], 1)
        self.assertEqual(len({config_id(c) for c in grid()}), 27)

    def test_equal_complete_sources_and_feasibility(self):
        rows = [dict(source_id=source, scores={'M1':{'ssim':value}},
                    fit=dict(fitted=True, converged=True, seconds=1))
                for source, value in [('a', .2), ('b', .8)] for _ in range(7)]
        self.assertAlmostEqual(source_mean(rows, 'ssim'), .5)
        self.assertTrue(feasibility(rows)['passed'])
        with self.assertRaises(AssertionError): source_mean(rows[:-1], 'ssim')
        rows[0]['fit']['seconds'] = 61
        self.assertFalse(feasibility(rows)['passed'])


if __name__ == '__main__': unittest.main()
