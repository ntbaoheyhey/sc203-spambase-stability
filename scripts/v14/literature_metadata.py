from common import *
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import requests
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name','').startswith('citation_'):self.meta.setdefault(a['name'],[]).append(a.get('content',''))
ctx=launch('literature-metadata','scripts/v14/literature_metadata.py');dest=OUT/'literature/metadata';dest.mkdir()
rows=read(OUT/'literature/fulltext/index.json')['sources'];ids=[r['id'] for r in rows if r['status']=='fulltext_retrieved' and r['id'][0].isdigit() and r['id']!='2306.14874']
def fetch(i):
 url='https://arxiv.org/abs/'+i;r=requests.get(url,timeout=35);p=Meta();p.feed(r.text);return {'id':i,'url':url,'utc':now(),'http_status':r.status_code,'meta':p.meta,'response_sha256':hashlib.sha256(r.content).hexdigest(),'retry':False}
with ThreadPoolExecutor(max_workers=2) as pool:
 results=list(pool.map(fetch,ids))
for r in results:put(dest/(r['id']+'.json'),r)
put(dest/'index.json',{'sources':results});record(ctx,'v14_literature_metadata',[dest/'index.json'])
