"""Resume bounded HTTP byte ranges; accept only a fully verified archive."""
import hashlib
from email.utils import parsedate_to_datetime
import re
import time
from pathlib import Path

import requests


class RangeIntegrityError(RuntimeError):
    """Headers or bytes cannot safely extend the existing prefix."""


def strong_validator(headers):
    etag = headers.get('ETag')
    if etag is not None:
        return ('etag', etag) if re.fullmatch(r'"[^"]*"', etag) else None
    # RFC 9110 8.8.2.2 permits date validators when clock skew is implausible.
    # Require a conservative full day between origin Date and Last-Modified;
    # never send a date If-Range when any (including weak) ETag was supplied.
    modified, date = headers.get('Last-Modified'), headers.get('Date')
    if not modified or not date:
        return None
    try:
        start, end = parsedate_to_datetime(modified), parsedate_to_datetime(date)
        if start.tzinfo is None or end.tzinfo is None:
            return None
        if (end - start).total_seconds() >= 86400:
            return ('last_modified', modified)
    except (TypeError, ValueError, OverflowError):
        pass
    return None


def download_verified(url, destination, expected_bytes, expected_md5, *,
                      chunk_bytes=64 * 1024 * 1024, max_requests=2048,
                      max_failures=8, max_seconds=36000, progress=None,
                      get=None, sleep=time.sleep, clock=time.monotonic):
    get = get or requests.get
    path = Path(destination)
    assert expected_bytes > 0 and chunk_bytes > 0 and max_requests > 0
    assert re.fullmatch(r'[0-9a-f]{32}', expected_md5)
    # No unverified prefix from another run is silently reused.
    with path.open('xb'):
        pass
    started = clock()
    validator = None
    failures = 0
    events = []
    for attempt in range(1, max_requests + 1):
        offset = path.stat().st_size
        if offset == expected_bytes:
            break
        if clock() - started >= max_seconds:
            raise TimeoutError('Archive download deadline; prefix retained')
        end = min(offset + chunk_bytes, expected_bytes) - 1
        headers = {'Range': f'bytes={offset}-{end}', 'Accept-Encoding': 'identity',
                   'User-Agent': 'SC203-research-transport/1.0'}
        if validator:
            headers['If-Range'] = validator[1]
        event = dict(attempt=attempt, start=offset, requested_end=end)
        retry_after = 0
        try:
            with get(url, headers=headers, stream=True, timeout=(30, 120)) as response:
                event['http_status'] = response.status_code
                value = response.headers.get('Retry-After', '')
                retry_after = min(60, int(value)) if value.isdigit() else 0
                response.raise_for_status()
                if response.headers.get('Content-Encoding', 'identity') != 'identity':
                    raise RangeIntegrityError('Encoded representation cannot extend byte ranges')
                strong = strong_validator(response.headers)
                if offset and validator and strong != validator:
                    raise RangeIntegrityError('Archive validator changed or disappeared')
                if response.status_code == 206:
                    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',
                                         response.headers.get('Content-Range', ''))
                    if not match:
                        raise RangeIntegrityError('Missing or malformed Content-Range')
                    first, last, total = map(int, match.groups())
                    if first != offset or not first <= last <= end or total != expected_bytes:
                        raise RangeIntegrityError('Content-Range does not match requested prefix')
                    # Every combined response carries the same strong validator.
                    if not strong:
                        raise RangeIntegrityError('A strong validator is required for range composition')
                    stop = last + 1
                elif response.status_code == 200 and offset == 0:
                    stop = expected_bytes
                else:
                    raise RangeIntegrityError('Server ignored range or returned unexpected status')
                if validator is None:
                    validator = strong
                event['validator'] = strong
                length = response.headers.get('Content-Length')
                if length is not None and int(length) != stop - offset:
                    raise RangeIntegrityError('Content-Length disagrees with response range')
                event['end'] = stop - 1
                with path.open('ab') as stream:
                    cursor = offset
                    for block in response.iter_content(1024 * 1024):
                        if clock() - started >= max_seconds:
                            raise TimeoutError('Archive download deadline; prefix retained')
                        if not block:
                            continue
                        if cursor + len(block) > stop:
                            raise RangeIntegrityError('Body exceeds declared range')
                        stream.write(block)
                        cursor += len(block)
                if cursor != stop:
                    raise requests.exceptions.ChunkedEncodingError('Incomplete range body')
                failures = 0
                event['status'] = 'RANGE_COMPLETE'
        except requests.RequestException as error:
            code = getattr(getattr(error, 'response', None), 'status_code', None)
            if code is not None and code not in {408, 429, 500, 502, 503, 504}:
                raise
            failures += 1
            event.update(status='TRANSIENT_READ_FAILURE', error_type=type(error).__name__)
            # A partial 200 can only be resumed with a strong representation tag.
            if path.stat().st_size > 0 and validator is None:
                raise RangeIntegrityError('Interrupted response lacks strong validator') from None
            if failures >= max_failures:
                raise RuntimeError('Archive transient-read limit reached; prefix retained') from None
        finally:
            event['bytes_preserved'] = path.stat().st_size
            events.append(event)
            if progress:
                progress(dict(bytes_preserved=event['bytes_preserved'], requests=attempt,
                              elapsed_s=clock() - started, last_event=event))
        if event['status'] == 'TRANSIENT_READ_FAILURE':
            sleep(max(retry_after, min(60, 2 ** failures)))
    if path.stat().st_size != expected_bytes:
        raise RuntimeError('Archive request limit reached; prefix retained')
    md5, digest = hashlib.md5(), hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            md5.update(block)
            digest.update(block)
    if md5.hexdigest() != expected_md5:
        raise RangeIntegrityError('Full archive checksum mismatch; never extract')
    return dict(bytes=expected_bytes, md5=md5.hexdigest(), sha256=digest.hexdigest(),
                transport=dict(strategy='bounded_ranges_same_strong_validator_full_checksum',
                               requests=len(events), events=events, validator=validator,
                               elapsed_s=clock() - started, cross_session_resume=False))
