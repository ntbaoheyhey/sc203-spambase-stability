# A2 independent review, single consolidated correction round

Reviewed 2026-11-20 before Method B preregistration. Originals in ag_import remain unchanged and hash-pinned by outputs/lanes/c2/a2_import_receipt*.json. No submission is accepted wholesale. Sources below were actually opened; no self-declared delivery or self-check substitutes for evidence.

| Submission | Three independently checked claims | Disposition |
|---|---|---|
| A2-D1 | HF outer default/train is distinct from inner meta.split; 23,500/500/1,000 inner sources and seven variants verified in data_audit.json; upstream config/train script use local split files but do not prove released-weight exposure | Correct C2's early outer-split concern; reject checkpoint-unseen assertions without weight-bound provenance |
| A2R01 | Thirteen named cohorts' source union is 558; extension_b2 selects 512 sources/3,584 rows while its eligible order has 20,807; actual opened upstream HEAD is ab32b2d456e461b6bbc188d666caf2eabefa2f31 | Counts verified; correct full-SHA citation and distinguish selected/eligible/excluded identities |
| A2-D2 | arXiv 2603.16926 identifies Deng/Xia/Jiang and a separation-then-BSRNN system; sections 2.1-2.2 describe pretrained stage-specific models; Apollo LICENSE snapshot says CC-BY-SA 4.0 and the paper's cited title is Band-sequence Modeling for High-Quality Audio Restoration | Correct Apollo license/title; reject unmeasured T4 cost and direct-reproduction claims for a reduced vocal adaptation |
| A2-D3 | SRS abstract announces MIT release rather than proprietary-only; VRDMG abstract verifies vocal declipping/bandwidth extension with multiple guidance, but claimed repo URL returned 404; Liu/Akama title/abstract verify self-supervised pitch-shift restoration using shallow diffusion | Correct SRS status/title precision; hardware, available weights and licensing beyond checked statements remain UNKNOWN |
| A2-D4 | Ho/Salimans abstract verifies conditional/unconditional score combination; Feng official repository verifies author list and general flow guidance; Coupled Guidance abstract gives four named authors and robotics/image experiments | Replace placeholder authors; remove claims of demonstrated audio restoration, Euler-drift reduction or an adaptive schedule unless exact text/code establishes them |

Primary URLs and opened sections are in LEARNING_C2.md. Local checks used outputs/lanes/c2/data_audit.json, outputs/v26/cohorts/train_pool_extension_b2.json and outputs/lanes/c2/literature/*.txt. No source or claim licenses a new scientific experiment by itself.

A2R02 is the sole correction round for these submissions. Unresolved claims after it remain excluded/UNKNOWN; C2 proceeds independently and owns design decisions.

## A2R02 final review — 2026-11-20, before blind prereg

Imported the delivered correction byte-for-byte, SHA256 b861fefbc968c879243e6443eec40a2fa0c42874c92ebc24606be918f0feed52; receipt outputs/lanes/c2/a2r02_import_receipt.json. Independently reopened three primary pages: [Apollo v2 title/author metadata](https://arxiv.org/abs/2409.08514v2), [SRS abstract and release announcement](https://arxiv.org/abs/2510.21659), and [Coupled Guidance authors/abstract](https://arxiv.org/abs/2610.40109). They support the corrected Apollo title/authors, SRS's announced MIT release, and Coupled Guidance's named authors and robotics/image evaluation domains. This verifies those three claims, not every assertion in the delivery.

Accept the corrections already independently established for source counts, full upstream SHA and unknown checkpoint exposure. Preserve UNKNOWN for live SRS/VRDMG weights and measured T4 costs. A2's stronger claims that cryptographic cluster logs are necessary for any exposure evidence, that a 404 proves universal code unavailability, and that an abstract proves absence from an entire paper are not accepted. A verifiable checkpoint-linked source manifest can be useful provenance; absence of evidence is narrower than proof of absence. No second correction round or further broad survey. Neither delivery nor this review authorizes compute or changes a cohort/gate.
