"""Read live owned kernel states before admission; never submit or cancel here."""
from datetime import datetime, timezone
import json
import time
from kaggle_access import authenticate


class ReadThrottle:
    """Pace GETs and retry transient reads only; never retry a save."""
    def __init__(self, interval=1.1, sleep=time.sleep, clock=time.monotonic):
        self.interval = interval
        self.sleep, self.clock = sleep, clock
        self.last = None
        self.retries = 0

    def __call__(self, read):
        from requests.exceptions import ConnectionError, Timeout, HTTPError
        for attempt in range(4):
            if self.last is not None:
                delay = self.interval - (self.clock() - self.last)
                if delay > 0:
                    self.sleep(delay)
            self.last = self.clock()
            try:
                return read()
            except (ConnectionError, Timeout, HTTPError) as error:
                response = getattr(error, 'response', None)
                status = getattr(response, 'status_code', None)
                if isinstance(error, HTTPError) and status not in {408, 429, 500, 502, 503, 504}:
                    raise
                if attempt == 3:
                    raise RuntimeError('Live capacity read exhausted retries; no admission') from None
                delay = [5, 15, 45][attempt]
                header = getattr(response, 'headers', {}).get('Retry-After')
                if header is not None:
                    try:
                        delay = max(delay, float(header))
                    except ValueError:
                        from email.utils import parsedate_to_datetime
                        try:
                            delay = max(delay, (parsedate_to_datetime(header) - datetime.now(timezone.utc)).total_seconds())
                        except (TypeError, ValueError, OverflowError):
                            raise RuntimeError('Unusable Retry-After; no admission') from None
                if delay > 60:
                    raise RuntimeError('Server requests longer cooldown; no admission') from None
                self.retries += 1
                print(json.dumps(dict(event='CAPACITY_READ_RETRY', attempt=attempt+1,
                                      http_status=status, delay_seconds=delay)), flush=True)
                self.sleep(delay)


def live_capacity(account, api=None, *, reader=None):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    api = api or authenticate(account)
    reader = reader or ReadThrottle()
    started = datetime.now(timezone.utc).isoformat()
    refs = set()
    for page in range(1, 101):
        rows = reader(lambda: api.kernels_list(mine=True, user=account, page=page, page_size=100)) or []
        refs.update(row.ref for row in rows if (row.ref or '').startswith(account+'/'))
        if not rows:
            break
    else:
        raise RuntimeError('Incomplete live owner inventory; no admission')
    active = []; outside_active = 0
    for ref in sorted(refs):
        # Ambiguous/draft/status failures fail closed instead of undercounting.
        status = reader(lambda: api.kernels_status(ref)).status.name
        if status in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
            continue
        if not ref.startswith(account+'/sc203-'):
            outside_active += 1
            continue
        request = ApiGetKernelRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        with api.build_kaggle_client() as client:
            metadata = reader(lambda: client.kernels.kernels_api_client.get_kernel(request)).metadata
        active.append(dict(kernel_ref=ref, status=status,
            enable_gpu=bool(metadata.enable_gpu or metadata.enable_tpu)))
    return dict(observed_utc=datetime.now(timezone.utc).isoformat(), started_utc=started,
        read_retries=getattr(reader, 'retries', None), account=account,
        scope='Fully paginated owned kernels; live latest-session API states; includes QUEUED',
        inventory_count=len(refs), pages=page, fully_paginated=True,
        active=active, out_of_scope_active_count=outside_active,
        cpu=sum(not r['enable_gpu'] for r in active)+outside_active,
        gpu=sum(r['enable_gpu'] for r in active)+outside_active,
        out_of_scope_policy='Count conservatively toward both limits; no content or identifiers retained')
