"""Bounded source retrieval, no credentials; HTTP errors are retained, never retried."""
from common import *
import requests
import html
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor

IDS=['2602.23958', '2601.19702', '2507.06917', '2409.08514', '2502.15602', '2610.00607', '2508.02391', '2410.17589']
EXTRA=[('cadenza2026', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12858752/'), ('dcase2025-impressions', 'https://dcase.community/documents/workshop2025/proceedings/DCASE2025Workshop_Nishijima_49.pdf'), ('mistuning2024', 'https://www.nature.com/articles/s44271-024-00141-1'), ('pyloudnorm2021', 'https://csteinmetz1.github.io/pyloudnorm-eval/paper/pyloudnorm_preprint.pdf'), ('torch-numerical', 'https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html'), ('torch-randomness', 'https://docs.pytorch.org/docs/2.8/notes/randomness.html'), ('fad-adaptation', 'https://arxiv.org/html/2311.01616v2')]
class Extract(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style']:self.skip+=1
        if tag in ['h1','h2','h3','p','section','div','li']:self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ['script','style']:self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)

def main():
    ctx=launch('literature-fulltext-repair1','scripts/v15/fetch_literature_repair1.py', device='network-read')
    dest=OUT/'literature/fulltext';dest.mkdir(parents=True);raw=OUT/'local-only/literature';raw.mkdir()
    def fetch(job):
        ident,url=job;stop();receipt={'id':ident,'url':url,'utc':now(),'automatic_retries':0}
        try:
            response=requests.get(url,timeout=45);receipt['http_status']=response.status_code;receipt['final_url']=response.url
            receipt['response_sha256']=hashlib.sha256(response.content).hexdigest()
            with (raw/(ident+'.bin')).open('xb') as f:f.write(response.content)
            if response.status_code!=200:receipt['status']='blocked_http';return receipt
            if response.content.startswith(b'%PDF'):
                pdf=raw/(ident+'.pdf')
                with pdf.open('xb') as f:f.write(response.content)
                textpath=raw/(ident+'.txt');p=subprocess.run(['pdftotext','-layout',str(pdf),str(textpath)],capture_output=True,text=True)
                assert p.returncode==0
                content=textpath.read_text();receipt['format']='pdf_fulltext';receipt['title']='metadata requires manual check'
            else:
                parser=Extract();parser.feed(response.text);content=''.join(parser.parts);receipt['format']='html'
                title=re.search(r'<title>(.*?)</title>',response.text,re.S);receipt['title']=html.unescape(title.group(1)) if title else ''
                receipt['authors']=re.findall(r'<meta\s+name="citation_author"\s+content="([^"]+)"',response.text)
                receipt['sections']=[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>',response.text,re.S)]
                with (raw/(ident+'.txt')).open('x') as f:f.write(content)
            receipt['text_chars']=len(content);receipt['text_sha256']=sha(raw/(ident+'.txt'));receipt['local_text']=str(raw/(ident+'.txt'))
            receipt['status']='fulltext_retrieved' if len(content)>10000 else 'not_verified_fulltext'
            receipt['reviewed']=False
        except Exception as e:receipt.update(status='failed',error_type=type(e).__name__,reason=redact(str(e)))
        return receipt
    jobs=[(i,'https://arxiv.org/html/'+i) for i in IDS]+EXTRA
    results=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for r in pool.map(fetch,jobs):
            put(dest/(r['id']+'.json'),r);results.append(r);print(r['id'],r['status'],r.get('title','')[:110],flush=True)
    put(dest/'index.json',{'utc':now(),'sources':results,'scope':'retrieval, not yet substantive review; local fulltexts not published'})
    record(ctx,'v15_literature_fulltext_repair1',[dest/'index.json']+list(dest.glob('*.json')),status='retrieved')
if __name__=='__main__':main()
