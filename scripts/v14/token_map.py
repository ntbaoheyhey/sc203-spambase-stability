"""Project usernames only; credential values are never emitted or persisted."""
from common import *
ctx=launch('token-map-local','scripts/v14/token_map.py')
excluded={'Library','.Trash','node_modules','.git'}; errors=[]; found=[]; home=Path.home()
def onerror(e): errors.append(type(e).__name__)
for base,dirs,files in os.walk(home,onerror=onerror,followlinks=False):
 dirs[:]=[n for n in dirs if n not in excluded]
 if 'kaggle.json' not in files: continue
 p=Path(base)/'kaggle.json'
 try:
  # The only retained/projected field is username. No key lookup occurs.
  username=json.loads(p.read_text()).get('username')
  found.append({'path':redact(str(p)),'username':username,'label':'SC203' if username in ('aajayagh','lquangnhtt') else 'OTHER-DO-NOT-USE'})
 except (OSError,ValueError) as e: errors.append(type(e).__name__)
 stop()
profile=home/'.config/sc203/kaggle-profiles.json';profiles=json.loads(profile.read_text());approved=[]
for account in ('aajayagh','lquangnhtt'):
 meta=profiles.get('accounts',{}).get(account,{})
 name=meta.get('token_file'); assert name and Path(name).name==name
 p=profile.parent/name
 approved.append({'username_label':account,'directory':'<HOME>/.config/sc203','token_filename':name,'format':'SC203 bearer profile','exists':p.exists(),'mode':oct(p.stat().st_mode&0o777),'mtime_utc':dt.datetime.fromtimestamp(p.stat().st_mtime,dt.timezone.utc).isoformat(),'label':'SC203'})
default=next((r['username'] for r in found if r['path']=='<HOME>/.kaggle/kaggle.json'),None)
put(OUT/'token-map.json',{'utc':now(),'projected_kaggle_json_fields':['username'],'files':found,'excluded':sorted(excluded),'errors':errors,'default_username':default,'default_exists':(home/'.kaggle/kaggle.json').exists(),'approved_profiles':approved,'profile_mtime_utc':dt.datetime.fromtimestamp(profile.stat().st_mtime,dt.timezone.utc).isoformat(),'credential_values_output':False,'remote_calls':0,'historical_owner_evidence':artifact(V12/'remote-reconcile.json')})
lines=['# TOKEN_MAP v14','',f'Đối chiếu local: `{OUT}/token-map.json`. Chỉ chiếu trường username; không xuất, sao chép, sửa hoặc di chuyển key/token. Mọi lệnh Kaggle mới đặt KAGGLE_CONFIG_DIR tường minh.','', '| Nguồn | Username | Nhãn |','|---|---|---|']
for r in found:lines.append(f"| `{r['path']}` | {r['username']} | {r['label']} |")
for r in approved:lines.append(f"| `{r['directory']}/{r['token_filename']}` | {r['username_label']} (nhãn profile) | SC203 |")
lines+=['','## Verified — Đã xác minh',f'- Token legacy mặc định: '+('không có kaggle.json; không gán chủ sở hữu giả.' if default is None else str(default)),f'- Lượt quét có {len(errors)} lỗi quyền/đọc; không khẳng định các vị trí không đọc được trống. Không gọi API tài khoản OTHER.','- Receipt v12 xác minh username aajayagh qua IntrospectToken trước metadata 403 lúc 14:40:05Z. Helper tại commit v12 dùng bearer profile SC203, không dựa token mặc định.','- mtime credential/profile đều trước lỗi v12; chưa có bằng chứng credential đã thay đổi. Không được dùng C.1 để gọi lại ref cũ bằng cùng token.','', '## Assumed — Chưa xác minh','- Nhãn local lquangnhtt cần xác minh remote trước API phụ thuộc.','- Nguyên nhân 403 cụ thể chưa xác minh. Giả thuyết token mặc định khác chủ KHÔNG được bằng chứng hiện có ủng hộ.','- Nhánh NEW_PRIVATE_REF chỉ xem xét với receipt owner-token 403 cho đúng shard; giữ nguyên ref/intent cũ.']
(DOCS/'TOKEN_MAP.md').write_text('\n'.join(lines)+'\n')
record(ctx,'v14_token_map',[OUT/'token-map.json'])
print(json.dumps({'status':'complete','default_present':default is not None,'approved_profiles':[r['username_label'] for r in approved],'remote_calls':0}))
