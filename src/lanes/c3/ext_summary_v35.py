"""Paired by-song and by-artist tables from the C1-163 original scalar checkpoints."""
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

EFFECTS=('dark','xband','comp','volume')
MODELS=('htdemucs','scnet_small','melband_kj')
ALPHA=np.array([0,.05,.10,.15,.20,.25,.30,.35,.40,.45,.50,.60,.70,.80,.90,1.])
ARMS=['S',*[f'BLEND_{int(round(a*100)):03d}' for a in ALPHA[1:-1]],'X']
H='IAD_PLABELS_VSTEM_SONIC_w0500'
DRAWS=10000
SEED=20261120


def write(path,rows,empty_fields=None):
    if not rows and not empty_fields:return
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0] if rows else empty_fields);w.writeheader();w.writerows(rows)


def average_sources(variants, roster, group):
    """A pooled song needs the same four faults for every arm included in its array."""
    ids=[];values=[];artists=[]
    for sid in sorted(roster):
        required=EFFECTS if group=='pooled' else (group,)
        if not all((sid,e) in variants for e in required):continue
        arrays=[variants[sid,e] for e in required]
        if not np.isfinite(arrays).all():continue
        ids.append(sid);artists.append(roster[sid]['credited_artist'])
        values.append(np.mean(arrays,axis=0))
    return ids,artists,np.array(values)


def population(values,artists,weight):
    if weight=='song':return values
    return np.array([np.mean([v for v,artist in zip(values,artists) if artist==a],axis=0) for a in sorted(set(artists))])


def indices(n):
    return np.random.default_rng(SEED).integers(n,size=(DRAWS,n))


def draw_means(data,index):
    weights=np.zeros((len(index),len(data)),dtype=np.int32)
    np.add.at(weights,(np.arange(len(index))[:,None],index),1)
    return ((weights@data.reshape(len(data),-1))/len(data)).reshape((len(index),)+data.shape[1:])


def point_and_interval(x):
    if not len(x):return None,None
    ci=np.quantile(np.asarray(x,dtype=float),[.025,.975])
    return float(ci[0]),float(ci[1])


def all_roots(curve):
    target=curve[0,0];grid=curve[1:,0];roots=[]
    for i,(p,q) in enumerate(zip(grid,grid[1:])):
        if not min(p,q)-1e-12<=target<=max(p,q)+1e-12:continue
        if abs(q-p)<=1e-12:
            if abs(target-p)<=1e-12:roots.extend([(i,0.),(i,1.)])
        else:roots.append((i,min(1.,max(0.,(target-p)/(q-p)))))
    return roots


def independent_effect(curve):
    roots=all_roots(curve)
    if not roots:return np.full(curve.shape[-1]-1,np.nan)
    candidates=[curve[i+1,1:]*(1-t)+curve[i+2,1:]*t for i,t in roots]
    return curve[0,1:]-np.max(candidates,axis=0)


