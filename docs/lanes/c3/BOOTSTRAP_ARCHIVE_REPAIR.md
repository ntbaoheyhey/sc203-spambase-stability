# C3 account bootstrap archive repair

Cementtttt has authenticated inventory and private input-access receipts, but its two bootstrap attempts failed. It is therefore not READY; dispatcher correctly skips its scientific packages. The routing receipt's verified-account wording referred only to inventory, not completed bootstrap. Fourteen routed packages retain their existing account metadata; none of cementtttt's science packages has been submitted.

The preserved r1 log reports no loose wheel files. The preserved r2 log fails inside the ZIP branch because no member ends in .whl. Original SC203 infrastructure a_stage_worker.py and the pinned scorer spec identify the outer offline-wheels.bin as TAR, size25876480 and SHA2569d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352.

A small synthetic infrastructure fixture demonstrates that a TAR containing a wheel ZIP can also pass zipfile.is_zipfile. This explains the observed r2 control flow; the actual remote bundle still requires verification. Remedy2 reads the contractually specified TAR directly and checks its full size/hash, safe member paths, and every expected wheel size/hash without extraction. Original failed attempts remain preserved. No model, waveform, scientific calculation or metric installation is performed.

Fresh CPU bootstrap r3 must be committed/pushed and pass on Kaggle before a local C3 account-pool READY receipt is written. Lease, full live inventory, private-version and capacity guards remain active. The two unreadable accounts remain held. If this remedy fails, preserve its evidence and diagnose before any final remedy; never bypass readiness.
