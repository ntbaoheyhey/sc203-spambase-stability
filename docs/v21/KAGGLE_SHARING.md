# Verified recipient access — 2026-11-10T17:20:11.768253+00:00

All four prepared dev-1 destinations read metadata and complete output listings for all five original private inputs. Original versions, script hashes and locally collected receipt hashes match. Viewer sharing works without group membership for these API reads. No resource was made public; no new job, mount test or remote audio-byte download occurred. The pinned worker still has to validate mounted byte hashes before any metric.

- mnhcutephoomaique: `outputs/v16_20261108T162135Z/v21/recipient-verification/2026-11-10T171532.250964+0000/result.json`.
- sirvesta128: `outputs/v16_20261108T162135Z/v21/recipient-verification/2026-11-10T171615.223103+0000/result.json`.
- tietietie: `outputs/v16_20261108T162135Z/v21/recipient-verification/2026-11-10T171638.975939+0000/result.json`.
- vientaifjs: `outputs/v16_20261108T162135Z/v21/recipient-verification/2026-11-10T171702.110626+0000/result.json`.

The previous sections below retain historical scope; their unexecuted/pending statements refer to the earlier research stage.

# Live sharing continuation

The repeated v21b continuation now provisions private read access needed for the approved six-account distribution (AUTHORIZATION.md continuation interpretation). Per-resource owner before/after policy, unchanged version/source hash, and single-call intents are saved under `outputs/v16_20261108T162135Z/v21/private-grants/`. A `PRIVATE_VIEWERS_VERIFIED` receipt means owner-side policy verification only; recipient checks and file/hash mapping remain required before submission. The historical read-only report below remains as evidence of what had been tested at that time. No resource is made public.

# Kaggle sharing method for SC203

Historical research recorded 2026-11-10T17:02:56.179376+00:00. This is a durable operating note, not an executed grant.

## Finding

The installed `kagglesdk` 0.1.38 supports `GetIamPolicy` and `SetIamPolicy` for kernel and dataset resources, with direct `UserPrincipal.user_name` or `GroupPrincipal.id` / `.slug` members. Direct username grants do not encode group membership, so they are the first candidate for the approved accounts that have not joined the group. A live grant and recipient output-access test are still needed to confirm effective access; SDK schema support does not prove that test passed.

Public visibility is also represented by `is_private` in kernel metadata and dataset settings. Making a resource public exposes it beyond the approved accounts. It does not establish that every private input needed by a recipient is accessible. No public visibility change or permission mutation was made in this investigation.

## Verified evidence

- Live owner reads of kernel metadata, dataset metadata, and both IAM policies passed; resources remain private and the kernel version matches its original submission receipt.
- Receipt: `outputs/v16_20261108T162135Z/v21/access-research/2026-11-10T170256.179128+0000/result.json`. Policies, unapplied payloads, per-call HTTP status and verified identity are adjacent. SDK source-file hashes and version are in `sdk-evidence.json` there.
- Earlier owner policy read: `outputs/v16_20261108T162135Z/v21/access-research/2026-11-10T165647.445308+0000/result.json`.
- The four recipient inventories in `outputs/v16_20261108T162135Z/v21/accounts/*/inventory.json` authenticated those identities but returned HTTP 403 on the existing private kernel. These are historical pre-grant checks, not fresh quota or access assurances.

| Resource | ID from receipt/API | Version | Private |
|---|---|---|---|
| `aajayagh/sc203-v20-codec-generate-1-20261110` | 144161954 | 1 | True |
| `aajayagh/sonicmaster-private-vae-f21265c1` | 13125549 | 1 | True |

The saved proposed payloads add the other approved usernames as Viewer to these two resources. They have **not** been sent. No group ID is proposed, because the screenshot's example group was not verified as an SC203 group. No browser was controlled. New jobs, metrics, GPU spend, audio downloads and permission mutations are all zero in the inspection receipt.

## Reusable workflow

1. Run the STATE → AUTHORIZATION → HANDOFF → PROGRESS re-entry protocol. Check STOP, HEAD, active work, source receipts and the six-profile allowlist. Before each operation write the authorization/duplicate/account line; checkpoint afterward.
2. Authenticate the explicit owner through `src/sonic_panel/kaggle_accounts.py`, using the SC203 external profile store and the audited `remote_v20c.Session` transport. Credentials remain outside Git; verify the returned identity. Existing verified credentials can be reused without browser login.
3. Build the minimum dependency list from the proposed job's exact `spec.json` and original submission/asset receipts. For each resource read its metadata, numeric ID, version, visibility and `GetIamPolicy` as its owner. Keep the true source owner in all input references.
4. For username sharing, merge approved recipients into the selected Viewer binding. For group sharing after joining, first verify the actual SC203 group and memberships, then use `Principal.group` with its verified ID or slug. Do not copy the foreign group or paths from the screenshot.
5. Viewer is the candidate role for reading inputs/outputs. The screenshot's notebook Editor role supports collaborative editing but grants more authority; it is not automatically needed for source consumption. Verify effective output access before declaring Viewer sufficient for the full workflow.
6. Save before/after intent and source hashes. `SetIamPolicy` **replaces the member list of each included role**: preserve all prior members, including fixed/group members. Omitted roles remain unchanged; an included empty binding revokes that role. Read the current policy again immediately before a future write; do not apply a stale saved payload blindly. Owner is output-only.
7. When applying an authorized sharing change, call the dedicated IAM setter, then `GetIamPolicy` again. Authenticate each recipient separately and verify metadata plus complete output/file listing for every required source. Preserve original kernel ID/version and compare pinned manifests/hashes before the first research job. A successful policy write alone does not prove mounted files are usable.
8. For future independent jobs, create one immutable committed bundle per job and submit once under its destination account. Existing running/completed/sealed jobs remain untouched. A recipient consumes original-owner inputs; it does not rename those source refs to its own username. Check actual quota before any new session.

