# CONSISTENCY_PIPELINE_AUDIT.md

## Analysis of `PIPELINE_AUDIT.md`

| Claim | Report File:Line | Source Evidence File | Match/Mismatch/NF |
| :--- | :--- | :--- | :--- |
| K1 chunk metadata hashes | `PIPELINE_AUDIT.md:7` | `outputs/.../importance-SonicMaster-fad_clap.json` | NF (Source lacks hash list) |
| K4 Aggregate hashes | `PIPELINE_AUDIT.md:8` | `importance-summary.json` | Mismatch (Summary doesn't list hashes) |
| K2 clamp metadata hash count | `PIPELINE_AUDIT.md:11` | `importance-inputs.json` | NF |

## Findings
- The `PIPELINE_AUDIT.md` refers to provenance hashes (`...metadata hashes PASS`), but these hashes do not exist in the structured audit JSON files (`importance-summary.json` etc.) in a directly verifiable format.
- **Verdict:** `PIPELINE_AUDIT.md` likely references a different, unpublished, or archived dataset (possibly `Archived TRAIN16` as mentioned in the text).
- **Result:** **MISMATCH / NOT FOUND** for specific metadata hash counts against accessible output files.
