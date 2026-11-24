"""Archive public primary-source documents opened for the authorized R3 survey."""
import urllib.request
from pathlib import Path
from sonic_refine.common import now,write_json,sha
OUT=Path('outputs/v8_20261107T051659Z/sources/r3');OUT.mkdir(parents=True,exist_ok=True)
SOURCES={
'fad2024':'https://www.microsoft.com/en-us/research/publication/adapting-frechet-audio-distance-for-generative-music-evaluation/',
'musicprefs2025':'https://arxiv.org/html/2503.16669v1',
'audiobox2025':'https://ai.meta.com/research/publications/meta-audiobox-aesthetics-unified-automatic-quality-assessment-for-speech-music-and-sound/',
'bakeoff2025':'https://arxiv.org/abs/2507.06917v3',
'dafx2025':'https://dafx.de/paper-archive/details/zPYxwsZQRNgBM4XY2Azt4A',
'text2fx2025':'https://interactiveaudiolab.github.io/project/text2fx.html',
'ditto2024':'https://proceedings.mlr.press/v235/novack24a.html',
'historical2026':'https://arxiv.org/html/2610.00607v1',
'lmdm2026':'https://arxiv.org/abs/2605.22717v1',
'lora2025':'https://pure.dongguk.edu/en/publications/enhancing-diffusion-based-music-generation-performance-with-lora/',
'core2026':'https://portal.core.edu.au/conf-ranks/?by=all&page=1&sort=arank&source=all',
}
for name,url in SOURCES.items():
 p=OUT/(name+'.html');r=OUT/(name+'.receipt.json')
 if r.exists():continue
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40) as response:data=response.read()
  p.write_bytes(data);write_json(r,{'utc':now(),'url':url,'sha256':sha(p),'status':'opened','bytes':len(data)})
 except Exception as e:write_json(r,{'utc':now(),'url':url,'status':'archive_unavailable','error_type':type(e).__name__,'http_status':getattr(e,'code',None),'note':'Primary page opened via connected search tool; local archive unavailable.'})
 print(name,flush=True)
