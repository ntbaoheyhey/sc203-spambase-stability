"""Join staged EXT track identities to the official MUSDB catalog and source terms."""
import argparse
import csv
import fcntl
import io
import json
import os
from pathlib import Path
from urllib.request import urlopen


CATALOG = ('https://raw.githubusercontent.com/sigsep/website/9c258a903c5bebe54d21c376cd96042003c0fcba/'
           'content/datasets/assets/tracklist.csv')
MUSDB = 'https://sigsep.github.io/datasets/musdb.html'
TERMS = {
    ('DSD','Restricted'): ('CONTRIBUTOR_RESEARCH_TERMS_UNCONFIRMED', 'https://www.cambridge-mt.com/ms3/mtk-faq/'),
    ('MedleyDB','CC BY-NC-SA'): ('NONCOMMERCIAL_RESEARCH_BY_NC_SA_4_0', 'https://zenodo.org/records/1649325'),
    ("C't Remix Comp.",'CC BY-NC-SA 3.0'): ('BY_NC_SA_3_0', MUSDB),
    ('Native Instruments','Restricted'): ('SOURCE_SPECIFIC_RESEARCH_TERMS_UNCONFIRMED', MUSDB),
}
ALIAS_SOURCE = 'https://github.com/sigsep/website/issues/49'
ALIASES = {
    'Jokers, Jacks & Kings - Sea Of Leaves':('Jokers Jacks & Kings - Sea Of Leaves','_PUNCTUATION_ALIAS'),
    'Patrick Talbot - Set Me Free':('Patrick Talbot - Set Free Me','_TITLE_ORDER_ALIAS'),
}
ERRATA = {
    'Al James - Schoolboy Facination':'Stem other chứa giọng hát tổng hợp',
    'Chris Durban - Celebrate':'Stem vocal lẫn âm của nhạc cụ khác',
    'Detsky Sad - Walkie Talkie':'Stem vocal lẫn âm của nhạc cụ khác',
    'Enda Reilly - Cur An Long Ag Seol':'Đầu stem other có tiếng nói',
    'Hop Along - Sister Cities':'Stem vocal lẫn âm của nhạc cụ khác',
    'Leaf - Wicked':'Ở 2:20, stem trống có tiếng guitar điện',
    'PR - Oh No':'Kênh phải của bản phối khác tổng các stem',
}


def update_catalog(result, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    directory = os.open(destination.parent, os.O_RDONLY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        _update_catalog(result, destination)
    finally:
        os.close(directory)


def _update_catalog(result, destination):
    data = json.loads(result.read_text())
    assert data['split']=='EXT' and data['usage']=='evaluation_only_after_system_freeze'
    items = data['items']
    identities = {r['source_id']:r['title'] for r in items}
    if len(identities)!=len(items) or len(items)!=data['n_complete']:
        raise ValueError('Inconsistent staged track count')
    if destination.exists():
        with destination.open() as stream:
            for row in csv.DictReader(stream):
                if identities.get(row['source_id'])!=row['track']:
                    raise ValueError('Staged EXT result omits a previously retained track')
    with urlopen(CATALOG, timeout=25) as response:
        catalog = list(csv.DictReader(io.StringIO(response.read().decode('utf-8-sig'))))
    by_title = {r['Track Name']:r for r in catalog}
    assert len(catalog)==len(by_title)==150
    fields = ('source_id','track','catalog_source','catalog_license','catalog_url','status',
              'research_terms','terms_url','upstream_stem_note','errata_url','catalog_track','alias_url')
    temp = destination.with_suffix('.csv.tmp')
    with temp.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in items:
            title = item['title']
            canonical, alias = ALIASES.get(title,(title,''))
            match = by_title.get(canonical,{})
            source, license_name = match.get('Source',''), match.get('License','')
            terms, url = TERMS.get((source,license_name), ('SOURCE_SPECIFIC_RESEARCH_TERMS_UNCONFIRMED',MUSDB))
            status = 'CATALOG_MATCH' if match else 'NO_CATALOG_MATCH'
            if license_name=='Restricted':
                status = 'CHECK_TRACK_TERMS'
            status += alias
            writer.writerow(dict(source_id=item['source_id'], track=title, catalog_source=source,
                                 catalog_license=license_name, catalog_url=CATALOG, status=status,
                                 research_terms=terms, terms_url=url, upstream_stem_note=ERRATA.get(canonical,''),
                                 errata_url=MUSDB+'#errata' if canonical in ERRATA else '',
                                 catalog_track=match.get('Track Name',''),alias_url=ALIAS_SOURCE if alias else ''))
    temp.replace(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    update_catalog(args.result, args.destination)
