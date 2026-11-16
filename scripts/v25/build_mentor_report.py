"""Document packaging only: reproducible Pandoc PDF and metadata receipt."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    source=Path('docs/v25/BAO_CAO_MENTOR.md');target=source.with_suffix('.pdf')
    assert Path('docs/v25/learn/R1.md').exists()
    command=['pandoc',str(source),'--standalone','--pdf-engine=xelatex','--resource-path=docs/v25','--output='+str(target)]
    result=subprocess.run(command,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    info=subprocess.check_output(['pdfinfo',str(target)],text=True)
    pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1));assert 1<=pages<=14
    fonts=subprocess.check_output(['pdffonts',str(target)],text=True)
    # Keep this receipt separate from scientific results; no metrics are computed here.
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),kind='document_build_only',
        source=str(source),source_sha256=sha(source),pdf=str(target),pdf_sha256=sha(target),
        pdf_bytes=target.stat().st_size,pages=pages,command=command,
        pandoc_version=subprocess.check_output(['pandoc','--version'],text=True).splitlines()[0],
        fonts=fonts.splitlines(),warning_text=result.stderr,draft='chưa đóng M3' in source.read_text(),
        scientific_computation=False)
    Path('outputs/v25/provenance/mentor_report_build.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:receipt[k] for k in ['pages','pdf_bytes','draft','pdf_sha256']}))


if __name__=='__main__':main()
