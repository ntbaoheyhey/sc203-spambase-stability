"""Read live owned kernel states before admission; never submit or cancel here."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import time
from kaggle_access import authenticate, metadata_client


def retry_after_seconds(response, fallback):
    value = response.headers.get('Retry-After') if response is not None else None
    if not value:
        return fallback
    try:
        delay = float(value)
    except ValueError:
        try:
            delay = (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            return fallback
    if delay > 300:
        raise RuntimeError('Server requested a long read cooldown; preserve state and defer')
    return max(fallback, delay)


def bounded_sleep(delay, sleep=time.sleep):
    while delay > 0:
        step = min(60, delay)
        sleep(step)
        delay -= step


def read_only_retry(call, *, sleep=time.sleep):
    """Retry transient reads only; unreadable/ambiguous refs remain fatal."""
    from requests.exceptions import ConnectionError, Timeout, HTTPError
    for attempt in range(4):
        try:
            return call()
        except (ConnectionError, Timeout, HTTPError) as error:
            status=getattr(getattr(error, 'response', None), 'status_code', None)
            if isinstance(error, HTTPError) and status not in {408,429,500,502,503,504}:
                raise
            if attempt==3:
                raise
            fallback = [15,30,60][attempt] if status == 429 else [5,15,30][attempt]
            bounded_sleep(retry_after_seconds(getattr(error, 'response', None), fallback), sleep)


def live_capacity(account, api=None, *, sleep=time.sleep, clock=time.monotonic):
    from kagglesdk.kernels.types.kernels_api_service import (
        ApiGetKernelRequest, ApiGetKernelSessionStatusRequest, ApiListKernelsRequest)
    from kagglesdk.kernels.types.kernels_enums import KernelsListViewType, KernelsListSortType
    api = api or authenticate(account)
    previous_read = None
    def read(call):
        # Full inventories can contain hundreds of old kernels. Keep their
        # authoritative reads sequential and paced rather than burst the API.
        nonlocal previous_read
        if previous_read is not None:
            bounded_sleep(max(0, 1.0 - (clock() - previous_read)), sleep)
        value = read_only_retry(call, sleep=sleep)
        previous_read = clock()
        return value
    refs = set()
    active = []; outside_active = 0
    with metadata_client(api) as client:
        kernels = client.kernels.kernels_api_client
        listing = ApiListKernelsRequest()
        listing.group, listing.user, listing.page_size = KernelsListViewType.PROFILE, account, 100
        listing.language = listing.kernel_type = listing.output_type = 'all'
        listing.sort_by = KernelsListSortType.HOTNESS
        for page in range(1, 101):
            listing.page = page
            rows = read(lambda: kernels.list_kernels(listing)).kernels or []
            refs.update(row.ref for row in rows if (row.ref or '').startswith(account+'/'))
            if not rows:
                break
        else:
            raise RuntimeError('Incomplete live owner inventory; no admission')
        print('Reading live states for', len(refs), 'owned kernels on', account, flush=True)
        for ref in sorted(refs):
            request = ApiGetKernelSessionStatusRequest()
            request.user_name, request.kernel_slug = ref.split('/')
            status = read(lambda: kernels.get_kernel_session_status(request)).status.name
            if status in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
                continue
            if not ref.startswith(account+'/sc203-'):
                outside_active += 1
                continue
            details = ApiGetKernelRequest()
            details.user_name, details.kernel_slug = request.user_name, request.kernel_slug
            metadata = read(lambda: kernels.get_kernel(details)).metadata
            active.append(dict(kernel_ref=ref, status=status,enable_gpu=bool(metadata.enable_gpu or metadata.enable_tpu)))
    return dict(observed_utc=datetime.now(timezone.utc).isoformat(), account=account,
        scope='Fully paginated owned kernels; live latest-session API states; includes QUEUED',
        inventory_count=len(refs), pages=page, fully_paginated=True,
        active=active, out_of_scope_active_count=outside_active,
        cpu=sum(not r['enable_gpu'] for r in active)+outside_active,
        gpu=sum(r['enable_gpu'] for r in active)+outside_active,
        out_of_scope_policy='Count conservatively toward both limits; no content or identifiers retained')
