"""Synthetic K7b invariants. Execute on Kaggle, without audio or model weights."""
from pathlib import Path
import ast
import unittest
from k7_latent_adapter import frame_plan, project_paths, generator_source, exchange_steps


class LatentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        import torch
        torch.set_num_threads(2)

    def test_locked_proxy_geometry_has_four_full_windows(self):
        plan = frame_plan(3969000)
        self.assertEqual(plan['starts'], [0, 430, 860, 1293])
        self.assertEqual(plan['padded_samples'], 3969024)
        self.assertEqual(plan['sample_starts'], [0, 880640, 1761280, 2648064])

    def test_terminal_plan_covers_short_and_exact_lengths(self):
        self.assertEqual(frame_plan(645*2048)['starts'], [0])
        self.assertEqual(frame_plan(1075*2048)['starts'], [0, 430])
        for n in [1, 646, 700, 1000, 1290, 1300, 1938, 2200]:
            plan = frame_plan(n*2048)
            self.assertEqual(plan['starts'][0], 0)
            self.assertEqual(plan['starts'][-1]+645, plan['total'])
            self.assertTrue(all(b <= a+645 for a, b in zip(plan['starts'], plan['starts'][1:])))

    def test_constant_projection_preserves_amplitude_and_endpoints(self):
        import torch
        paths = [torch.full((1, 7, 2), 3.25) for _ in range(3)]
        out = project_paths(paths, [0, 4, 8], 15)
        self.assertTrue(all(torch.equal(p, paths[0]) for p in out))

    def test_two_proposals_match_known_weighted_overlap(self):
        import torch
        a = torch.zeros(1, 5, 1); b = torch.full_like(a, 2.)
        out = project_paths([a, b], [0, 2], 7)
        self.assertTrue(torch.equal(out[0].flatten(), torch.tensor([0., 0., 0., 1., 2.])))
        self.assertTrue(torch.equal(out[0][:, 2:], out[1][:, :3]))
        self.assertEqual(float(out[1][0, -1, 0]), 2.)

    def test_projection_rejects_missing_support_and_nonfinite(self):
        import torch
        a = torch.zeros(1, 5, 1)
        with self.assertRaises(AssertionError): project_paths([a, a], [0, 6], 11)
        bad = a.clone(); bad[0, 2, 0] = float('nan')
        with self.assertRaises(AssertionError): project_paths([a, bad], [0, 2], 7)

    def paths(self, initials, steps=3, fail_at=None):
        import torch
        calls = []; received = []; closed = []
        def flow(initial, index):
            x = initial.clone()
            try:
                for step in range(steps):
                    if fail_at == (index, step): raise RuntimeError('injected fixture failure')
                    calls.append((index, step))
                    # Depends on the entire local context; paths can disagree in overlap.
                    proposal = x + 0.125*(x.square()+index+1)
                    x = yield proposal
                    received.append((index, step, x.clone()))
                return x
            finally:
                closed.append(index)
        return [flow(x, i) for i, x in enumerate(initials)], calls, received, closed

    def test_no_fusion_is_exactly_independent_euler(self):
        import torch
        initial = [torch.arange(5).float()[None, :, None]/10 for _ in range(2)]
        generators, calls, _, closed = self.paths(initial)
        observed = exchange_steps(generators, [0, 2], 7, 3, False)
        expected = []
        for index, x in enumerate(initial):
            x = x.clone()
            for _ in range(3): x = x + 0.125*(x.square()+index+1)
            expected.append(x)
        self.assertTrue(all(torch.equal(a, b) for a, b in zip(observed, expected)))
        self.assertEqual(len(calls), 6)
        self.assertEqual(sorted(closed), [0, 1])

    def test_fusion_synchronizes_every_step_including_final(self):
        import torch
        initial = [torch.zeros(1, 5, 1) for _ in range(2)]
        generators, calls, received, _ = self.paths(initial)
        final = exchange_steps(generators, [0, 2], 7, 3, True)
        for step in range(3):
            states = {i: x for i, t, x in received if t == step}
            self.assertTrue(torch.equal(states[0][:, 2:], states[1][:, :3]))
        self.assertTrue(torch.equal(final[0][:, 2:], final[1][:, :3]))
        self.assertEqual(len(calls), 6)

    def test_single_window_fusion_equals_no_fusion(self):
        import torch
        initial = [torch.arange(5).float()[None, :, None]/10]
        a = exchange_steps(self.paths(initial)[0], [0], 5, 3, False)
        b = exchange_steps(self.paths(initial)[0], [0], 5, 3, True)
        self.assertTrue(torch.equal(a[0], b[0]))

    def test_failure_closes_all_started_generators(self):
        import torch
        initial = [torch.zeros(1, 5, 1) for _ in range(2)]
        generators, _, _, closed = self.paths(initial, fail_at=(1, 1))
        with self.assertRaises(RuntimeError): exchange_steps(generators, [0, 2], 7, 3, True)
        self.assertEqual(sorted(closed), [0, 1])

    def test_pinned_source_changes_only_euler_exchange(self):
        import textwrap
        original = Path('official_model_source.txt').read_text()
        node = next(n for n in ast.walk(ast.parse(original))
                    if isinstance(n, ast.FunctionDef) and n.name == 'inference_flow')
        method = textwrap.dedent('\n'.join(original.splitlines()[node.lineno-1:node.end_lineno])+'\n')
        adapted = generator_source(original)
        restored = adapted.replace('latents = yield (latents + dt * velo_pred) # K7b state exchange',
                                   'latents = latents + dt * velo_pred # Euler...')
        self.assertEqual(method, restored)
        self.assertIn('dt = timesteps[0] - timesteps[1]', adapted)


if __name__ == '__main__': unittest.main()
