"""Typed Kaggle request construction; no authentication or network side effects."""
from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile

def private_dataset_request(account,slug,title,blob_token):
    if account not in ('aajayagh','lquangnhtt') or not slug or '/' in slug:
        raise ValueError('Unapproved account or malformed slug')
    if not isinstance(blob_token,str) or not blob_token:
        raise ValueError('Missing upload token')
    request=ApiCreateDatasetRequest()
    request.owner_slug=account;request.slug=slug;request.title=title
    request.license_name='other';request.is_private=True;request.category_ids=[]
    request.description='Private research inputs; original source licenses apply. Byte-identical locked SC203 archive; no sharing.'
    file=ApiDatasetNewFile();file.token=blob_token
    request.files=[file]
    return request

def create_once(client,request):
    if request.is_private is not True:raise ValueError('Public dataset forbidden')
    response=client.create_dataset(request)
    if response is None:raise RuntimeError('No create response; reconcile, never retry')
    if response.error:raise RuntimeError('Create returned an error; reconcile, never retry')
    return response
