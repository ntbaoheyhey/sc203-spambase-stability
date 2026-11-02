"""Open primary-source abstracts/metadata; archive provenance, never infer a reading."""
import concurrent.futures
import hashlib
import json
import re
import time
from html import unescape
import requests

OUT = None  # Supplied explicitly; never overwrite the inherited archive.
ARXIV = {
"msr":"2505.21827","xlance":"2602.09042","restoreseparate":"2610.08284",
"msrbench":"2510.10995","challenge":"2601.04343","sisdr":"1811.02508",
"bsroformer":"2309.02612","htdemucs":"2211.08553","moisesdb":"2307.15913",
"demucs":"1909.01174","hybrid":"2111.03600",
"bsrnn":"2209.15174","demucs_waveform":"1911.13254","dfnet":"2110.05588",
"dfnettwo":"2205.05474","speechdemucs":"2006.12847",
"nisqa":"2104.09494","cdpam":"2102.05109","visqol":"2004.09584",
"dnsmos":"2010.15258","scnet":"2401.13276",
}
EXTRA = {
"bss_eval":"https://api.crossref.org/works/10.1109/TSA.2005.858005",
"efron":"https://api.crossref.org/works/10.1214/aos/1176344552",
"wilcoxon":"https://api.crossref.org/works/10.2307/3001968",
"holm":"https://www.jstor.org/stable/4615733",
"musdb":"https://zenodo.org/api/records/3338373",
"mushra":"https://www.itu.int/rec/R-REC-BS.1534/en",
}
def clean(s):
    return re.sub(r"\s+", " ", unescape(re.sub("<[^>]+>", " ", s))).strip()
def fetch(item):
    key,url=item
    start=time.monotonic()
    try:
        response=requests.get(url,timeout=45)
        record={"key":key,"url":url,"resolved_url":response.url,"status":response.status_code,"sha256":hashlib.sha256(response.content).hexdigest(),"elapsed_seconds":time.monotonic()-start}
        response.raise_for_status()
        if key in ARXIV:
            title=re.search(r'<h1[^>]*class="title[^"]*"[^>]*>(.*?)</h1>',response.text,re.S)
            abstract=re.search(r'<blockquote[^>]*class="abstract[^"]*"[^>]*>(.*?)</blockquote>',response.text,re.S)
            record["title"]=clean(title[1]).removeprefix("Title:").strip() if title else ""
            record["abstract"]=clean(abstract[1]).removeprefix("Abstract:").strip() if abstract else ""
            record["authors"]=re.findall(r'<meta name="citation_author" content="([^"]+)"',response.text)
            date=re.search(r'<meta name="citation_date" content="([^"]+)"',response.text)
            record["year"]=date[1][:4] if date else ""
            record["read_scope"]="abstract" if record["abstract"] else "unverified"
        elif "crossref" in url:
            m=response.json()["message"]
            record.update(title=m["title"][0],authors=[" ".join([a.get("given",""),a.get("family","")]) for a in m.get("author",[])],year=str(m["issued"]["date-parts"][0][0]),doi=m["DOI"],abstract=clean(m.get("abstract","")),read_scope="publisher metadata"+(" and abstract" if m.get("abstract") else " only"))
        elif key=="musdb":
            m=response.json()["metadata"]
            record.update(title=m["title"],authors=[a["name"] for a in m["creators"]],year=m["publication_date"][:4],doi=m.get("doi",""),abstract=clean(m.get("description","")),read_scope="dataset description and license",license=m.get("license"),files=response.json().get("files",[]))
        else:
            title=re.search(r"<title[^>]*>(.*?)</title>",response.text,re.S|re.I)
            record.update(title=clean(title[1]) if title else "",abstract=clean(response.text)[:9000],read_scope="landing-page description",year="",authors=[])
        (OUT/(key+".json")).write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n")
        return record
    except Exception as e:
        return {"key":key,"url":url,"error":str(e),"elapsed_seconds":time.monotonic()-start}
if __name__=="__main__":
    raise SystemExit("Legacy fetcher archived; use repair_literature.py and build_literature.py with a fresh --out directory")
    sources=[(k,"https://arxiv.org/abs/"+v) for k,v in ARXIV.items()]+list(EXTRA.items())
    start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records=list(pool.map(fetch,sources))
    (OUT/"index.json").write_text(json.dumps(records,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps([{"key":r["key"],"title":r.get("title"),"scope":r.get("read_scope"),"error":r.get("error")} for r in records],indent=2))
    print("elapsed",time.monotonic()-start)
