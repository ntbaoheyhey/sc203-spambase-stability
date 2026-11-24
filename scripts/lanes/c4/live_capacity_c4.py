"""Read live owned kernel states before admission; never submit or cancel here."""
from datetime import datetime, timezone
import time
from dispatch_io import read_retry_delay
from kaggle_access import authenticate


def capacity_read(call, sleep=time.sleep):
    """Retry read-only transient failures; never skip an unreadable session."""
    from requests.exceptions import ConnectionError, Timeout, HTTPError
    for attempt in range(3):
        try:
            return call()
        except (ConnectionError, Timeout, HTTPError) as error:
            status=getattr(getattr(error,'response',None),'status_code',None)
            if isinstance(error,HTTPError) and status not in [408,429,500,502,503,504]:
                raise
            if attempt==2:
                raise
            sleep(read_retry_delay(error, (15, 45)[attempt]))


def live_capacity(account, api=None, *, sleep=time.sleep):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiGetKernelSessionStatusRequest
    api = api or authenticate(account)
    refs = set()
    for page in range(1, 101):
        rows = capacity_read(lambda: api.kernels_list(mine=True, user=account,
                             page=page, page_size=100),sleep) or []
        refs.update(row.ref for row in rows if (row.ref or '').startswith(account+'/'))
        if not rows:
            break
    else:
        raise RuntimeError('Incomplete live owner inventory; no admission')
    active = []; outside_active = 0
    with api.build_kaggle_client() as client:
        kernels = client.kernels.kernels_api_client
        for ref in sorted(refs):
            # Read every latest session, including queued work, on the same authenticated connection.
            sleep(.25)
            owner, slug = ref.split('/')
            request = ApiGetKernelSessionStatusRequest()
            request.user_name, request.kernel_slug = owner, slug
            status = capacity_read(lambda: kernels.get_kernel_session_status(request), sleep).status.name
            if status in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
                continue
            if not ref.startswith(account+'/sc203-'):
                outside_active += 1
                continue
            details = ApiGetKernelRequest()
            details.user_name, details.kernel_slug = owner, slug
            metadata = capacity_read(lambda: kernels.get_kernel(details), sleep).metadata
            active.append(dict(kernel_ref=ref, status=status,
                enable_gpu=bool(metadata.enable_gpu or metadata.enable_tpu)))
    return dict(observed_utc=datetime.now(timezone.utc).isoformat(), account=account,
        scope='Fully paginated owned kernels; live latest-session API states; includes QUEUED',
        inventory_count=len(refs), pages=page, fully_paginated=True,
        every_listed_status_read=True,
        read_retry_policy='Up to 3 read attempts with 15/45s minimum backoff and Retry-After. Unreadable sessions defer submission.',
        active=active, out_of_scope_active_count=outside_active,
        cpu=sum(not r['enable_gpu'] for r in active)+outside_active,
        gpu=sum(r['enable_gpu'] for r in active)+outside_active,
        out_of_scope_policy='Count conservatively toward both limits; no content or identifiers retained')
