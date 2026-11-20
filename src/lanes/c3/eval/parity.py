"""Compare pinned TRAIN metric rows with predeclared numerical tolerances."""
import math

TOLERANCES = {'pq': 1e-5, 'visqol': 1e-5, 'mel_ssim': 1e-6, 'kl': 1e-7}
RELATIVE_TOLERANCE = 1e-6
KEY = ('source_id', 'arm', 'aligned', 'region', 'kind')
EXACT = ('source_id', 'item_id', 'domain', 'group', 'input_group', 'arm',
         'aligned', 'region', 'kind', 'start', 'stop', 'support', 'support_id')


def compare_rows(reference, candidate):
    def index(rows):
        result={}
        for row in rows:
            key=tuple(row[k] for k in KEY)
            if key in result:raise ValueError('Duplicate metric row')
            result[key]=row
        return result
    old,new=index(reference),index(candidate)
    failures=[]
    if set(old)!=set(new):failures.append(dict(reason='row_key_mismatch'))
    maximum={metric:0. for metric in TOLERANCES}
    compared=0
    for key in sorted(set(old)&set(new)):
        a,b=old[key],new[key]
        for field in EXACT:
            if field not in a or field not in b or a[field]!=b[field]:
                failures.append(dict(key=key,reason='exact_field_mismatch',field=field))
        for metric,absolute in TOLERANCES.items():
            x,y=a.get(metric),b.get(metric)
            if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not math.isfinite(x) or not math.isfinite(y):
                failures.append(dict(key=key,metric=metric,reason='missing_or_nonfinite'))
                continue
            difference=abs(x-y);maximum[metric]=max(maximum[metric],difference)
            if difference > absolute + RELATIVE_TOLERANCE*abs(x):
                failures.append(dict(key=key,metric=metric,reason='tolerance_exceeded',
                                     absolute_difference=difference))
        compared+=1
    return dict(all_pass=bool(old) and not failures,rows=compared,
                reference_rows=len(old),candidate_rows=len(new),failures=failures,
                maximum_absolute_difference=maximum,absolute_tolerances=TOLERANCES,
                relative_tolerance=RELATIVE_TOLERANCE)