def localise(spec, scores, reasons=None):
    clean = {(row['source_id'], row['model']): row for row in spec['clean']}
    versions = ('C', 'Cv', 'X', 'S')
    endpoints = (*versions, 'Cv_minus_C', 'S_minus_X')
    table, detail = [], []
    for model in MODELS:
        paired, model_rows = {}, []
        for row in spec['rows']:
            sid, fault, key = row['source_id'], row['effect'], row['row_id']
            reference = clean[sid, model]
            distances = dict(C=reference['d_clean_original'], Cv=reference['d_codec_original'])
            for arm in ('X', 'S'):
                distances[arm] = scores.get((key, arm, model), {}).get('distance')
            issues = []
            if reference['active']:
                for arm, value in distances.items():
                    if value is None:
                        cause = (reasons or {}).get((key, arm, model))
                        issues.append(f'MISSING_{arm}' + (f' ({cause})' if cause else ''))
                    elif not math.isfinite(value):
                        issues.append(f'NONFINITE_{arm}')
            else:
                issues.append('V_BELOW_THRESHOLD')
            if not issues:
                c, cv, x, restored = (distances[arm] for arm in versions)
                paired[sid, fault] = [c, cv, x, restored, cv - c, restored - x]
            model_rows.append(dict(row_id=key, source_id=sid, credited_artist=reference['credited_artist'],
                                   effect=fault, model=model, active=reference['active'], note=reference['upstream_stem_note'],
                                   **{'d_' + arm: value if value is not None and math.isfinite(value) else None
                                      for arm, value in distances.items()},
                                   eligible_per_fault=not issues, reason=' | '.join(issues)))

        for group in ('pooled', *EFFECTS):
            ids, artists, values = average_sources(paired, spec['catalog'], group)
            if group == 'pooled':
                complete = set(ids)
                for row in model_rows:
                    row['eligible_pooled'] = row['source_id'] in complete
            n_variants = len(ids) * (len(EFFECTS) if group == 'pooled' else 1)
            song_means = {}
            for weight in ('song', 'artist'):
                data = population(values, artists, weight)
                if len(data):
                    index = indices(len(data))
                    draws = draw_means(data, index)
                    if not np.allclose(draws, data[index].mean(axis=1), rtol=0, atol=2e-12):
                        raise ValueError('Localisation source resampling differs on independent readback')
                    means = data.mean(axis=0)
                    lows, highs = np.quantile(draws, [.025, .975], axis=0)
                for i, endpoint in enumerate(endpoints):
                    mean = float(means[i]) if len(data) else None
                    if weight == 'song':
                        song_means[endpoint] = mean
                    table.append(dict(panel=group, model=model, endpoint=endpoint, weighting=weight,
                                      n_songs=len(ids), n_artists=len(set(artists)), n_variants=n_variants,
                                      n_distinct_estimates=len(ids) if endpoint in ('C','Cv','Cv_minus_C') else n_variants,
                                      estimate=mean, ci95_low=float(lows[i]) if len(data) else None,
                                      ci95_high=float(highs[i]) if len(data) else None,
                                      artist_minus_song=mean - song_means[endpoint] if mean is not None else None,
                                      draws=DRAWS if len(data) else 0, seed=SEED))
        detail.extend(model_rows)
    return table, detail


def finite_distance(value):
    if value is None or value == '':
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def vocal_direction(changes):
    """Classify a paired triplet before rounding. A tie takes precedence over mixed signs."""
    if any(value is None or not math.isfinite(value) for value in changes):
        return 'missing'
    if any(value == 0 for value in changes):
        return 'zero'
    if all(value > 0 for value in changes):
        return 'positive'
    if all(value < 0 for value in changes):
        return 'negative'
    return 'mixed'


def agreement_rates(classes, catalog, active):
    songs = sorted(sid for sid in catalog if active[sid])
    artists = [catalog[sid]['credited_artist'] for sid in songs]
    # Third channel counts paired songs. Each draw samples a whole four-fault array.
    flags = np.zeros((len(songs), len(EFFECTS), 3))
    counts = []
    for col, fault in enumerate(EFFECTS):
        labels = [classes[sid, fault] for sid in songs]
        for idx, label in enumerate(labels):
            flags[idx, col] = (label == 'positive', label == 'negative', label != 'missing')
        n = {label: labels.count(label) for label in ('positive', 'negative', 'zero', 'mixed', 'missing')}
        paired = sum(n[k] for k in ('positive', 'negative', 'zero', 'mixed'))
        if paired + n['missing'] != len(songs):
            raise ValueError('Invalid paired vocal classification')
        counts.append(dict(fault=fault, registered_songs=len(catalog), reference_inactive=len(catalog)-len(songs),
                           active_songs=len(songs), missing_or_nonfinite=n['missing'], paired_songs=paired,
                           paired_artists=len({artist for artist, label in zip(artists, labels) if label != 'missing'}),
                           all_positive=n['positive'], all_negative=n['negative'], any_zero=n['zero'], mixed=n['mixed']))

    def rates(totals):
        numerator, denominator = totals[..., :2], totals[..., 2:]
        return np.divide(numerator, denominator, out=np.full_like(numerator, np.nan), where=denominator > 0)

    table = []
    for weight in ('song', 'artist'):
        if songs:
            units = population(flags, artists, weight).copy()
            # Each contributing artist has one vote after averaging their paired songs.
            units[..., :2] = np.nan_to_num(rates(units))
            units[..., 2] = units[..., 2] > 0
            index = indices(len(units))
            observed = rates(units.mean(axis=0))
            draws = rates(draw_means(units, index))
            direct = rates(units[index].mean(axis=1))
            if not np.allclose(draws, direct, rtol=0, atol=2e-12, equal_nan=True):
                raise ValueError('Paired cluster bootstrap differs on independent readback')
        for col, count in enumerate(counts):
            row = dict(count, weighting=weight, draws=DRAWS if songs else 0, seed=SEED)
            ok = np.isfinite(draws[:, col, 0]) if songs else np.zeros(0, dtype=bool)
            row['valid_draws'] = int(ok.sum())
            for pos, label in enumerate(('positive', 'negative')):
                values = draws[ok, col, pos] if songs else []
                estimate = float(observed[col, pos]) if count['paired_songs'] else None
                lo, hi = point_and_interval(values)
                row.update({label+'_rate': estimate, label+'_ci95_low': lo, label+'_ci95_high': hi})
            table.append(row)
    return table


