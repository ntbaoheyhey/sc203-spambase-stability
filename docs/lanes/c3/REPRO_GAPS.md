# Paper A reproduction gaps

Scope: upstream C1 f29384cf0c66a39ad8c4d0635889f2d16c3f2b4c and its root README, plus the original H5 source receipt. No large local checkout, waveform/model download or local scientific execution occurred.

| ID | Observed gap | Evidence | Needed resolution |
|---|---|---|---|
| V7-G1 | Root README describes the old MSR pilot, Python3.11 and make reproduce, not the present K/H Paper A tables | README.md, installation/reproduction/Kaggle sections; current docs/v30/PAPER_RESULTS_v30.md has a different target | C1 should add an explicit current entry point with pinned source, table, command, environment and expected outputs |
| V7-G2 | Repository and Kaggle assets are private; a new reader cannot reproduce by an unauthenticated full GitHub clone | Authenticated GitHub metadata isPrivate=true; manifests identify private input dataset/kernel refs | Provide an authorized access recipe or a review artifact; do not place credentials in source or notebooks |
| V7-G3 | Image-request pin alone is insufficient evidence of the Python ABI used by a job | C3 C4r1 cp311-wheel failure and subsequent cp313 installation; preserved logs | Record observed Python/library versions and compatible wheel hashes in the reproduction guide |
| V7-G4 | Original pinned ViSQOL WORKSPACE uses a retired Armadillo archive URL | V3r2 HTTP404 before scoring; original source pin/checksum and mirror readback in V3_BUILD_REPAIR.md | Retain a checksum-equivalent accessible source mirror and record the transport change |
| V7-G5 | A completed metadata/aggregate replay does not regenerate upstream waveforms, metrics or all tables | H5 source embeds saved per-source scores; independent V3 and C4 metric checks have separate scope | Distinguish saved-table replay, independent arithmetic and waveform-level reproduction |

V7-G1 is a concrete documentation gap, not a changed scientific verdict. C3 cannot edit the root README; the reviewable proposed change for C1 is a current Paper A reproduction page linked from that README, with H5 as a minimal CPU entry and explicit private-access/environment requirements.

The prepared c3-reproduce-h5-r1 job transports the exact original H5 run.py and a C3 receipt, creates a small source-snapshot Git repository on Kaggle, clones it into a clean directory and follows the receipt command. It compares the original table/source-delta artifact hashes and scientific fields. This is a clean clone of a transported source snapshot, not a full clone of the private GitHub repository. The result is now hash-verified: exact original table/source-delta bytes and all scientific fields match (REPRODUCTION_VERIFICATION.md). This scoped success does not close V7-G1/G2 or establish full-repository reproduction.

The original H5 code was first inspected for this replay after C3's independent H5 implementation had already been pushed and verified. This replay intentionally executes C1's original implementation and will not be labeled a second independent statistical calculation.
