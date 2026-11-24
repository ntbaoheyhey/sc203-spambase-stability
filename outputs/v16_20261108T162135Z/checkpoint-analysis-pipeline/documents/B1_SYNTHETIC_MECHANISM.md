# B1 analytical controls and a near-zero-band limitation

These results use constructed two-tone stereo signals only. They are not SonicMasterDataset scores, validation selection, evidence of a method win, or a reason to stop B1 under the registered empirical win/stop rules. The locked Hann2048/hop512, epsilon and clamp remain unchanged.

The favourable idealization is a shared nonzero multiplicative codec response A: V=A·X and S=A·C in each STFT bin. Then the unclamped complex quotient gives X·S/V=C. Magnitude transfer gives |C| with phase X; it cannot generally recover a requested phase change. The construction checks those implications with frequencies on FFT bins20 and320 and known gains/phases. This algebra does not establish that a nonlinear VAE behaves as the same A for restored and input latents.

| Synthetic construction | B1-0 relative interior RMS error | B1-C relative interior RMS error |
|---|---:|---:|
| Shared scalar codec, S=V, no edit | 1.46e-12 | 1.46e-12 |
| Codec entirely removes high tone, S=V, no edit | 0.609876 | 0.609876 |
| Shared frequency response and known magnitude/phase edit | 0.433805 | 9.24e-13 |

The second construction exposes a limit of the registered stabilization. Where both V and S vanish, `|S|/max(|V|,eps)` tends to zero and the lower clamp sets the gain to1/30. The high tone is therefore retained at **1/30 of its input amplitude**, about−29.54dB, despite S=V. The implementation follows the locked formula; this is a failure of unconditional no-edit identity in missing-codec bins, not a discovered coding error that can be silently fixed.

The first and third controls recover their analytical expectations to numerical precision. The magnitude-only path's phase error is expected; it must not be interpreted as evidence that B1-C wins on dataset audio. Real codec errors, transients, reverb, clipping and STFT consistency are outside these exact stationary constructions.

For these diagnostics only,2048frames at each edge are excluded from the error calculation to separate stationary algebra from padding transients. Full waveforms are hashed and the registered real-data support remains unchanged. No dataset sample was dropped or aligned. The existing transform diagnostics already record denominator-floor and clamp fractions, which should be retained in any future authorized B1 run.

A unity fallback or a different epsilon would define a different method. Neither is introduced here, and no parameter or route is selected from this diagnostic. Any future mitigation needs a separate prospective specification and official-validation evidence.

Evidence: `outputs/v16_20261108T162135Z/b1-synthetic-mechanism/{intent,result}.json`; `scripts/v16/b1_synthetic_mechanism.py`.