def vocal_agreement(spec, scores, detail):
    catalog = spec['catalog']
    active = {r['source_id']: r['active'] for r in spec['clean']}
    if set(active) != set(catalog) or any(active[r['source_id']] != r['active'] for r in spec['clean']):
        raise ValueError('Reference activity differs across analysis separators')
    recipe = {r['row_id']: (r['source_id'], r['effect']) for r in spec['rows']}
    if (len(recipe) != len(spec['rows']) or len(set(recipe.values())) != len(recipe)
            or set(recipe.values()) != {(s, f) for s in catalog for f in EFFECTS}):
        raise ValueError('Expected one registered variant per song and fault')
    expected = {(key, arm, model) for key in recipe for arm in ('X', 'S') for model in MODELS}
    if set(scores) != expected:
        raise ValueError('Original X/S checkpoints differ from the registered keys')
    paired = {}
    for r in detail:
        key, model = r['row_id'], r['model']
        sid, fault = recipe[key]
        if ((sid, fault) != (r['source_id'], r['effect']) or model not in MODELS
                or r['credited_artist'] != catalog[sid]['credited_artist']
                or r['active'] != str(active[sid]) or (key, model) in paired):
            raise ValueError('Unpaired or repeated row in the original distance table')
        x, s = (finite_distance(r['d_'+arm]) for arm in ('X', 'S'))
        rx, rs = (finite_distance(scores[key, arm, model]['distance']) for arm in ('X', 'S'))
        if (x, s) != (rx, rs):
            raise ValueError('Published distance differs from the original X/S checkpoint')
        delta = None if s is None or x is None else finite_distance(s-x)
        # Check the subtraction against a direct comparison of the unrounded checkpoint pair.
        sign = None if rs is None or rx is None else int(rs > rx) - int(rs < rx)
        if delta is not None and int(delta > 0) - int(delta < 0) != sign:
            raise ValueError('Direction differs on original checkpoint readback')
        paired[key, model] = delta
    if len(paired) != len(recipe) * len(MODELS):
        raise ValueError('Missing published row for a registered variant and separator')
    classes = {pair: vocal_direction([paired[key, m] for m in MODELS]) for key, pair in recipe.items()}
    return agreement_rates(classes, catalog, active)


