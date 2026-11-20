"""Scientific controls: mix endpoints, residual semantics, fixed M1 and fair budgets."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from src.lanes.c4.baselines.v33_contract import BUDGET_FIELDS, SM5_COMMIT, canonical_hash, validate_budget, validate_fit
from src.lanes.c4.baselines.v33_transforms import blend, compose_d3, m1, residual


def input_manifest():
    pins = {arm: dict(path=f"synthetic/{arm}.wav", sha256="a"*64, frames=1323000,
                     sample_rate=44100, channels=2, subtype="FLOAT" if arm == "V" else "PCM_16")
            for arm in ("X", "S", "V")}
    return dict(schema="sc203-c4-fit-input-v1", study="v33", data_owner="C3", split="DEV_FIT",
                official_split="train", c3_contract_sha256="b"*64, cohort_sha256="c"*64,
                c3_commit="d"*40, harness_commit="e"*40, sm5_commit=SM5_COMMIT,
                sm5_precision=dict(dtype="float32", autocast=False, matmul_allow_tf32=True,
                                   cudnn_allow_tf32=True, c1_ack_message="SYNTHETIC_ONLY",
                                   c3_ack_message="SYNTHETIC_ONLY"),
                waveform=dict(sample_rate=44100, channels=2, frames=1320960, input_frames=1323000,
                              export="FLOAT", confirmed_by="C3"),
                rows=[dict(pair_id="synthetic_01", source_id="synthetic", degradations=["volume"],
                           prompt="synthetic-control-only", seed=0, inputs=pins)])


def budget():
    recipe = {key: "fixed" for key in BUDGET_FIELDS}
    recipe.update(iad_commit="a"*40, latent_kind="E3_REALISTIC", latent_manifest_sha256="b"*64,
                  pool_train_manifest_sha256="c"*64, sample_order_sha256="d"*64,
                  initial_decoder_sha256="e"*64, optimizer_steps=100, learning_rate=0.0001,
                  batch_size=2, gradient_accumulation=4, no_x=False,
                  trainable_parameters={"decoder_adapter": 100})
    return recipe


class WaveformControls(unittest.TestCase):
    def setUp(self):
        t = np.arange(1024, dtype=np.float32) / 44100
        self.x = np.stack([0.7*np.sin(440*2*np.pi*t), 0.2*np.cos(660*2*np.pi*t)], axis=1)
        self.s = self.x[::-1].copy()

    def test_endpoints_are_exact_and_do_not_alias(self):
        for alpha, expected in ((0, self.s), (10, self.x)):
            value = blend(self.x, self.s, alpha)
            np.testing.assert_array_equal(value, expected)
            self.assertFalse(np.shares_memory(value, expected))

    def test_blend_matches_error_cross_term(self):
        # Opposed errors cancel at alpha=.5; quality cannot be interpolated from endpoints.
        c = np.zeros_like(self.x)
        s = -self.x
        value = blend(self.x, s, 5)
        np.testing.assert_array_equal(value, c)
        for a in range(11):
            alpha = a/10
            observed = np.mean(blend(self.x, s, a).astype(np.float64)**2)
            expected = (2*alpha-1)**2*np.mean(self.x.astype(np.float64)**2)
            self.assertAlmostEqual(observed, expected, places=7)

    def test_no_silent_peak_normalization(self):
        x = self.x*4
        np.testing.assert_allclose(blend(x, x, 4), x, rtol=1e-7, atol=1e-7)
        self.assertGreater(np.abs(blend(x, x, 4)).max(), 1)

    def test_shape_and_nonfinite_are_rejected(self):
        for bad in (self.x[:-1], self.x[:, :1], np.full_like(self.x, np.nan)):
            with self.assertRaises(ValueError):
                blend(bad, self.s, 5)

    def test_only_fixed_alpha_grid(self):
        for alpha in (-1, 11, 0.5, True):
            with self.assertRaises(ValueError):
                blend(self.x, self.s, alpha)

    def test_d3_replaces_vocal_of_s(self):
        vx = self.x*0.2
        vs = self.s*0.7
        rv, ra = self.x*0.3, self.s*0.8
        values = compose_d3(self.s, vs, rv, ra)
        np.testing.assert_allclose(values["SEP_SM"], rv+ra, atol=1e-7)
        np.testing.assert_allclose(values["SEP_SM_V"], self.s-vs+rv, atol=1e-7)
        self.assertGreater(np.max(np.abs(values["SEP_SM_V"]-(self.s-vx+rv))), 0.01)

    def test_separator_residual_conserves_input(self):
        vocal = self.x*1.3
        np.testing.assert_allclose(vocal+residual(self.x, vocal), self.x, atol=1e-7)

    def test_float_export_preserves_superunit_peaks(self):
        import soundfile as sf
        value = self.x*4
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)/"float.wav"
            sf.write(target, value, 44100, subtype="FLOAT")
            reloaded, sr = sf.read(target, dtype="float32", always_2d=True)
        self.assertEqual(sr, 44100)
        np.testing.assert_array_equal(reloaded, value)


class M1Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        torch.set_num_threads(2)

    def test_pinned_legacy_bytes(self):
        pin = json.loads(Path("src/lanes/c4/baselines/m1_v33_pin.json").read_text())
        self.assertEqual(hashlib.sha256(Path(pin["copied_path"]).read_bytes()).hexdigest(), pin["sha256"])

    def test_noninvertible_route_returns_s(self):
        value = np.zeros((88200, 2), dtype=np.float32)
        s = np.full_like(value, 0.1)
        result, record = m1(value, value, s, ["big"])
        np.testing.assert_array_equal(result, s)
        self.assertFalse(record["fitted"])

    def test_fixed_gain_fit_uses_v_s_and_applies_to_x(self):
        t = np.arange(88200, dtype=np.float32)/44100
        v = np.stack([0.1*np.sin(2*np.pi*440*t), 0.1*np.cos(2*np.pi*660*t)], axis=1)
        x, s = v*3, v*2
        output, record = m1(x, v, s, ["volume"])
        self.assertEqual(record["steps"], 40)
        self.assertLess(record["final_loss"], record["initial_loss"])
        self.assertFalse(record["clean_accessed"])
        np.testing.assert_allclose(output, x*np.exp(record["parameters"]["gain"]), atol=2e-7, rtol=2e-6)


class ContractControls(unittest.TestCase):
    def test_precision_requires_explicit_fp32_flags_and_acknowledgements(self):
        for key, value in (("matmul_allow_tf32", False), ("cudnn_allow_tf32", False),
                           ("autocast", True), ("dtype", "float16"), ("c1_ack_message", ""),
                           ("c3_ack_message", "")):
            data = input_manifest()
            data["sm5_precision"][key] = value
            with self.assertRaises(ValueError):
                validate_fit(data)

    def test_full_geometry_and_s_representation_are_bound(self):
        data = input_manifest()
        data["rows"][0]["inputs"]["S"]["subtype"] = "FLOAT"
        with self.assertRaises(ValueError):
            validate_fit(data)
        data = input_manifest()
        data["waveform"]["input_frames"] = data["waveform"]["frames"]
        with self.assertRaises(ValueError):
            validate_fit(data)

    def test_precision_derivative_changes_only_two_flags(self):
        from types import SimpleNamespace
        from src.lanes.c4.baselines.v33_precision import exact_fp32_cli, TF32_TARGETS
        source = "\n".join([name+" = True" for name in TF32_TARGETS]+["unchanged = [3, 1, 4]"])
        torch = SimpleNamespace(backends=SimpleNamespace(cuda=SimpleNamespace(matmul=SimpleNamespace()),
                                                       cudnn=SimpleNamespace()))
        compiled, binding = exact_fp32_cli(source, "synthetic_precision.py")
        namespace = {"torch": torch}
        exec(compiled, namespace)
        self.assertFalse(torch.backends.cuda.matmul.allow_tf32)
        self.assertFalse(torch.backends.cudnn.allow_tf32)
        self.assertEqual(namespace["unchanged"], [3, 1, 4])
        self.assertEqual(set(binding["overrides"]), set(TF32_TARGETS))
        cli = Path("src/lanes/c4/baselines/vendor/sonicmaster/SM5/infer_single.py")
        _, actual_binding = exact_fp32_cli(cli.read_text(), str(cli))
        self.assertEqual(actual_binding["upstream_sha256"], hashlib.sha256(cli.read_bytes()).hexdigest())
        for malformed in (source.replace(TF32_TARGETS[0]+" = True", ""),
                          source+"\n"+TF32_TARGETS[0]+" = True", source.replace("True", "False")):
            with self.assertRaises(ValueError):
                exact_fp32_cli(malformed, "invalid_precision.py")

    def test_author_cli_keeps_both_flags_and_exact_ast(self):
        import ast
        from src.lanes.c4.baselines.v33_precision import author_fp32_cli, TF32_TARGETS
        cli = Path("src/lanes/c4/baselines/vendor/sonicmaster/SM5/infer_single.py")
        source = cli.read_text()
        _, binding = author_fp32_cli(source, str(cli))
        self.assertTrue(binding["executed_ast_unchanged"])
        self.assertEqual(binding["overrides"], {})
        self.assertEqual(binding["effective_ast_sha256"],
                         hashlib.sha256(ast.dump(ast.parse(source), include_attributes=False).encode()).hexdigest())
        for target in TF32_TARGETS:
            with self.assertRaises(ValueError):
                author_fp32_cli(source.replace(target+" = True", target+" = False"), str(cli))

    def test_active_project_stop_applies_to_the_worktree(self):
        from scripts.lanes.c4.guards import stop_guard
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)/'project'
            root = project/'.worktrees/lane-c4-baselines'
            lanes = Path(folder)/'lanes'
            root.mkdir(parents=True); lanes.mkdir()
            stop_guard(root, lanes)
            (project/'STOP').write_text('current user stop')
            with self.assertRaises(RuntimeError):
                stop_guard(root, lanes)

    def test_dft0_command_preserves_lr_data_and_every_explicit_budget(self):
        from src.lanes.c4.baselines.dft0_command import REQUIRED, derive_dft0, parse_options
        tokens = []
        for name in sorted(REQUIRED):
            tokens += [name, 'c2-output' if name == '--output' else '1e-4' if name == '--lr' else 'fixed']
        tokens += ['--gradient-checkpointing']
        result = derive_dft0(tokens, output='c4-dft0-e2')
        expected = parse_options(tokens)
        actual = parse_options(result)
        self.assertTrue(actual.pop('--no-x'))
        actual['--output'] = expected['--output']
        self.assertEqual(actual, expected)
        with self.assertRaises(ValueError):
            derive_dft0(tokens+['--lr', '1e-5'], output='c4-dft0-e2')
        with self.assertRaises(ValueError):
            derive_dft0(tokens+['--resume', 'iad.pt', '--resume-sha256', 'a'*64], output='c4-dft0-e2')

    def test_actual_admission_guard_binds_split_and_manifest(self):
        from scripts.lanes.c4.guards import science_allowed
        data = input_manifest()
        job = dict(new_test_compute=False, v33_input_manifest=data,
                   authority=dict(phase="v33-dev-fit", study="v33", split="DEV_FIT",
                                  official_split="train", arm="BLEND_M1", input_manifest_sha256=canonical_hash(data)))
        self.assertTrue(science_allowed(job))
        job["v33_input_manifest"]["rows"][0]["source_id"] = "substituted_source"
        with self.assertRaises(RuntimeError):
            science_allowed(job)
        job["v33_input_manifest"]["split"] = "DEV_GATE"
        job["authority"]["input_manifest_sha256"] = canonical_hash(job["v33_input_manifest"])
        with self.assertRaises(ValueError):
            science_allowed(job)

    def test_only_dev_fit_from_train(self):
        validate_fit(input_manifest())
        for split in ("DEV_GATE", "CONFIRM", "OFFICIAL", "EXT", "test60"):
            record = input_manifest(); record["split"] = split
            with self.assertRaises(ValueError):
                validate_fit(record)

    def test_duplicate_short_or_changed_sample_is_rejected(self):
        record = input_manifest(); record["rows"].append(copy.deepcopy(record["rows"][0]))
        with self.assertRaises(ValueError):
            validate_fit(record)
        record = input_manifest(); record["rows"][0]["inputs"]["V"]["frames"] -= 1
        with self.assertRaises(ValueError):
            validate_fit(record)
        record = input_manifest(); record["sm5_commit"] = "f"*40
        with self.assertRaises(ValueError):
            validate_fit(record)

    def test_missing_c3_export_contract_is_rejected(self):
        record = input_manifest(); record["waveform"].pop("confirmed_by")
        with self.assertRaises(ValueError):
            validate_fit(record)

    def test_matching_budget_and_trainable_asymmetry_are_reported(self):
        iad = budget(); dft0 = copy.deepcopy(iad); dft0["no_x"] = True
        result = validate_budget(iad, dft0)
        self.assertTrue(result["trainable_parameters_equal"])
        dft0["trainable_parameters"] = {"decoder": 200}
        self.assertFalse(validate_budget(iad, dft0)["trainable_parameters_equal"])

    def test_budget_mismatch_cannot_hide_behind_same_steps(self):
        iad = budget()
        for key, value in (("learning_rate", 0.1), ("pool_train_manifest_sha256", "f"*64),
                           ("latent_kind", "E2_ORACLE"), ("losses", {"changed": 1}),
                           ("gradient_accumulation", 8), ("checkpoint_policy", "best_on_gate")):
            dft0 = copy.deepcopy(iad); dft0.update(no_x=True); dft0[key] = value
            with self.assertRaises(ValueError):
                validate_budget(iad, dft0)

    def test_no_x_flag_required(self):
        iad = budget()
        with self.assertRaises(ValueError):
            validate_budget(iad, copy.deepcopy(iad))


if __name__ == "__main__":
    unittest.main()
