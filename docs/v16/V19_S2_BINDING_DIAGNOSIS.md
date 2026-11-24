# v19 S2 binding diagnosis

The original binding is an immutable JSON document whose sources include the
analysis entry point, checker, all statistics modules, report code and clipping
audit. Commit 3401e4a7 changed only b1_collected_evidence.py among these pins.
The v18 metadata preflight verified 39,200 request references and the alias
repair but never compared the proposed analysis binding with the retained one.
The resulting conflict was avoidable and occurred before numerical imports.

The first failure did enter collection verification and rejected three aliases;
the second failed before collection verification. The prompt's statement that
both failed before collection verification is imprecise. Neither completed any
group statistics. Stored per-sample scores already exist; no aggregate verdict
was produced. These distinctions do not change the explicit U1 authorization.

| Pinned file | Old SHA256 | Change in 3401e4a7 |
|---|---|---|
| `outputs/v16_20261108T162135Z/clip-audit-dtypefix/result.json` | `25aa89a79c3eef2d3d26e082f79972ea4cd5b5173777dae33d2e9a1aac61b4c6` | unchanged |
| `scripts/v16/b1_official_analysis.py` | `a00924de4dbc51facdc7affe39e4aee97fec02102727b2fcb5ceca05100219e1` | unchanged |
| `scripts/v16/b1_collected_evidence.py` | `aeb3839e9a1591ed6f20a84586703c574fae8ce3d4de1a6b7fa2ce7239e40ad1` | checker repair only |
| `scripts/v16/b1_complete_analysis.py` | `fd56f2985588efee120b610b84df21d29df3c391488cecc7eb20d8b6dbbf008f` | unchanged |
| `scripts/v16/b1_analysis_contract.py` | `ba5b59079f25e53d55a91bc6aafc44859ce5beea27c91973582941db0bad525b` | unchanged |
| `scripts/v16/b1_aggregate_statistics.py` | `06decdf0d0fec19aaa50ed5f00b18de51f7370fad389d17a525ff1cb3f9efd47` | unchanged |
| `scripts/v16/b1_statistics.py` | `a533cfc71b8ea565ebcbfd26647778376491e59ec31a5a1afb96629a1f37c4b0` | unchanged |
| `scripts/v16/b1_decision_rules.py` | `2b3dbb3d9c4af6fcbff4fe63d75e2f81abbeb7e9053c370d6065806f1cea9721` | unchanged |
| `scripts/v16/target_guard.py` | `ced1c97a17cdb4cfb76cc3158ba7523ceddb090af02593d508e3f19a396d98ad` | unchanged |
| `scripts/v16/baseline_analysis.py` | `3968938ed45766a925d5d28ce65e9055f1cc57483fbd0f4855446089153aec70` | unchanged |
| `scripts/v16/b1_report_export.py` | `d5d53e6d8aaf0e9883ebea5729b328b7d7ffc3a6feb0f681b1f3d8e559cc8380` | unchanged |
| `scripts/v16/b1_group_cache.py` | `168f07c471cec4811f1c708a54fc3691fa78a09c5b53f4253d7f25f167fab465` | unchanged |
| `scripts/v16/b1_authorized_protocol.py` | `36570dcd5638227f482e3abfb1a2fffff56344334bb38caa076370171ea7512d` | unchanged |
| `scripts/v16/b1_parallel_aggregates.py` | `0f3edc7264524898ae6de703e4878fdcf97af13b4fe2ec983984def526a8c26f` | unchanged |

Evidence: outputs/v16_20261108T162135Z/v19/s2-binding-diff.json.
