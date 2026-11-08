"""Make failed-save feedback visible on the finish page, versioned from v2."""
from common import *
import shutil
ctx=launch('listening-package-v3','scripts/v15/listening_package_v3.py',device='local-packaging')
guard=mutex('listening-preparation')
old=OUT/'local-only/listening-kit-v2';root=OUT/'local-only/listening-kit-v3'
assert not (old/'responses').exists()
shutil.copytree(old,root)
finish=root/'public/lib/webmushra/pages/FinishPage.js'
source=finish.read_text()
needle='    _parent.append(button);'
assert source.count(needle)==1
source=source.replace(needle,needle+'\n    this.errorDiv.attr("role", "status");\n    _parent.append(this.errorDiv);')
finish.write_text(source)
dest=OUT/'listening/package-v3';dest.mkdir()
shutil.copyfile(finish,dest/'FinishPage.js')
manifest=read(OUT/'listening/package/manifest.json')
assert all(sha(root/'public'/r['file'])==r['sha256'] for r in manifest['audio_files'])
put(dest/'result.json',{'utc':now(),'status':'pending_browser_qa','root':str(root),
    'parent':artifact(OUT/'listening/package-v2/result.json'),'originals_preserved':True,
    'audio_files':156,'audio_sha256_unchanged':True,'config_semantics_unchanged':True,
    'final_ui':artifact(finish),'configs':[artifact(p) for p in sorted((root/'public/configs').glob('*.yaml'))],
    'fix':'Upstream errorDiv lived in hidden results popup; append to visible finish page',
    'human_responses':0})
record(ctx,'v15_listening_package_v3',[dest/'result.json',dest/'FinishPage.js'])