def matched_tables(spec,scores):
    from sonic_val_precision_v35 import matched
    all_tables=[];source_points=[]
    metrics=[('mix_primary',['mel_ssim','mmsnr'],[1,1]),('visqol',['visqol'],[1]),('lsd',['lsd'],[-1]),('raw_kl',['kl'],[-1])]
    metrics += [(model,['distance'],[-1]) for model in MODELS]
    attributes=sorted({key for (_,_,component),entry in scores.items() if component=='fast'
                       for key in entry if key.startswith('attr.') and key.endswith('abs_error_after')})
    metrics += [(name,[name],[-1]) for name in attributes]
    fast={'mel_ssim','mmsnr','lsd','kl'}
    if spec.get('primary_mix_only'):
        metrics=metrics[:1]
    for label,fields,sign in metrics:
        variants={}
        group_is_voice=label in MODELS
        for row in spec['rows']:
            key,sid,typ=row['row_id'],row['source_id'],row['effect']
            if group_is_voice and spec['energies'][sid]<1e-10:continue
            if label.startswith('attr.') and label.split('.')[1]!=typ:continue
            curves=[]
            for a in (H,*ARMS):
                p=scores.get((key,a,'pq'),{}).get('pq')
                ys=[scores.get((key,a,label if group_is_voice else ('fast' if f in fast or f.startswith('attr.') else f)),{}).get(f) for f in fields]
                if p is None or any(y is None for y in ys):break
                curves.append([p,*[v*direction for v,direction in zip(ys,sign)]])
            if len(curves)==17:variants[sid,typ]=np.array(curves)
        groups=(label.split('.')[1],) if label.startswith('attr.') else ('pooled',*EFFECTS)
        for group in groups:
            ids,artists,values=average_sources(variants,spec['catalog'],group)
            primary={}
            for w in ('song','artist'):
                data=population(values,artists,w)
                means=data.mean(axis=0) if len(data) else None
                roots=all_roots(means) if len(data) else []
                root_alpha=sorted(set(round((1-t)*ALPHA[i]+t*ALPHA[i+1],12) for i,t in roots))
                plateaus=[[float(ALPHA[j]),float(ALPHA[j+1])] for j in range(len(ALPHA)-1)
                          if means is not None and abs(means[j+1,0]-means[j+2,0])<=1e-12
                          and abs(means[0,0]-means[j+1,0])<=1e-12]
                estimates=independent_effect(means) if len(data) else np.full(len(fields),np.nan)
                if len(data):
                    idx=indices(len(data));curves=draw_means(data,idx)
                    for offset in range(0,DRAWS,200):
                        actual=data[idx[offset:offset+200]].mean(axis=1)
                        if not np.allclose(actual,curves[offset:offset+200],rtol=1e-12,atol=2e-12):
                            raise ValueError('Independent source/artist resampling mismatch')
                    draws=matched(curves)
                    # K4 independently enumerates all interpolation segments on each original resample.
                    other=np.array([independent_effect(curve) for curve in curves])
                    if not np.allclose(draws,other,rtol=0,atol=2e-10,equal_nan=True):raise ValueError('Bootstrap K4 mismatch')
                for i,metric in enumerate(fields):
                    delta=None if np.isnan(estimates[i]) else float(estimates[i])
                    if w=='song':primary[metric]=delta
                    samples=draws[np.isfinite(draws[:,i]),i] if len(data) else []
                    lo,hi=point_and_interval(samples)
                    target=float(means[0,0]) if len(data) else None
                    candidate_value=float(means[0,i+1]*sign[i]) if len(data) else None
                    best=candidate_value-delta*sign[i] if roots else None
                    all_tables.append(dict(panel=group,analysis=label,endpoint=metric,weighting=w,n_songs=len(ids),n_artists=len(set(artists)),
                        n_variants=len(ids)*(4 if group=='pooled' else 1),n_max_songs=(sum(v>=1e-10 for v in spec['energies'].values()) if group_is_voice else len(spec['catalog'])),
                        matching_pq=target,hc1_endpoint=candidate_value,best_blend_endpoint=best,alpha_roots=json.dumps(root_alpha),alpha_plateaus=json.dumps(plateaus),
                        oriented_effect=delta,ci95_low=lo,ci95_high=hi,n_cross=len(samples),n_missing_intersection=DRAWS-len(samples) if len(data) else None,
                        n_positive=int(np.sum(np.asarray(samples)>0)),draws=DRAWS if len(data) else 0,seed=SEED,
                        artist_minus_song=delta-primary[metric] if delta is not None and primary[metric] is not None else None))
                if w=='song' and len(data):
                    for j,arm in enumerate((H,*ARMS)):
                        source_points.append(dict(panel=group,analysis=label,arm=arm,n_songs=len(ids),pq=float(means[j,0]),
                                                  endpoints=json.dumps({f:float(means[j,i+1]*sign[i]) for i,f in enumerate(fields)})))
    return all_tables,source_points


