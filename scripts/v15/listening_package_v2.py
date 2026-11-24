"""Version the delivery package to fix observed parser and save-feedback bugs."""
from common import *
import shutil
import yaml

ctx=launch('listening-package-v2','scripts/v15/listening_package_v2.py',device='local-packaging')
guard=mutex('listening-preparation')
old=OUT/'local-only/listening-kit';root=OUT/'local-only/listening-kit-v2'
assert not (old/'responses').exists()
shutil.copytree(old,root,ignore=shutil.ignore_patterns('configs'))
configs=root/'public/configs';configs.mkdir()
fixed=[]
for entry in read(OUT/'listening/package/config-repair/result.json')['configs']:
    path=Path(entry['repaired']['path']); assert sha(path)==entry['repaired']['sha256']
    name=path.name.replace('_compat','')
    shutil.copyfile(path,configs/name);fixed.append(artifact(configs/name))
sender=root/'public/lib/webmushra/business/DataSender.js'
source=sender.read_text(); assert 'if(httpReq.responseText' in source
source=source.replace('  if(httpReq.responseText', '  this.lastStatus = httpReq.status;\n  if(httpReq.responseText')
sender.write_text(source)
finish=root/'public/lib/webmushra/pages/FinishPage.js'
source=finish.read_text()
old_message='this.errorDiv.text("An error occured while sending your data to the server! Please contact the experimenter.");'
assert old_message in source
source=source.replace(old_message,'''this.errorDiv.text(this.dataSender.lastStatus === 409
      ? "Chế độ xem thử: không lưu dữ liệu. / Preview mode: no data saved."
      : "Không lưu được dữ liệu; hãy báo người phụ trách. / Data not saved; contact the operator.");''')
source=source.replace('  clearInterval(this.interval);\n};','  clearInterval(this.interval);\n  return err !== true;\n};',1)
old_button='      this.sendResults();\n\n      $("#popupDialog").popup("open");'
assert old_button in source
source=source.replace(old_button,'      if (this.sendResults()) { $("#popupDialog").popup("open"); }')
finish.write_text(source)
audio=read(OUT/'listening/package/manifest.json')['audio_files']
assert all(sha(root/'public'/r['file'])==r['sha256'] for r in audio)
dest=OUT/'listening/package-v2';dest.mkdir()
for p in [sender,finish]:shutil.copyfile(p,dest/p.name)
for p in configs.glob('*.yaml'):shutil.copyfile(p,dest/p.name)
put(dest/'result.json',{'utc':now(),'status':'built_pending_browser_qa','root':str(root),
    'supersedes_delivery_package':str(old),'originals_preserved':True,'audio_files':len(audio),
    'audio_sha256_unchanged':True,'config_semantics_unchanged':True,
    'configs':fixed,'patches':[artifact(sender),artifact(finish)],
    'bugs':['YAML.js compact nested sequence parsed as string',
            'Upstream FinishPage showed thank-you popup even after backend HTTP409'],
    'human_responses':0})
record(ctx,'v15_listening_package_v2',list(dest.iterdir()))
print('Versioned package built; original audio/configs/source preserved')
