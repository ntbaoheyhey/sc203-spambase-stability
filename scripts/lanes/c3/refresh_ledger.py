"""Refresh provenance inventory while retaining exact unchanged semantic lines."""
from collections import defaultdict, Counter
import csv
import hashlib
import json
import re
import subprocess
import sys
import audit_provenance as audit
from guard_c3 import ROOT, guard


def main():
    guard()
    path=ROOT/'docs/lanes/c3/CLAIMS_LEDGER.csv'
    old_raw=path.read_bytes()
    with path.open() as stream:
        old=list(csv.DictReader(stream))
    receipt=json.loads((ROOT/'outputs/lanes/c3/provenance/v1_initial_audit.json').read_text())
    old_docs={}
    for item in receipt['documents']:
        raw=subprocess.check_output(['git','show',receipt['source_head']+':'+item['source_file']],cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest()==item['source_sha256'],item['source_file']
        old_docs[item['source_file']]=raw.decode().splitlines()
    prior=defaultdict(list)
    for row in old:
        if row['status']=='NOT_TRACEABLE':continue
        line=old_docs[row['source_file']][int(row['source_line'])-1]
        position=row['claim_id'].rsplit('-N',1)[1]
        prior[(row['source_file'],line,position,row['value'])].append(row)
    audit.DOCS=sorted(set(audit.DOCS+[ROOT/'docs/v32/PAPER_READING_COPY.md']))
    sys.argv=[sys.argv[0],'--released-test60']
    audit.main()
    with path.open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;current=list(reader)
    docs={row['source_file']:(ROOT/row['source_file']).read_text().splitlines() for row in current}
    carried=[]
    for row in current:
        line=docs[row['source_file']][int(row['source_line'])-1]
        key=(row['source_file'],line,row['claim_id'].rsplit('-N',1)[1],row['value'])
        candidates=prior.get(key,[])
        if len(candidates)!=1:continue
        previous=candidates[0]
        for name in ['evidence_file','expected_sha256','status','claim_type','notes','evidence_pointer']:
            row[name]=previous[name]
        carried.append(dict(old_id=previous['claim_id'],new_id=row['claim_id']))
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(current)
    out=dict(previous_ledger_sha256=hashlib.sha256(old_raw).hexdigest(),
        previous_source_head=receipt['source_head'],carried=carried,
        basis='Exact unchanged full source line, numeric position and token; unique mapping only',
        science_executed_locally=False,status_counts=dict(Counter(r['status'] for r in current)))
    (ROOT/'outputs/lanes/c3/provenance/ledger_refresh.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(carried=len(carried),status_counts=out['status_counts'])))


if __name__=='__main__':main()