def summary_text(part, table, refs):
    def number(value):
        return 'chưa ước lượng' if value is None else f'{value:+.5f}'.replace('.', ',').replace('-', '−')
    def interval(r, mean):
        if r is None or r['ci95_low'] is None:
            return 'chưa ước lượng' if r is None else number(r[mean])
        if r[mean] is None:
            return f"chưa có giao trên đường trung bình, CI có điều kiện [{number(r['ci95_low'])} đến {number(r['ci95_high'])}]"
        return f"{number(r[mean])} [{number(r['ci95_low'])} đến {number(r['ci95_high'])}]"
    names={'htdemucs':'HTDemucs','scnet_small':'SCNet-small','melband_kj':'Mel-Band RoFormer'}
    if part=='localisation':
        lines=['Bảng dùng cùng stem giọng gốc V để đo đầu vào lỗi, bản sạch, bản sạch qua codec và bản phục hồi SonicMaster.',
               '', '| Bộ tách | X | C | Cv | S | Cv − C [CI95] | S − X [CI95] | Bài / biến thể đủ bốn phiên bản |',
               '|---|---:|---:|---:|---:|---:|---:|---:|']
        for model in MODELS:
            points={r['endpoint']:r for r in table if r['panel']=='pooled' and r['model']==model and r['weighting']=='song'}
            delta=points['S_minus_X']
            cells=[names[model],*[number(points[k]['estimate']) for k in ('X','C','Cv','S')],
                   interval(points['Cv_minus_C'],'estimate'),interval(delta,'estimate'),f"{delta['n_songs']} / {delta['n_variants']}"]
            lines.append('| '+' | '.join(cells)+' |')
        lines += ['', 'Hiệu dương nghĩa là phiên bản sau xa V hơn. C và Cv có một phép đo gốc cho mỗi bài và bộ tách. '
                  'Cả sáu cột dùng cùng các bài, trọng số và lượt lấy mẫu. Bảng gộp chỉ dùng bài đủ bốn phiên bản ở cả bốn lỗi. Bảng từng biến thể ghi lý do loại và các hàng có V dưới ngưỡng. '
                  'Stem của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Độ phủ, CI95 và kết quả từng lỗi](localisation.csv) · [Khoảng cách từng biến thể](per_variant.csv)']
    elif part=='matched':
        lines=['Phép so đặt H-C1 ở w=0,50 trước blend tại Audiobox PQ của chính H-C1 trên các hàng ghép đủ.',
               '', '| Endpoint | Bài / biến thể | Nghệ sĩ | PQ đích | Hiệu thuận H-C1 [CI95] | Có giao / thiếu giao |',
               '|---|---:|---:|---:|---:|---:|']
        primary=[r for r in table if r['weighting']=='song' and r['panel']=='pooled' and r['analysis'] in ('mix_primary',*MODELS)]
        for r in primary:
            metric=names.get(r['analysis'],{'mel_ssim':'Mel-SSIM','mmsnr':'Multi-Mel-SNR (dB)'}.get(r['endpoint'],r['endpoint']))
            cells=[metric,f"{r['n_songs']} / {r['n_variants']}",str(r['n_artists']),number(r['matching_pq']),
                   interval(r,'oriented_effect'),f"{r['n_cross']} / {r['n_missing_intersection']}" if r['draws'] else 'chưa có lượt']
            lines.append('| '+' | '.join(cells)+' |')
        lines += ['', 'Dấu dương nghĩa là H-C1 có fidelity bản phối cao hơn hoặc có giọng gần V hơn. Mỗi endpoint dùng nghiệm thuận lợi nhất cho blend. '
                  'CI95 lấy các lượt có giao. Lượt thiếu giao vẫn nằm trong mẫu số tỷ lệ hiệu dương. [Mọi nghiệm, từng loại lỗi và độ nhạy theo nghệ sĩ](matched.csv) · [Tọa độ các arm](arm_coordinates.csv)']
    else:
        lines=['FAD-CLAP được tính trên các phân bố embedding của H-C1 và từng nút blend đã đo, cùng tham chiếu sạch C.',
               '', f'Đã tính {len(table)} hàng ở các panel đủ embedding ghép. FAD nhỏ hơn biểu thị phân bố gần C hơn. '
               'Cột fad_minus_hc1 lấy FAD từng arm trừ FAD của H-C1 trên cùng lượt lấy lại cụm. [FAD, số bài và khoảng phân vị](fad.csv)']
    lines += ['', 'Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. '
              'Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. '
              '[Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)']
    return '\n'.join(lines)+'\n'


