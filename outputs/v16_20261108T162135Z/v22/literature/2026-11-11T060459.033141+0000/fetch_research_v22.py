"""Read-only primary-source retrieval for v22; preserve every prior cache."""
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import shutil
import sys
from urllib.request import Request, urlopen

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.skip += 1
        if tag in ('p', 'div', 'section', 'h1', 'h2', 'h3', 'h4', 'li', 'tr'):
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


reenter()
progress('PRE-STEP v22/V.5 full-text retrieval: authority=single v22 authorization and 5e; duplicate check=original literature cache reused, no metrics/models/jobs; account=none, GPU=0. Retrieve missing AudioGAR and Transfer VAE primary texts; retain PGSR and audio-restoration sources without downloading them again.')
cache = Path('.qa/v21/research')
sources = {
    'audiogar-v22': 'https://arxiv.org/html/2610.05691v1',
    'tvt-v22': 'https://arxiv.org/html/2507.20291v1',
    'pgsr': 'https://arxiv.org/html/2608.09133v2',
    'latentflowsr': 'https://arxiv.org/html/2604.09188v2',
    'ditse': 'https://arxiv.org/html/2504.09381v2',
    'lbm': 'https://arxiv.org/html/2509.17609',
    'sonicmaster': 'https://arxiv.org/html/2508.03448',
    'stablesr': 'https://arxiv.org/html/2305.07015v4',
}
dest = Path('outputs/v16_20261108T162135Z/v22/literature')/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
shutil.copyfile(__file__, dest/'fetch_research_v22.py')
rows = []
for key, url in sources.items():
    assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
    row = dict(key=key, url=url, accessed_utc=utc())
    path = cache/(key+'.html')
    try:
        if path.exists():
            data = path.read_bytes()
            row['cache_reused'] = True
        else:
            with urlopen(Request(url, headers={'User-Agent': 'SC203-literature/1.0'}), timeout=25) as response:
                data = response.read(4_000_001)
                assert len(data) <= 4_000_000 and response.status == 200
                row['http_status'] = response.status
            with path.open('xb') as stream:
                stream.write(data)
        parser = Text()
        parser.feed(data.decode('utf-8'))
        rendered = '\n'.join(s.strip() for s in ''.join(parser.parts).splitlines() if s.strip())+'\n'
        plain = cache/(key+'.txt')
        if plain.exists():
            assert plain.read_text() == rendered
        else:
            with plain.open('x') as stream:
                stream.write(rendered)
        row.update(status='RETRIEVED_NOT_YET_READ', bytes=len(data), sha256=sha(path), path=str(path), text_path=str(plain), text_sha256=sha(plain))
    except Exception as exc:
        row.update(status='UNAVAILABLE', error_type=type(exc).__name__, error=str(exc))
    rows.append(row)
    print(json.dumps(row), flush=True)
(dest/'sources.json').write_text(json.dumps(rows, indent=2)+'\n')
progress('RESULT v22/V.5 primary texts cached; method and novelty claims require reading, not retrieval alone; evidence='+str(dest/'sources.json'))
checkpoint('v22 retrieve primary decoder research', 'Read the full cached AudioGAR/PGSR/TVT texts; finish evidence-tagged research and matched DFT preparation while collecting original extension scorers.', [dest])
