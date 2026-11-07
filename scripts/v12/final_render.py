"""Append a typographic manuscript revision and final attested compile."""
from common import *
import re,shutil
ctx=launch('P7_final_render','scripts/v12/final_render.py',120)
source=P('paper/v12/main.tex');s=source.read_text();replacements={
'mở10':'mở 10','văn,7':'văn, 7','từ2024':'từ 2024','split247':'split 247','nguồn,62':'nguồn, 62','v12 commit':'v12 commit ','dùng64':'dùng 64','riêng,5fold':'riêng, 5 fold','test83':'test 83','test128':'test 128','đủ474nguồn':'đủ 474 nguồn','trừ0.10':'trừ 0.10','trial1':'trial 1','ra10':'ra 10','CI10,000':'CI 10,000','trên10so':'trên 10 so','ngưỡng0.10':'ngưỡng 0.10','cảCopy':'cả Copy','vàSonicMaster':'và SonicMaster','trên329':'trên 329','band4/8/16':'band 4/8/16','vẫnNA':'vẫn NA','chưaR2':'chưa R2','dùng128':'dùng 128','cây,depth16':' cây, depth 16','quantile0.25;200bootstrap':'quantile 0.25; 200 bootstrap','Min/max,ngưỡng,CV':'Min/max, ngưỡng, CV','top3interaction vàmarginaltop2':'top 3 interaction và marginal top 2','ởG':'ở G','.48cấu hình inferenceSonicMaster':'. 48 cấu hình inference SonicMaster','từv11':'từ v11','bỏPQ,mel-onlylabel,randomalpha':'bỏ PQ, mel-only label, random alpha','loại5seed':'loại 5 seed','ghiNA':'ghi NA','có10seed':'có 10 seed','covarianceFAD soGram':'covariance FAD so Gram','Holm vàfrontier':'Holm và frontier','choF6':'cho F6','cóattestation':'có attestation','sau403':'sau 403','khôngupload/GPU':'không upload/GPU','sẵn sàngA/A*':'sẵn sàng A/A*','quảR2,held-out,nghe':'quả R2, held-out, nghe','Gói24cặpA/B':'Gói 24 cặp A/B','localQA':'local QA','kiến24người/24clip':'kiến 24 người/24 clip','theoblock':'theo block','cầnpoweranalysis vàconsent':'cần power analysis và consent','ITU1534':'ITU 1534','thủMUSHRA':'thủ MUSHRA','memorySonicMasterT4':'memory SonicMaster T4','PDFtimeout':'PDF timeout'}
for a,b in replacements.items():s=s.replace(a,b)
assert re.findall(r'\d+(?:\.\d+)?',source.read_text())==re.findall(r'\d+(?:\.\d+)?',s)
render=P('paper/v12/render.tex');render.write_text(s);out=OUT/'paper-build-final';out.mkdir()
# Previous auxiliary files seed hyperlink labels without touching the initial build.
for ext in ['aux','out']:
 p=OUT/'paper-build'/('main.'+ext)
 if p.exists():shutil.copyfile(p,out/('render.'+ext))
cmd=['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(out),str(render)];r=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
def scrub(t):return re.sub(r'/(?:Users|System|Library|usr|opt|private|var|tmp)/[^\s()<>\[\]]+','[system-path]',t)
(out/'compiler-output.txt').write_text(scrub(r.stdout))
for p in out.glob('*.log'):p.write_text(scrub(p.read_text(errors='replace')))
pdf=out/'render.pdf';rec={'utc':now(),'source_original':artifact(source),'source_render':artifact(render),'numeric_tokens_identical':True,'change':'spacing only; original source/build retained','exit_code':r.returncode,'pdf':artifact(pdf) if pdf.exists() else None,'warnings':[l for l in scrub(r.stdout).splitlines() if any(w in l for w in ['Overfull','Missing character','Warning'])],'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'child_user_s':resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,'child_system_s':resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime};put(out/'compile-receipt.json',rec);record(ctx,'paper_final_render',{'numeric_tokens_identical':True,'format_only':True},[render,out/'compile-receipt.json',pdf],parent='v12_paper_compile');print('final compile',r.returncode,rec['warnings']);raise SystemExit(r.returncode)
