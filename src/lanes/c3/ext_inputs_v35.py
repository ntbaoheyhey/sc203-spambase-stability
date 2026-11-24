"""Connect eligible track credits to the existing private mixture and original vocal crops."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

USAGE='evaluation_only_after_system_freeze'
TERMS='NONCOMMERCIAL_RESEARCH_BY_NC_SA_4_0'


def index_sources(spec,stage_dir):
    stage=json.loads((stage_dir/'result.json').read_text())
    if (stage['status']!='COMPLETE' or stage['split']!='EXT' or stage['usage']!=USAGE
            or stage['degradation_calls'] or stage['model_calls'] or stage['metric_calls']):
        raise ValueError('Expected the completed clean EXT stage')
    rights={r['source_id']:r for r in spec['rights']}
    overlap={r['source_id']:r for r in spec['overlap']}
    items={r['source_id']:r for r in stage['items']}
    if (len(items)!=len(stage['items']) or len(rights)!=len(spec['rights']) or len(overlap)!=len(spec['overlap'])
            or items.keys()!=rights.keys() or items.keys()!=overlap.keys()):
        raise ValueError('Staged sources and the versioned catalogs disagree')
    artists=defaultdict(list)
    for candidate in spec['candidates']:
        artists[candidate['source_id']].append(candidate)
    result=[]
    for sid,item in sorted(items.items()):
        license_row=rights[sid]
        if license_row['research_terms']!=TERMS or license_row['catalog_source']!='MedleyDB':
            continue
        title=item['title']
        if (license_row['status']!='CATALOG_MATCH' or license_row['catalog_license']!='CC BY-NC-SA'
                or license_row['track']!=title or overlap[sid]['track']!=title or not license_row['terms_url']):
            raise ValueError('Incomplete catalog entry for '+sid)
        if Path(sid).name!=sid or not sid.startswith('EXT_MUSDBHQ_'):
            raise ValueError('Unexpected EXT source ID')
        folder=stage_dir/'items'/sid
        raw=(folder/'record.json').read_bytes()
        if hashlib.sha256(raw).hexdigest()!=item['record_sha256'] or item['record_sha256']!=spec['crop_records'][sid]:
            raise ValueError('Crop record differs from the original stage for '+sid)
        record=json.loads(raw)
        if (record['source_id']!=sid or record['title']!=title or record['split']!='EXT' or record['usage']!=USAGE
                or record['vocal_reference_kind']!='original_stem' or record['degradation_generated']
                or record['artifact_gain_or_alignment_fit'] or record['seed']!=20261120):
            raise ValueError('Wrong clean crop or vocal reference for '+sid)
        start=record['crop_start']
        stop=start+record['frames']
        if ((record['frames'],record['sample_rate'],record['channels'])!=(1323000,44100,2)
                or not 0<=start<stop<=record['original_frames']):
            raise ValueError('Wrong original crop geometry for '+sid)
        artist,separator,track_title=title.partition(' - ')
        if not (artist and separator and track_title):
            raise ValueError('Missing artist or title in the catalog for '+sid)
        candidates=artists[sid]
        if len(candidates)!=int(overlap[sid]['title_matches']) or any(r['ext_track']!=title for r in candidates):
            raise ValueError('Title candidates differ between catalogs for '+sid)
        row=dict(source_id=sid,split='EXT',usage=USAGE,stage_ref=spec['stage'],stage_record_sha256=item['record_sha256'],
                 track=title,credited_artist=artist,title=track_title,catalog_source=license_row['catalog_source'],
                 research_terms=license_row['research_terms'],terms_url=license_row['terms_url'],catalog_url=license_row['catalog_url'],
                 upstream_stem_note=license_row['upstream_stem_note'],errata_url=license_row['errata_url'],
                 train_title_candidates=len(candidates),
                 train_candidate_ids=' '.join(r['train_id'] for r in candidates),
                 train_artist_comparison=' '.join(sorted({r['interpretation'] for r in candidates})),
                 original_frames=record['original_frames'],crop_start_frame=start,crop_stop_frame_exclusive=stop,
                 frames=record['frames'],sample_rate=record['sample_rate'],channels=record['channels'],crop_seed=record['crop_seed'])
        files={f['role']:f for f in record['files']}
        if len(record['files'])!=2 or set(files)!={'C','VOCAL_TRUE'}:
            raise ValueError('Missing mixture or original vocal for '+sid)
        for role,prefix in [('C','mixture'),('VOCAL_TRUE','vocal')]:
            file=files[role]
            if file['name']!=role+'.wav' or (folder/file['name']).stat().st_size!=file['bytes']:
                raise ValueError('Missing staged input for '+sid+' '+role)
            row[prefix+'_path']=(Path(stage_dir.name)/'items'/sid/file['name']).as_posix()
            row[prefix+'_sha256']=file['sha256']
            row[prefix+'_pcm_sha256']=file['pcm_float32_sha256']
        result.append(row)
    credits=Counter(r['credited_artist'] for r in result)
    summary=dict(split='EXT',usage=USAGE,stage_ref=spec['stage'],register_commit=spec['register_commit'],
                 artist_commit=spec['artist_commit'],n_requested=stage['n_requested'],n_staged=len(items),
                 n_short=len(stage['ineligible']),n_eligible=len(result),
                 n_pending_terms=sum(r['research_terms']=='CONTRIBUTOR_RESEARCH_TERMS_UNCONFIRMED' for r in rights.values()),
                 credited_artists=len(credits),credited_artists_with_multiple_tracks=sum(n>1 for n in credits.values()),
                 n_original_vocals=len(result),total_input_seconds=sum(r['frames']/r['sample_rate'] for r in result),
                 upstream_stem_notes=[r['track'] for r in result if r['upstream_stem_note']],
                 title_overlap_sources=sum(r['train_title_candidates']>0 for r in result),
                 title_overlap_candidates=sum(r['train_title_candidates'] for r in result),
                 model_calls=0,metric_calls=0,degradation_calls=0)
    return result,summary


def main(spec,out):
    root=Path.cwd().parent/'input'
    slug=spec['stage'].split('/')[1]
    path,=(p for p in root.rglob('c3-v33-ext-clean/result.json') if slug in p.parts)
    rows,summary=index_sources(spec,path.parent)
    assert (summary['n_requested'],summary['n_staged'],summary['n_eligible'])==(100,94,40)
    out.mkdir(exist_ok=True)
    with (out/'ext_sources.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out/'result.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
