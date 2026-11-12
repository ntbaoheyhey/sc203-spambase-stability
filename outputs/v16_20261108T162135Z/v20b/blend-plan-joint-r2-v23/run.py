import hashlib,json,lzma,sys
from pathlib import Path
assert not Path("STOP").exists()
parts=[{'index': 0, 'count': 3, 'file_name': 'joint-payload-00.bin', 'sha256': '2e335cd34b3e6d9c360728daabe829916a03a2704b23ed2df303be3c6c5356ea', 'bytes': 500000, 'payload_sha256': '1d572cc1e8ac2eecb6ff0ce379ac9c4d130ee342a87ad6d51423f98ce499c656', 'compressed_sha256': '78926fb673ab626ee1dce1db29d5f156cbd401b1b4dadf24da6181162405b94e', 'official_split': 'train', 'metric_calls': 0, 'ref': 'lquangnhtt/sc203-v20-blend-plan-bytes-01-v23-20261110', 'folder': 'outputs/v16_20261108T162135Z/v20b/blend-plan-bytes-01-v23'}, {'index': 1, 'count': 3, 'file_name': 'joint-payload-01.bin', 'sha256': '0c2b0d813bc421806b134dc1a476f00d80a3ea2fa2471bd574c24c3def86d242', 'bytes': 500000, 'payload_sha256': '1d572cc1e8ac2eecb6ff0ce379ac9c4d130ee342a87ad6d51423f98ce499c656', 'compressed_sha256': '78926fb673ab626ee1dce1db29d5f156cbd401b1b4dadf24da6181162405b94e', 'official_split': 'train', 'metric_calls': 0, 'ref': 'lquangnhtt/sc203-v20-blend-plan-bytes-02-v23-20261110', 'folder': 'outputs/v16_20261108T162135Z/v20b/blend-plan-bytes-02-v23'}, {'index': 2, 'count': 3, 'file_name': 'joint-payload-02.bin', 'sha256': 'fa4ba51c83735fd673f473c9ec521d6a6b6336bafcd7c4b45a1330a3890683ee', 'bytes': 433720, 'payload_sha256': '1d572cc1e8ac2eecb6ff0ce379ac9c4d130ee342a87ad6d51423f98ce499c656', 'compressed_sha256': '78926fb673ab626ee1dce1db29d5f156cbd401b1b4dadf24da6181162405b94e', 'official_split': 'train', 'metric_calls': 0, 'ref': 'lquangnhtt/sc203-v20-blend-plan-bytes-03-v23-20261110', 'folder': 'outputs/v16_20261108T162135Z/v20b/blend-plan-bytes-03-v23'}]
chunks=[]
for part in parts:
 matches=list(Path("/kaggle/input").rglob(part["file_name"]))
 assert len(matches)==1,"Missing or ambiguous original metadata fragment"
 data=matches[0].read_bytes()
 assert len(data)==part["bytes"] and hashlib.sha256(data).hexdigest()==part["sha256"]
 receipt=json.loads((matches[0].parent/"result.json").read_text())
 assert receipt["status"]=="COMPLETE_ORIGINAL_JSON_TRANSPORT_FRAGMENT"
 assert all(receipt[k]==part[k] for k in ("index","count","sha256","payload_sha256","compressed_sha256"))
 chunks.append(data)
data=b"".join(chunks)
assert hashlib.sha256(data).hexdigest()=='78926fb673ab626ee1dce1db29d5f156cbd401b1b4dadf24da6181162405b94e'
raw=lzma.decompress(data)
assert hashlib.sha256(raw).hexdigest()=='1d572cc1e8ac2eecb6ff0ce379ac9c4d130ee342a87ad6d51423f98ce499c656'
bundle=json.loads(raw)
print("VERIFIED_ORIGINAL_JOINT_PAYLOAD",flush=True)
for name,source in bundle["files"].items():
 p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
sys.path.insert(0,str(Path.cwd()))
import time
started=time.monotonic()
from offline_bootstrap_worker import main as bootstrap
bootstrap(bundle["spec"]["offline_bootstrap"])
from joint_request_plan_worker_v23 import main
main(bundle["spec"],started)