def main(spec,out):
    import sys
    from threadpoolctl import threadpool_limits
    root=Path.cwd().parent/'input'
    if root.parent.name!='kaggle' or not root.is_dir():raise RuntimeError('EXT analysis requires Kaggle')
    Path('sonic_val_precision_v35.py').write_text(spec.pop('helper'));sys.path.insert(0,str(Path.cwd()))
    for name,body in spec.pop('modules',{}).items():
        if Path(name).name!=name:raise ValueError('Unexpected module name')
        Path(name).write_text(body)
    out.mkdir(exist_ok=True)
    scores={}; reasons={}; clean_priority={}; clean_repeat_max=0.
    for ref in spec['refs']:
        slug=ref.split('/')[1]
        path,=[p for p in root.rglob('ext_scores/records.jsonl') if slug in p.parts]
        raw_summary=(path.parent/'result.json').read_bytes()
        if spec['part']=='vocal-agreement' and hashlib.sha256(raw_summary).hexdigest()!=spec['result_sha256'][ref]:
            raise ValueError('Original vocal checkpoint status differs from the published version')
        summary=json.loads(raw_summary)
        if summary['design_commit']!=spec['design']:raise ValueError('Another design in score source')
        for missing_key,role,reason in summary.get('missing_at_release',[]):
            reasons[missing_key,role,'release']=reason
        scalar_csv=path.parent/'measurements.csv'
        if scalar_csv.is_file():
            with scalar_csv.open(newline='') as f:
                for row in csv.DictReader(f):
                    if row['reason']:
                        reasons[row['row_id'],row['arm'],row['component']]=row['reason']
        # Some early H-only jobs also emitted C. Prefer the reference batch that scored X/S.
        with path.open() as f:
            rows_from_ref=[json.loads(line) for line in f]
        class_source=int(any(r['arm'] in ('X','S') and r['component']=='clap' for r in rows_from_ref))
        for r in rows_from_ref:
            slot=(r['row_id'],r['arm'],r['component']);vals=r['values']
            if r['recipe']!=summary['recipe']:raise ValueError('Mixed score recipes')
            undefined=[name for name,value in vals.items() if value is None]
            if undefined and slot not in reasons:reasons[slot]=r['reason'] or 'UNDEFINED_'+','.join(undefined)
            if slot[1:]==('C','clap'):
                if slot in scores:
                    clean_repeat_max=max(clean_repeat_max,float(np.max(np.abs(np.asarray(vals['vector'])-np.asarray(scores[slot]['vector'])))))
                    if class_source<clean_priority[slot]:continue
                    if class_source>clean_priority[slot]:scores.pop(slot)
                clean_priority[slot]=class_source
            if slot in scores and scores[slot]!=vals:raise ValueError('Conflicting scores for '+str(slot))
            if 'distance' in vals and vals['distance'] is not None and abs(vals['distance']-vals['distance_k4'])>2e-12:
                raise ValueError('Original vocal distance disagrees with K4')
            scores[slot]=vals
    if spec['part']=='vocal-agreement':
        ref=spec['agreement_parent']
        parent,=[p for p in root.rglob('ext_analysis/per_variant.csv') if ref.split('/')[1] in p.parts]
        raw=parent.read_bytes()
        if (hashlib.sha256(raw).hexdigest()!=spec['detail_sha256']
                or hashlib.sha256(parent.with_name('result.json').read_bytes()).hexdigest()!=spec['result_sha256'][ref]):
            raise ValueError('Distance table or parent status differs from the registered K4 export')
        with parent.open(newline='') as stream, threadpool_limits(limits=1):
            table=vocal_agreement(spec,scores,csv.DictReader(stream))
        write(out/'vocal_agreement.csv',table)
        report=dict(status='COMPLETE', decision='C1-225', design=spec['design'], part=spec['part'],
                    ref=spec['ref'], source_pin=spec['source_pin'], source_versions=spec['source_versions'],
                    result_sha256=spec['result_sha256'], per_variant_sha256=spec['detail_sha256'],
                    raw_xs_slots=len(scores), detail_rows=len(spec['rows'])*len(MODELS), summary_rows=len(table),
                    bootstrap_draws=DRAWS, seed=SEED, gpu_hours=0)
        (out/'result.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        return
    missing=[]
    for item in spec['rows']:
        key,sid=item['row_id'],item['source_id']
        if spec['part']=='localisation':
            required=[(model,('X','S')) for model in MODELS]
        elif spec['part']=='fad':
            required=[('clap',('C',H,*ARMS))]
        else:
            comp=('pq','fast') if spec.get('primary_mix_only') else ('pq','fast','visqol',*MODELS)
            required=[(component,(H,*ARMS)) for component in comp]
        for component,arms in required:
            for arm in arms:
                slot=key,arm,component
                if slot in scores and all(v is not None for v in scores[slot].values()):continue
                if component in MODELS and spec['energies'][sid]<1e-10:reason='V_BELOW_THRESHOLD'
                else:
                    role = 'H' if arm == H else 'blend'
                    reason = reasons.get(slot) or reasons.get((key,role,'release')) or reasons.get((key,'shared','release')) or 'SCORE_NOT_AVAILABLE'
                missing.append(dict(row_id=key,source_id=sid,effect=item['effect'],arm=arm,component=component,reason=reason))
    write(out/'missing.csv',missing,['row_id','source_id','effect','arm','component','reason'])
    with threadpool_limits(limits=1):
        if spec['part']=='localisation':
            table,detail=localise(spec,scores,reasons);write(out/'localisation.csv',table);write(out/'per_variant.csv',detail)
        elif spec['part']=='fad':
            from ext_fad_v35 import fad_table
            table=fad_table(spec,scores,[H,*ARMS],EFFECTS,spec['groups']);write(out/'fad.csv',table,['panel','weighting','arm','n_songs','n_artists','n_variants','fad_to_clean','ci95_low','ci95_high'])
        else:
            table,panels=matched_tables(spec,scores);write(out/'matched.csv',table);write(out/'arm_coordinates.csv',panels,['panel','analysis','arm','n_songs','pq','endpoints'])
    text=summary_text(spec['part'],table,spec['refs'])
    if len(spec['catalog'])<40:
        text=(f"Lô {', '.join(spec['shard_ids'])} gồm {len(spec['catalog'])}/40 bài và {len(spec['rows'])}/160 biến thể đăng ký.\n\n" + text)
    (out/'SUMMARY.md').write_text(text)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE',design=spec['design'],part=spec['part'],score_refs=spec['refs'],
                raw_slots=len(scores),clean_repeat_max_component_difference=clean_repeat_max,missing_or_inactive_slots=len(missing),summary_rows=len(table),registered_songs=40,registered_variants=160,scope_songs=len(spec['catalog']),scope_variants=len(spec['rows']),shards=spec['shard_ids'],
                primary_mix_only=spec['primary_mix_only'],
                requested_scope='EXT MedleyDB',missing_roots='conditional CI; retain all resamples in success denominator'),indent=2)+'\n')
