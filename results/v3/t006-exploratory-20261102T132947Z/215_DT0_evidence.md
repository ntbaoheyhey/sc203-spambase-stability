# Exploratory 215_DT0 evidence

Existing diagnostic CSVs are reused, not new audio measurements. Their SI-SDR values match the pilot CSV within 1e-6. Source hashes and original commands are in sources.json.

Projection energy falls from 241.688916001 to 3.185700876; residual energy falls from 10449.404108626 to 1921.092300030. Zero-lag correlation falls from 0.150354805 to 0.040688211. The stronger proportional loss of target-projected energy is consistent with the SI-SDR decline despite a smaller absolute error (higher SNR). Destructive removal of target-aligned content is a hypothesis, not a demonstrated physical or perceptual mechanism.

[Feature changes](215_DT0_feature_changes.csv), [projection features](215_DT0_projection.csv), [spectral features](215_DT0_spectral_features.png), [Welch bins](215_DT0_spectra.csv), [fixed bands](215_DT0_bands.csv). No lag/gain adjustment was applied. These frequency summaries are not time-frequency spectrograms. New spectrograms/listening: not run, WAVs unavailable.
