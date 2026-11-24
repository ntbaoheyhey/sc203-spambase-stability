"""Read live owned kernel states before admission; never submit or cancel here."""
from datetime import datetime, timezone
from kaggle_access import authenticate


def live_capacity(account, api=None):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    api = api or authenticate(account)
    refs = set()
    for page in range(1, 101):
        rows = api.kernels_list(mine=True, user=account, page=page, page_size=100) or []
        refs.update(row.ref for row in rows if (row.ref or '').startswith(account+'/'))
        if not rows:
            break
    else:
        raise RuntimeError('Incomplete live owner inventory; no admission')
    active = []; outside_active = 0
    for ref in sorted(refs):
        # Ambiguous/draft/status failures fail closed instead of undercounting.
        status = api.kernels_status(ref).status.name
        if status in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
            continue
        if not ref.startswith(account+'/sc203-'):
            outside_active += 1
            continue
        request = ApiGetKernelRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        with api.build_kaggle_client() as client:
            metadata = client.kernels.kernels_api_client.get_kernel(request).metadata
        active.append(dict(kernel_ref=ref, status=status,
            enable_gpu=bool(metadata.enable_gpu or metadata.enable_tpu)))
    return dict(observed_utc=datetime.now(timezone.utc).isoformat(), account=account,
        scope='Fully paginated owned kernels; live latest-session API states; includes QUEUED',
        inventory_count=len(refs), pages=page, fully_paginated=True,
        active=active, out_of_scope_active_count=outside_active,
        cpu=sum(not r['enable_gpu'] for r in active)+outside_active,
        gpu=sum(r['enable_gpu'] for r in active)+outside_active,
        out_of_scope_policy='Count conservatively toward both limits; no content or identifiers retained')
