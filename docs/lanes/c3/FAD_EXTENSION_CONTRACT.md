# Remaining TRAIN FAD scopes

Use the already pushed independent C3 covariance formula unchanged. C1's cutoff implementation was inspected only after that initial clean-room source push; this extension is explicitly an application of the frozen C3 formula to further prereg contrasts, not a claim of newly blinded formula discovery.

H1: the descriptive nominal-minus-PR5 and nominal-minus-baseline contrasts, raw/aligned,64 sources. H2-Q: S_on-minus-S_off at all six locked lengths, raw/aligned,16 sources. H3: AudioSR/Resemble configured S_on-minus-S_off, raw/aligned,16 sources. Original K/H verdicts and saved embeddings remain unchanged.

Mean/sample covariance uses all sources with n-1 denominator. Paired source bootstrap10000, seed20261119; confirm exact source-index hash against each original receipt. The20 independent10000-draw repeats and strict relative1e-9 point tolerance are unchanged from CLEAN_ROOM.md. Never substitute C1's eigenvalue cutoff into the independent estimator. Numerical mismatches require a third minimal Kaggle calculation before FINDING.

For H2 lengths10/20, assert exact transported embedding-array identity on Kaggle and derive the zero contrast/interval algebraically. Do not manufacture resampling variation or independent replicates for aliases. This verifies saved-array identity, not the full upstream runtime/plan/waveform alias proof.

Packaging only selects, losslessly serializes and hashes existing TRAIN JSON values on the Mac. All numerical operations, including array identity, occur on Kaggle. Each job stays below the1MB script cap. No waveform cache, new checkout or test data is created.
