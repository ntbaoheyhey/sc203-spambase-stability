"""Independent H2-G implementation from docs/v30/prereg/H2.md only."""
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import io
import json
from pathlib import Path
import platform
import time
import urllib.request
import zipfile

URL = "https://os.unil.cloud.switch.ch/fma/fma_metadata.zip"
SHA1 = "f0df49ffe5f2a6008d7dc83c6915b31835dfe733"
CLOCKS = {"legacy_nominal": (1323000,882000), "pr5_native": (1320960,880640)}
BINS = ("(0,30]", "(30,60]", "(60,180]", "(180,300]", "(300,inf)")


def sha(path, algo="sha256"):
    h=hashlib.new(algo)
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def counts(length, chunk, stride):
    # Integer ceilings, directly from the prereg formulas.
    original=(length+stride-1)//stride
    needed=1+(max(0,length-chunk)+stride-1)//stride
    return original,needed


def bin_index(seconds):
    for i,edge in enumerate((30,60,180,300)):
        if seconds <= edge:return i
    return 4


def census(tracks_bytes):
    rows=csv.reader(io.StringIO(tracks_bytes.decode("utf-8-sig")))
    header1,header2=next(rows),next(rows)
    duration_col=next(i for i,(a,b) in enumerate(zip(header1,header2))
                      if a=="track" and b=="duration")
    index_row=next(rows)
    if index_row[0] != "track_id":raise ValueError("Unexpected FMA CSV index row")
    seen=set();invalid=[];valid=[]
    for r in rows:
        if not r:continue
        sid=r[0]
        if sid in seen:raise ValueError("Duplicate track ID")
        seen.add(sid)
        try:duration=Decimal(r[duration_col])
        except InvalidOperation:
            invalid.append({"track_id":sid,"reason":"non_numeric"});continue
        if not duration.is_finite() or duration<=0:
            invalid.append({"track_id":sid,"reason":"nonpositive_or_nonfinite"});continue
        length=int((duration*44100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        valid.append((sid,duration,length))
    summaries=[]
    for shift in (-1,0,1):
        for name,(chunk,stride) in CLOCKS.items():
            affected=0;original=0;extra=0;hist=Counter()
            bins=[{"bin":b,"n":0,"affected":0,"calls_original":0,"calls_extra":0} for b in BINS]
            for sid,duration,length in valid:
                a,b=counts(max(1,length+shift*44100),chunk,stride)
                e=a-b
                if e<0:raise ValueError("Coverage count exceeds original")
                original+=a;extra+=e;affected+=int(e>0);hist[e]+=1
                row=bins[bin_index(duration)]
                row["n"]+=1;row["affected"]+=int(e>0)
                row["calls_original"]+=a;row["calls_extra"]+=e
            for row in bins:
                row["affected_fraction"]=row["affected"]/row["n"] if row["n"] else None
            summaries.append({"clock":name,"duration_shift_seconds":shift,
                              "n":len(valid),"affected":affected,
                              "affected_fraction":affected/len(valid),
                              "calls_original":original,"calls_extra":extra,
                              "extra_call_fraction":extra/original,
                              "extra_distribution":dict(hist),"bins":bins})
    return {"unique_ids":len(seen),"valid_durations":len(valid),
            "invalid_durations":invalid,"summaries":summaries}


def main():
    if Path.cwd().parts[:3] != ("/","kaggle","working"):
        raise RuntimeError("Scientific execution is Kaggle-only")
    start=time.monotonic();out=Path("c3-h2g");out.mkdir(exist_ok=True)
    archive=Path("fma_metadata.zip")
    if not archive.exists():urllib.request.urlretrieve(URL,archive)
    if sha(archive,"sha1")!=SHA1:raise ValueError("FMA published SHA1 mismatch")
    with zipfile.ZipFile(archive) as z:
        names=[n for n in z.namelist() if n.endswith("/tracks.csv") or n=="tracks.csv"]
        if len(names)!=1:raise ValueError("Ambiguous tracks.csv")
        data=z.read(names[0])
    result=census(data)
    result.update(status="COMPLETE_C3_H2G_INDEPENDENT",archive_sha1=SHA1,
                  archive_sha256=sha(archive),tracks_sha256=hashlib.sha256(data).hexdigest(),
                  python=platform.python_version(),wall_s=time.monotonic()-start)
    (out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"status":result["status"],"valid_durations":result["valid_durations"]}))


if __name__=="__main__":main()
