"""Cross-check released Jamendo training titles with MUSDB18-HQ without opening audio or outcomes."""
import csv
import io
import json
import unicodedata
from collections import Counter, defaultdict
from urllib.request import urlopen


def normalize(label):
    text = unicodedata.normalize('NFKD', label).casefold().replace('&',' and ')
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in text).split())


def read_catalog(stream):
    # Literal quotes in this TSV are part of track names. A CSV quote parser joins distinct records.
    header = next(stream).rstrip('\r\n').split('\t')
    catalog = {}
    for line in stream:
        fields = line.rstrip('\r\n').split('\t')
        if len(fields)==9 and fields[0] in ('track_1081574','track_1081578') and fields[4]=='':
            del fields[4]
        if len(fields)!=len(header) or not fields[0].startswith('track_'):
            raise ValueError('Malformed row in the pinned Jamendo catalog')
        row = dict(zip(header,fields))
        sid = str(int(row['TRACK_ID'].removeprefix('track_')))
        if sid in catalog:
            raise ValueError('Duplicate MTG-Jamendo track identity')
        catalog[sid] = row
    return catalog


def compare(titles, train, catalog):
    title_to_ids = defaultdict(set)
    for sid, names in train.items():
        linked = catalog.get(sid)
        aliases = list(names)
        if linked:
            aliases.append(linked['TRACK_NAME'])
        for name in aliases:
            if normalize(name):
                title_to_ids[normalize(name)].add(sid)
    output, candidates = [], []
    for key, full in sorted(titles.items()):
        artist, separator, title = full.partition(' - ')
        if not separator or not normalize(title):
            raise ValueError('Unparseable EXT artist/title: '+full)
        matches = sorted(title_to_ids.get(normalize(title),set()))
        artist_hits, unknown_artist = 0, 0
        for sid in matches:
            linked = catalog.get(sid,{})
            train_artist = linked.get('ARTIST_NAME','')
            same_artist = bool(train_artist) and normalize(train_artist)==normalize(artist)
            artist_hits += int(same_artist)
            unknown_artist += int(not train_artist)
            candidates.append(dict(source_id=key, ext_track=full, train_id=sid,
                                   train_titles=' | '.join(train[sid]), mtg_title=linked.get('TRACK_NAME',''),
                                   mtg_artist=train_artist, artist_match=same_artist))
        if artist_hits:
            status = 'NORMALIZED_ARTIST_AND_TITLE_CANDIDATE'
        elif unknown_artist:
            status = 'TITLE_MATCH_ARTIST_UNAVAILABLE'
        elif matches:
            status = 'TITLE_MATCH_DIFFERENT_CATALOG_ARTIST'
        else:
            status = 'NO_NORMALIZED_TITLE_MATCH'
        output.append(dict(source_id=key,track=full,title_matches=len(matches),artist_title_matches=artist_hits,
                           missing_artist_among_matches=unknown_artist,status=status))
    return output, candidates


def main(spec,out):
    url = ('https://raw.githubusercontent.com/MTG/mtg-jamendo-dataset/'+spec['mtg_revision']+'/data/raw.meta.tsv')
    with urlopen(url,timeout=90) as response:
        catalog = read_catalog(io.TextIOWrapper(response,encoding='utf-8-sig'))
    train = spec['train']
    assert len(train)==23500 and len(spec['titles'])==94
    output, candidates = compare(spec['titles'],train,catalog)
    for row in candidates:
        seconds = spec['ext_seconds'][row['source_id']]
        train_times = spec['train_seconds'].get(row['train_id'],[])
        row.update(ext_duration_seconds=seconds,train_duration_seconds=' | '.join(map(str,train_times)),
                   min_abs_duration_difference_seconds=min((abs(t-seconds) for t in train_times),default=None))
    out.mkdir(exist_ok=True)
    for filename,rows,fields in [
        ('overlap.csv',output,list(output[0])),
        ('candidates.csv',candidates,['source_id','ext_track','train_id','train_titles','mtg_title','mtg_artist','artist_match',
                                     'ext_duration_seconds','train_duration_seconds','min_abs_duration_difference_seconds']),
    ]:
        with (out/filename).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    result = dict(status='COMPLETE',n_external=len(output),n_released_train=len(train),n_catalog=len(catalog),
                  n_train_ids_found_in_catalog=len(train.keys() & catalog.keys()),
                  n_train_with_release_title=sum(bool(names) for names in train.values()),
                  n_train_without_any_title=sum(not names and not catalog.get(k,{}).get('TRACK_NAME') for k,names in train.items()),
                  n_candidate_pairs=len(candidates),external_counts=dict(Counter(r['status'] for r in output)),
                  revision=spec['revision'],mtg_revision=spec['mtg_revision'],
                  external_membership=spec['external_membership'],audio_calls=0,model_calls=0,metric_calls=0)
    (out/'result.json').write_text(json.dumps(result,allow_nan=False))
