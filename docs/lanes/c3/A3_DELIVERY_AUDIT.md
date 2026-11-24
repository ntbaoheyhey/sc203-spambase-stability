# C3 check of A3 deliveries

Checked 2026-11-20T02:49:23.680742+00:00. Original imports remain byte-for-byte unchanged; SHA256 receipt: outputs/lanes/c3/provenance/a3_import.json.
Exactly three claims per each of five imported files were independently checked against the opened primary/official sources below. Unchecked rows retain no C3 certification. No scientific computation was performed locally.

| File / row | C3 status | Checked scope / correction | Primary source and locator |
|---|---|---|---|
| A3_D1_STATISTICS_METHOD_SOURCES.md / 1 | PARTIAL | Small-sample percentile undercoverage is supported; a universal instruction to use BCa is not established by this passage. Preserve locked analysis and label alternative intervals post hoc. | https://arxiv.org/pdf/1411.5279v1; Sections5.2–5.3, printed pp49–50; 83-page preprint, not journal page381 |
| A3_D1_STATISTICS_METHOD_SOURCES.md / 3 | SUPPORTED | 14982 replicates pertains to the stated probability-scale precision target for a 2.5% quantile; it is not a universal bootstrap minimum. | https://arxiv.org/pdf/1411.5279v1; Section3.6, printed p30 |
| A3_D1_STATISTICS_METHOD_SOURCES.md / 8 | SUPPORTED_WITH_QUALIFICATION | Holm strongly controls familywise error with valid input p-values under arbitrary dependence and weakly dominates Bonferroni; strict improvement is not guaranteed for every dataset. | https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html; Details and Holm1979 reference |
| A3_D2_METRIC_VALIDITY_FACTS.md / 1 | SUPPORTED | FAD sample-size bias and differing rates across models/embeddings are reported; do not infer universal finite-sample thresholds. | https://arxiv.org/html/2311.01616v2; Section3.3 |
| A3_D2_METRIC_VALIDITY_FACTS.md / 6 | UNVERIFIED_MINIMUM | The cited sources do not establish the claimed universal N>=1000 requirement. Covariance rank is an algebraic concern distinct from a validated reliability cutoff. Require an exact primary passage or remove the numerical minimum. | https://arxiv.org/html/2311.01616v2 ; https://www.isca-archive.org/interspeech_2019/kilgour19_interspeech.pdf; Gui3.3; Kilgour FAD formulation |
| A3_D2_METRIC_VALIDITY_FACTS.md / 7 | CORRECTION_REQUIRED | The v3 paper describes gammatone/ERB analysis; this does not support the claimed21 Bark bands. The cited ACM venue/DOI must be reconciled with the actual v3 QoMEX paper. | https://arxiv.org/pdf/2004.09584; SectionIII-A, printed p4 |
| A3_D3_REFERENCE_AUDIT.md / 4 | BIB_FIELDS_MATCH | Audiobox title, thirteen-author list, year and v1 identity match the local BibTeX entry and primary paper. This check does not certify its claimed absence of all restoration benchmarks. | https://arxiv.org/html/2502.05139v1; Title/author block; docs/v29/paper_core_references.bib entry tjandra2025audiobox |
| A3_D3_REFERENCE_AUDIT.md / 15 | BIB_FIELDS_MATCH | Implementation Matters title, seven-author list,2020 and ICLR-version note match arXiv and the local BibTeX. | https://arxiv.org/abs/2005.12729; Metadata and comments; engstrom2020implementation |
| A3_D3_REFERENCE_AUDIT.md / 17 | BIB_FIELDS_MATCH | mir_ref author spelling Christos Plachouras, Pablo Alonso-Jimenez, Dmitry Bogdanov agrees with primary metadata and the local BibTeX; workshop identity agrees. Earlier handoff spelling concern is withdrawn. | https://arxiv.org/abs/2312.05994; Metadata/comments/history; plachouras2023mirref |
| A3_D4_ISMIR_REVIEW_AND_REPRO_GUIDELINES.md / 2 | SUPPORTED | ISMIR2026 uses six pages of scientific content including figures/tables. This is not a confirmed2027 rule. | https://ismir2026.ismir.net/authors/author-guidelines; Submission Requirements: Paper Length |
| A3_D4_ISMIR_REVIEW_AND_REPRO_GUIDELINES.md / 3 | SUPPORTED | Additional pages are limited to references and optional ethics/AI statements; acknowledgements only after acceptance. PDF appendices are disallowed. | https://ismir2026.ismir.net/authors/author-guidelines; Submission Requirements: Paper Length and Anonymity |
| A3_D4_ISMIR_REVIEW_AND_REPRO_GUIDELINES.md / 9 | CORRECTION_REQUIRED | Disclosure is not mandatory for every AI use: programming aids and editing-only use are exempt. Literature synthesis/result analysis and substantive methodological use require disclosure. SC203 author-side analysis falls in the latter scope. | https://ismir2026.ismir.net/ai-usage-policy; Authors paragraphs1–2 and FAQ1/3 |
| metric_validity_primary.md / MVP-01 | PARTIAL | Table4 supports PQ correlations0.587 with GT-PQ and0.464 with OVL; Section4.2.2 supports500 samples/100 natural/400 generated and10 raters. It does not prove a global never-tested-on-restoration claim. | https://arxiv.org/html/2502.05139v1; Table4 and Section4.2.2 |
| metric_validity_primary.md / MVP-04 | PARTIAL | The3–10s active-segment advice is in the original paper. It concerns the described silence/averaging issues; the paper also discusses thresholding improvements, so do not claim every v3 tail is unassessable. | https://arxiv.org/pdf/2004.09584; SectionII-B, printed p4 preceding SectionIII |
| metric_validity_primary.md / MVP-10 | SUPPORTED_WITH_QUALIFICATION | Five-team ranking agreement is reported. Objective evaluation used non-blind data and subjective evaluation used different blind data; this is not a paired clip-level validation or a universal metric correlation. | https://arxiv.org/html/2601.04343; Sections2.1–2.2 and3; Tables1–2 |

## One correction round

A3R02 requests targeted corrections and exact source locators. Broad absence claims must be scoped to searched sources; self-reported PASS and17/17 reference MATCH are not C3 findings. Unresolved items stay unverified after this single round.

This is an internal author-side literature audit. It is not an official ISMIR peer review.

## Sole correction-round intake

Imported A3R02_CORRECTIONS.md unchanged; hash and exact three checked claims are in outputs/lanes/c3/provenance/a3_correction_audit.json. ViSQOL gammatone/ERB/QoMEX and ISMIR2026 author AI-use exemptions are supported by reopened primary sources. MVP-04 is supported in substance, but its locators remain wrong: active-segment advice is SectionII-C pp3-4 and silence thresholds SectionIII-D p5 of arXiv2004.09584v1. This also corrects the earlier C3 table locator. No second correction round or blanket certification of other rows.
