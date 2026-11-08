"""Reproduce the historical type mismatch entirely offline, then test a fix."""
from common import *
import ast,importlib.util,importlib.metadata,traceback,types
from unittest.mock import Mock
from dataset_request import private_dataset_request,create_once
from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile
ctx=launch('s1-offline-diagnosis','scripts/v15/diagnose_s1.py')
dest=OUT/'s1-reconcile';dest.mkdir(exist_ok=True)
kp=Path(importlib.util.find_spec('kaggle').origin).parent
sp=Path(importlib.util.find_spec('kagglesdk').origin).parent
p=kp/'models/upload_file.py';source=p.read_text();tree=ast.parse(source)
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='UploadFile')
ns={};exec(compile(ast.Module(body=[cls],type_ignores=[]),'historical_kaggle_upload_file','exec'),ns)
try:
    request=ApiCreateDatasetRequest();request.files=[ns['UploadFile']()]
except TypeError as error:
    reproduced={'error_type':type(error).__name__,'message':str(error),'traceback':redact(traceback.format_exc())}
else:raise AssertionError('Historical failure did not reproduce')
req=private_dataset_request('lquangnhtt','sc203-v15-inputs-s2-20261108','SC203 v15 inputs s2 20261108','MOCK_ONLY_NOT_A_CREDENTIAL')
mock=Mock();mock.create_dataset.return_value=types.SimpleNamespace(error='',ref='lquangnhtt/sc203-v15-inputs-s2-20261108',status='pending')
response=create_once(mock,req);mock.create_dataset.assert_called_once_with(req)
tests=[{'test':'typed_ApiDatasetNewFile','pass':isinstance(req.files[0],ApiDatasetNewFile)},{'test':'private_owner_license','pass':req.is_private and req.owner_slug=='lquangnhtt' and req.license_name=='other'},{'test':'mock_response_one_call','pass':response.status=='pending'}]
for result in [None,types.SimpleNamespace(error='synthetic error')]:
    mock=Mock();mock.create_dataset.return_value=result
    try:create_once(mock,req)
    except RuntimeError:tests.append({'test':'error_no_retry_'+str(result is None),'pass':mock.create_dataset.call_count==1})
    else:raise AssertionError('Failed open')
meta={'id':'aajayagh/sc203-v14-inputs-s1-20261107','title':'SC203 v14 inputs s1 20261107','licenses':[{'name':'other'}],'is_private':True,'file_count':1,'file_type_attempted':'kaggle.models.upload_file.UploadFile','required_type':'kagglesdk.datasets.types.dataset_api_service.ApiDatasetNewFile','blob_token':'<REDACTED; not read>'}
result={'utc':now(),'status':'diagnosed_offline_fix_mock_pass','kaggle_version':importlib.metadata.version('kaggle'),'sdk_distribution':'vendored kagglesdk in installed Kaggle package; standalone distribution metadata absent','sdk_source_sha256':sha(sp/'datasets/types/dataset_api_service.py'),'api_call_intended':'client.datasets.dataset_api_client.create_dataset(ApiCreateDatasetRequest)','historical_evidence':artifact('outputs/v14_20261107T161546Z/new-private-s1/upload-result.json'),'historical_full_traceback':'NOT_RECORDED by v14 catch; unavailable. Following traceback is a new offline reproduction, not recovered historical evidence.','offline_reproduction':reproduced,'metadata_reconstructed_from_script_not_remote':meta,'root_cause_verified_offline':'Legacy Swagger UploadFile assigned to typed SDK files setter; setter raises before create_dataset is called.','secondary_bug':'v14 transport allowlist named CreateDataset but SDK method is ApiCreateDataset; fixed in v15 before s2 upload.','fix_attempts':1,'maximum_fix_attempts':2,'tests':tests,'network_calls':0,'create_calls':0,'mock_create_calls_only':True,'server_side_existence':'pending owner listing','wrapper':artifact('scripts/v15/dataset_request.py')}
put(dest/'offline-diagnosis.json',result)
record(ctx,'v15_s1_offline_diagnosis',[dest/'offline-diagnosis.json'],status='complete')
print(json.dumps({'status':result['status'],'root_cause':result['root_cause_verified_offline'],'tests':tests}))
