# Original validation figure publication

The completed-validation review pins both the published PNG and its original
Matplotlib SVG. Earlier publication checks rejected spaces in SVG path data,
so the optional SVG stayed local. This left that reviewed export unavailable
from a fresh checkout even though the PNG and numerical report were delivered.

The original SVG is now included unchanged. A `.gitattributes` rule applies
only to `docs/v16/figures/validation_importance.svg`, preserving its original
bytes and treating its generated path whitespace as intentional. This uses
the repository's existing convention for a hash-pinned scientific SVG. All
other staged text retains the ordinary whitespace check. No rendering,
numerical result, review receipt or model source changed.

`validation-figure-publication/` under the v16 output root verifies all three
original reviewed outputs and the exact file attributes. The earlier rejected
publication receipts remain intact. This is artifact delivery, not new
scientific validation or permission to freeze a candidate.
