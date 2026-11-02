"""Clone only the exact reviewed upstream revisions."""
from pathlib import Path
import json
import subprocess

root=Path(__file__).resolve().parents[1]
pins=json.loads((root/'configs/artifact_pins.json').read_text())
for name,repo in [('music-source-restoration','yongyizang/music-source-restoration'),('xlance-msr','ModistAndrew/xlance-msr')]:
    dst=root/'third_party'/name;dst.parent.mkdir(exist_ok=True)
    rev=pins[name+'_git_commit']
    if not dst.exists():
        subprocess.run(['git','init',str(dst)],check=True)
        subprocess.run(['git','-C',str(dst),'remote','add','origin','https://github.com/'+repo+'.git'],check=True)
        subprocess.run(['git','-C',str(dst),'fetch','--depth','1','origin',rev],check=True)
        subprocess.run(['git','-C',str(dst),'checkout','--detach',rev],check=True)
    current=subprocess.check_output(['git','-C',str(dst),'rev-parse','HEAD'],text=True).strip()
    if current!=rev: raise RuntimeError(f'{name}: expected {rev}, found {current}. Preserve local changes and use a fresh folder.')
    print(name,current)