For a read-only reproducible inspection, run the existing pinned client environment with `KAGGLE_CONFIG_DIR` pointing to the external SC203 store:

```sh
.qa/v15-remote/bin/python scripts/v21/inspect_sharing.py outputs/v16_20261108T162135Z/v20b/codec-generate-1
```

This command reads owner metadata/IAM, saves proposed private Viewer payloads, and uses an endpoint allowlist that excludes setters, downloads and submissions. It does not apply permissions, test recipient access, or verify all dependencies.

## Integration cautions established from source

- `kaggle kernels push` reaches `SaveKernel` in the installed CLI. It is a submission path; do not use a push just to toggle visibility of a completed original job. This investigation has not established a safe no-run kernel-publication endpoint.
- Dataset metadata update carries `is_private`, but the CLI also supplies other settings and collaborators, including defaults when omitted. Do not use an incomplete metadata file to change visibility or permissions.
- `src/sonic_panel/kaggle_accounts.py:sources_for` currently requires sources to belong to the destination account. A future verified shared-source mapping needs a narrow extension of that guard; do not remove the six-profile or hash checks. The v20 direct submit path instead reads `datasets` / `kernels` from its spec.
- `scripts/v20/prepare_codec_score.py` constructs several source refs from its account variable. Changing only that variable can point to nonexistent copies. Preserve original source owners and verified versions when distributing jobs.
- New resources do not inherit a verified SC203 access guarantee merely because the owner shared an older resource. Apply and verify sharing per new dependency as needed.

## Unverified / next proof

No `SetIamPolicy` request, public rollout, group membership change, recipient-after-grant listing, mount test, or shared-source runner modification was executed. The next practical proof is a scoped private grant on an existing required resource followed by read-only access checks under the intended recipients, with policy/version receipts. Keep Phase R collection running independently; it requires no new sharing or local audio.

The user requested research and durable memory. The no-publication, no-resubmit, no-rescore, no-fresh-test and no-UI-control boundaries remain in force; see `docs/v20/AUTHORIZATION.md` sharing-research addendum.

## 2026-11-10T21:59:27.814051+00:00 — dataset IAM capability limitation

The metric-cache owner could read private metadata and its IAM policy, but the dataset SetIamPolicy call returned 403. The SDK schema therefore does not establish permission-write capability for this resource. No successful grant or publication is claimed. A separately prepared private output-cache kernel preserves all three input file hashes and exercises only the already-authorized private kernel-sharing route after terminal verification. Evidence: `outputs/v16_20261108T162135Z/v21/cache-export-preparation-v1/receipt.json`. Original denied request and private dataset remain unchanged.

## 2026-11-10T22:04:33.497579+00:00 — private output cache verified

The unique private CPU export completed and verified 2793868317 bytes against the original three model/wheel pins, without metrics, audio or model inference. Evidence: `outputs/v16_20261108T162135Z/v20b/metric-cache-export/collected/sc203-private-cache/result.json`. Recipient grants/readback and mounted-byte/runtime dry-runs remain required; successful owner execution does not establish recipient access.

## 2026-11-11T01:42:16.882406+00:00 — explicit eight-account/group continuation

The user explicitly added `cementtttt` and `tnpham1710` and requested all SC203 datasets/notebooks grouped under SC203. Both identities are verified and externally registered; eight accounts are now allowed. Exact group discovery and private resource-policy inventory precede any grant. Existing source owners, versions and seals are preserved. No group-wide success is claimed until policy and recipient readback pass.

## 2026-11-11T02:02:16.531151+00:00 — SC203 group coverage checkpoint

User-confirmed group: `sc203-sonicmaster`, IAM ID `5657558`. Owner policy readback and a new member read succeeded for the first kernel; dataset Viewer IAM also succeeds. The earlier dataset IAM limitation is resource-specific historical evidence. Numbered SDK list pages use resource refs as identities because kernel list IDs/versions/privacy may be omitted; every write uses fresh Get metadata. Exact counts and pending refs: `outputs/v16_20261108T162135Z/v21/sc203-group/snapshot-2026-11-11T020216.530163+0000/summary.json`.

| Account | In group | Datasets granted / inventoried | Notebooks granted / inventoried | Recipient reads |
|---|---|---|---|---|
| aajayagh | True | 11/14 | 1/123 | 1 |
| lquangnhtt | True | 0/11 | 0/49 | 0 |
| sirvesta128 | True | 0/4 | 0/12 | 0 |
| mnhcutephoomaique | True | 0/4 | 0/31 | 0 |
| vientaifjs | True | 0/0 | 10/10 | 10 |
| tietietie | False | 0/4 | 0/30 | 0 |
| cementtttt | True | 0/0 | 0/0 | 0 |
| tnpham1710 | True | 0/0 | 0/0 | 0 |

## 2026-11-11T14:51:42.805230+00:00 — new credential and membership observation

`vanthinhh` is identity-verified and stored outside Git; nine profiles now exist. The authenticated group membership listing did not contain vanthinhh. Group-owner IAM lookup returned HTTP400, so owner exclusion was not verified in this read. No invitation, membership or resource grant was sent. Evidence: `outputs/v16_20261108T162135Z/v22/full-cache-owner-recovery-v1/group-membership-observation.json`. This read used the existing credential-coverage helper; its missing pre-step record is an operational logging deviation. Private assets, bootstrap and current quota remain unverified for the new account.
