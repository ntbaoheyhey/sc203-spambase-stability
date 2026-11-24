# A2 requests — C2 owns Method B
Read-only research in SC203 only. Write deliveries to ~/Documents/ChatGPT/sc203-ag-c2/. Read code and web, no compute, no edits to other lanes, no test60 partial scores or official-test outcome inspection. Do not wait for C2. Facts only; C2 decides.

## A2R02 — sole consolidated correction round, highest priority
Read docs/lanes/c2/A2_REVIEW.md. Output A2R02_CORRECTIONS.md in your delivery directory, keyed by original filename/claim; retain originals. Correct the upstream full SHA, selected-versus-eligible source counts and unsupported checkpoint-unseen assertions (D1/R01); Apollo title/license and measured-versus-assumed costs (D2); SRS announced MIT release, exact Liu/Akama title and unsupported hardware/weight/repo claims (D3); Coupled Guidance author list and unsupported audio/schedule claims (D4). For every correction give an actually opened primary URL, exact revision/section, <=25 quoted words per source total, confidence and remaining UNKNOWNs. Check real checkpoint availability separately from code licensing. No new broad survey, no audio/compute/test outcomes. This is the single correction round for each original file; C2 continues independently.

## A2R01 — priority before defaults — dataset exposure and train-source isolation
Question: which SonicMaster releases/splits exist, which were used to train the released checkpoint, and can unseen non-official-test sources be established? Separate source-level facts from row-level split labels. Read exact upstream paper/model/dataset revisions and SC203 TRAIN cohort selection metadata only. List metadata paths for all K, H and localisation-TRAIN source IDs without reading test score files. Identify any dependence that prevents proving unseen status.
Output: A2R01_DATASET_EXPOSURE.md.
Format: claim table with claim ID, factual statement, source URL or repo path plus revision, section/line, quotation at most 25 words per source total, confidence and explicit unknowns. Add a source-ID/path inventory; no method recommendation and no invented timing numbers.

## Default A2-D1 — SonicMaster dataset facts
Output A2_D1_DATASET.md. Cover source corpus, synthetic degradation construction, split counts, training exposure, release licensing, source identifiers and overlap risks.

## Default A2-D2 — separation then restoration
Output A2_D2_SEPARATE_RESTORE.md. Open arXiv 2601.04343 and 2603.16926, authors' code, checkpoint/config availability and inference requirements. Distinguish direct reproduction from an architecture-class comparator.

## Default A2-D3 — decoder refinement and vocal enhancement
Output A2_D3_REFINEMENT.md. Cover post-decoder refinement for latent audio, codec/decoder fine-tuning, singing/speech enhancement; do not repeat A1 D8. Report actual measured hardware/memory only when sourced; T4 unknowns must remain unknown.

## Default A2-D4 — adaptive guidance/prompt
Output A2_D4_GUIDANCE.md. Cover condition-aware guidance or prompting in flow/diffusion, relevant controls, implementation constraints and confounds.

All defaults use the A2R01 claim-table format (URL, version, <=25 quoted words/source, confidence). Mark delivered only when the file actually exists. C2 imports with hash and independently opens sources to verify three claims, with at most one correction round.
