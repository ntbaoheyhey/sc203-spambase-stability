"""Archive one newly read primary source; no experiment or method decision."""
from common import *
import urllib.request


def main():
    ctx = launch('geometry-literature-supplement', __file__, device='network',
                 parameters=dict(arxiv='2608.03721v1', model_calls=0,
                                 official_audio_read=False, new_gpu_hours=0))
    dest = OUT/'geometry-literature-supplement'
    dest.mkdir()
    local = OUT/'local-only/geometry-literature-supplement'
    local.mkdir()
    urls = ['https://arxiv.org/abs/2608.03721v1',
            'https://arxiv.org/html/2608.03721v1']
    put(dest/'intent.json', dict(utc=now(), urls=urls, method='GET, no retry',
        read_scope='Abstract, sections 1-6, four tables, four figure captions, references 1-42',
        figures_visually_reviewed=False, protocol_changed=False))
    result = dict(utc=now(), status='FAIL', official_audio_read=False,
                  new_method_scores=0, new_gpu_hours=0)
    try:
        files = []
        for name, url in zip(('abstract.html', 'fulltext.html'), urls):
            stop()
            request = urllib.request.Request(url, headers={'User-Agent':'SC203 research archive'})
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = response.read()
                assert response.status == 200
                assert 'text/html' in response.headers['Content-Type']
            assert b'On the Geometry of Music Bandwidth Extension' in raw
            path = local/name
            with path.open('xb') as stream:
                stream.write(raw)
            files.append(dict(url=url, bytes=len(raw), **artifact(path)))
        matches=[]
        for version in ('v12','v14','v15'):
            for path in (Path('docs')/version).rglob('*.md'):
                value=path.read_text(errors='replace')
                if '2608.03721' in value or 'On the Geometry of Music Bandwidth Extension' in value:
                    matches.append(str(path))
        result.update(status='ARCHIVED', source_files=files,
            previous_review_matches=matches, reading='FULL_TEXT_READ',
            reading_evidence='Primary arXiv HTML opened in three contiguous tool reads; abstract record separately checked',
            visual_figures_read=False, novelty_claim=False, protocol_changed=False)
    except BaseException as exc:
        result.update(error_type=type(exc).__name__, message=redact(str(exc)))
    result['utc']=now()
    put(dest/'result.json', result)
    record(ctx, 'v16_geometry_literature_supplement',
           [dest/'intent.json', dest/'result.json'], status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k != 'source_files'}))


if __name__ == '__main__':
    main()
