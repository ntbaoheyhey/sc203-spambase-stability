"""Plan source-complete DEV_FIT shards from immutable C3 metadata only."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from guards import ROOT, check_local

C3_COMMIT = "6a6e3847683fc79997ffba6d55fc38b2d407f97d"
C3_DIR = "outputs/lanes/c3/splits_v33/"
EXPECTED = {
    "DEV_FIT.json": "0ecb7c724e050f32d61b739dbef2d1fcf7f843b743cb2d2691a9751f536411fd",
    "DEV_FIT_rows.jsonl": "3c40f1455422084de00e006c1127303f4a4b30b1a674a19390faee03abbb30bc",
}


def main():
    check_local(ROOT)
    blobs = {name: subprocess.check_output(["git", "show", C3_COMMIT+":"+C3_DIR+name])
             for name in EXPECTED}
    assert all(hashlib.sha256(blobs[name]).hexdigest() == digest for name, digest in EXPECTED.items())
    cohort = json.loads(blobs["DEV_FIT.json"])
    rows = [json.loads(line) for line in blobs["DEV_FIT_rows.jsonl"].splitlines()]
    anchors = cohort["anchors"]
    source_ids = [row["source_id"] for row in anchors]
    assert cohort["split"] == "DEV_FIT" and len(source_ids) == len(set(source_ids)) == 150
    assert len(rows) == len({row["row_id"] for row in rows}) == 1050
    assert all(row["split"] == "DEV_FIT" and row["inner_split"] == "train" for row in rows)
    by_source = {source: [row for row in rows if row["source_id"] == source] for source in source_ids}
    assert set(row["source_id"] for row in rows) == set(source_ids)
    assert all(len(items) == 7 for items in by_source.values())
    vocal = [row["source_id"] for row in anchors if row["vocal_label"] == "vocal"]
    assert len(vocal) == 84
    plans = []
    for arm, sources, source_limit in (("BLEND_M1", source_ids, 4), ("POST", source_ids, 1), ("D3", vocal, 1)):
        shards = []
        for offset in range(0, len(sources), source_limit):
            shard_sources = sources[offset:offset+source_limit]
            shard_rows = [row for source in shard_sources for row in by_source[source]]
            entry = dict(index=len(shards)+1, source_ids=shard_sources,
                         pair_ids=[row["row_id"] for row in shard_rows], n_pairs=len(shard_rows),
                         row_metadata_sha256=[row["metadata_row_sha256"] for row in shard_rows])
            if arm != "D3":
                entry["waveform_payload_bytes_estimate"] = len(shard_rows)*1320960*2*4*(12 if arm == "BLEND_M1" else 1)
            shards.append(entry)
        flattened = [pair for shard in shards for pair in shard["pair_ids"]]
        assert len(flattened) == len(set(flattened)) == len(sources)*7
        plans.append(dict(arm=arm, source_limit=source_limit, n_sources=len(sources),
                          n_pairs=len(flattened), n_shards=len(shards), shards=shards))
    record = dict(schema="sc203-c4-shard-plan-v1", created_utc=datetime.now(timezone.utc).isoformat(),
                  c3_commit=C3_COMMIT, c3_metadata_sha256=EXPECTED,
                  source_order="C3 DEV_FIT anchor order; retain all seven variants per source",
                  split="DEV_FIT", official_split="train", plans=plans,
                  waveform_ready=False, submission_ready=False, audio_reads=0,
                  scope="Metadata plan only; no waveform/model/metric access or admission",
                  primary_groups=dict(Counter(row["primary_group"] for row in anchors)))
    target = ROOT/"outputs/lanes/c4/provenance/dev_fit_shards_v33.json"
    raw = json.dumps(record, indent=2)+"\n"
    assert len(raw.encode()) < 2_000_000
    target.write_text(raw)
    print(json.dumps(dict(plan=str(target.relative_to(ROOT)), sha256=hashlib.sha256(raw.encode()).hexdigest(),
                          arms=[{k: arm[k] for k in ("arm", "n_sources", "n_pairs", "n_shards")} for arm in plans],
                          audio_reads=0, submission_ready=False)))


if __name__ == "__main__":
    main()
